
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models import (
    Product,
    Location,
    Inventory,
    StockTransaction,
)
from app.schemas.inventory import StockOperationCreate


class InventoryOperationError(Exception):
    pass


def execute_stock_operation(
    db: Session,
    operation: StockOperationCreate,
):
    try:
        # Lock the product to serialize stock operations for this product.
        product = db.execute(
            select(Product)
            .where(Product.id == operation.product_id)
            .with_for_update()
        ).scalar_one_or_none()

        if product is None:
            raise InventoryOperationError("محصول موردنظر پیدا نشد")

        source = None
        destination = None

        if operation.source_location_id is not None:
            source = db.get(Location, operation.source_location_id)

            if source is None or not source.is_active:
                raise InventoryOperationError("محل مبدأ معتبر یا فعال نیست")

        if operation.destination_location_id is not None:
            destination = db.get(
                Location,
                operation.destination_location_id,
            )

            if destination is None or not destination.is_active:
                raise InventoryOperationError("محل مقصد معتبر یا فعال نیست")

        if source is not None and destination is not None:
            if source.id == destination.id:
                raise InventoryOperationError("مبدأ و مقصد یکسان هستند")

        # Lock existing inventory rows in a stable order.
        location_ids = sorted(
            location_id
            for location_id in (
                operation.source_location_id,
                operation.destination_location_id,
            )
            if location_id is not None
        )

        inventory_rows = db.execute(
            select(Inventory)
            .where(
                Inventory.product_id == product.id,
                Inventory.location_id.in_(location_ids),
            )
            .order_by(Inventory.location_id)
            .with_for_update()
        ).scalars().all()

        inventory_by_location = {
            row.location_id: row for row in inventory_rows
        }

        if operation.transaction_type in ("issue", "transfer"):
            source_inventory = inventory_by_location.get(
                operation.source_location_id
            )

            if source_inventory is None:
                raise InventoryOperationError(
                    "برای این محصول در محل مبدأ موجودی ثبت نشده است"
                )

            if source_inventory.quantity < operation.quantity:
                raise InventoryOperationError(
                    "موجودی محل مبدأ کافی نیست"
                )

            source_inventory.quantity -= operation.quantity

        if operation.transaction_type in ("receive", "transfer"):
            destination_inventory = inventory_by_location.get(
                operation.destination_location_id
            )

            if destination_inventory is None:
                destination_inventory = Inventory(
                    product_id=product.id,
                    location_id=operation.destination_location_id,
                    quantity=0,
                )
                db.add(destination_inventory)

            destination_inventory.quantity += operation.quantity

        # Keep the legacy product stock field synchronized.
        db.flush()
        total_stock = db.execute(
            select(func.coalesce(func.sum(Inventory.quantity), 0))
            .where(Inventory.product_id == product.id)
        ).scalar_one()

        product.stock = int(total_stock)

        transaction = StockTransaction(
            product_id=product.id,
            transaction_type=operation.transaction_type,
            quantity=operation.quantity,
            source_location_id=operation.source_location_id,
            destination_location_id=operation.destination_location_id,
            reference=operation.reference,
            note=operation.note,
        )

        db.add(transaction)
        db.flush()
        db.refresh(transaction)
        db.commit()

        return transaction

    except InventoryOperationError:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise


def get_inventory(db: Session):
    return (
        db.query(Inventory)
        .order_by(Inventory.product_id, Inventory.location_id)
        .all()
    )


def get_product_inventory(db: Session, product_id: int):
    return (
        db.query(Inventory)
        .filter(Inventory.product_id == product_id)
        .order_by(Inventory.location_id)
        .all()
    )


def get_stock_transactions(db: Session, limit: int = 100):
    return (
        db.query(StockTransaction)
        .order_by(StockTransaction.created_at.desc(), StockTransaction.id.desc())
        .limit(limit)
        .all()
    )
