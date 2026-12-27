from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.product import (
    ProductCreate,
    ProductUpdate,
    ProductResponse
)
from app.services import product_service

router = APIRouter(
    prefix="/api/products",
    tags=["Products"]
)


@router.get("", response_model=list[ProductResponse])
def get_products(db: Session = Depends(get_db)):
    return product_service.get_all_products(db)


@router.post("", response_model=ProductResponse, status_code=201)
def create_product(
    product: ProductCreate,
    db: Session = Depends(get_db)
):
    result = product_service.create_product(db, product)

    if result is None:
        raise HTTPException(
            status_code=409,
            detail="Product already exists"
        )

    return result


@router.get("/search", response_model=list[ProductResponse])
def search_product(
    name: str = Query(min_length=1, max_length=100),
    db: Session = Depends(get_db)
):
    return product_service.search_products(db, name)


@router.put("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    product: ProductUpdate,
    db: Session = Depends(get_db)
):
    result = product_service.update_product(
        db, product_id, product
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    if result is False:
        raise HTTPException(
            status_code=409,
            detail="Product name already exists"
        )

    return result


@router.delete("/{product_id}")
def delete_product(
    product_id: int,
    db: Session = Depends(get_db)
):
    result = product_service.delete_product(db, product_id)

    if not result:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return {"message": "Product deleted successfully"}
