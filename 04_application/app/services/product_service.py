from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models import Product
from app.schemas.product import ProductCreate, ProductUpdate


def get_all_products(db: Session):
    return db.query(Product).order_by(Product.id.desc()).all()


def get_product_by_id(db: Session, product_id: int):
    return db.query(Product).filter(
        Product.id == product_id
    ).first()


def search_products(db: Session, name: str):
    return db.query(Product).filter(
        Product.name.ilike(f"%{name}%")
    ).order_by(Product.id.desc()).all()


def create_product(db: Session, product: ProductCreate):
    existing = db.query(Product).filter(
        Product.name == product.name
    ).first()

    if existing:
        return None

    new_product = Product(**product.model_dump())

    db.add(new_product)

    try:
        db.commit()
        db.refresh(new_product)
        return new_product

    except IntegrityError:
        db.rollback()
        return None


def update_product(
    db: Session,
    product_id: int,
    product: ProductUpdate
):
    existing = get_product_by_id(db, product_id)

    if not existing:
        return None

    for key, value in product.model_dump().items():
        setattr(existing, key, value)

    try:
        db.commit()
        db.refresh(existing)
        return existing

    except IntegrityError:
        db.rollback()
        return False


def delete_product(db: Session, product_id: int):
    product = get_product_by_id(db, product_id)

    if not product:
        return False

    db.delete(product)
    db.commit()

    return True
