
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.inventory import (
    StockOperationCreate,
    StockTransactionResponse,
    InventoryItemResponse,
)
from app.services.inventory_service import (
    execute_stock_operation,
    get_inventory,
    get_product_inventory,
    get_stock_transactions,
    InventoryOperationError,
)


router = APIRouter(
    prefix="/api",
    tags=["Inventory"],
)


@router.get(
    "/inventory",
    response_model=list[InventoryItemResponse],
)
def list_inventory(db: Session = Depends(get_db)):
    return get_inventory(db)


@router.get(
    "/inventory/products/{product_id}",
    response_model=list[InventoryItemResponse],
)
def list_product_inventory(
    product_id: int,
    db: Session = Depends(get_db),
):
    return get_product_inventory(db, product_id)


@router.post(
    "/inventory/transactions",
    response_model=StockTransactionResponse,
    status_code=201,
)
def create_stock_operation(
    operation: StockOperationCreate,
    db: Session = Depends(get_db),
):
    try:
        return execute_stock_operation(db, operation)
    except InventoryOperationError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )


@router.get(
    "/inventory/transactions",
    response_model=list[StockTransactionResponse],
)
def list_stock_transactions(
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    return get_stock_transactions(db, limit)
