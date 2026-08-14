from sqlalchemy.orm import Session

from app.repositories import product_repository
from app.utils.exceptions import BadRequestError,NotFoundError
from app.schemas.product_schema import ProductUpdate,CategoryUpdate,CategoryCreate
from app.utils.logging_config import get_logger

logger = get_logger(__name__)

def list_products(db: Session):
    return product_repository.list_products(db)


def get_product(db: Session, product_id: int):
    product = product_repository.get_product(db, product_id)
    if product is None:
        logger.warning("Product not found product_id=%s", product_id)
        raise NotFoundError("Product not found")
    return product


def search_products(db: Session, name: str | None, category: str | None):
    return product_repository.search_products(db, name, category)


def list_categories(db: Session):
    return product_repository.list_categories(db)

def create_product(db: Session, payload):
    return product_repository.create_product(db, payload)

def update_product(db:Session,product_id:int,payload: ProductUpdate,):
    logger.info("Product update started product_id=%s", product_id)
    product=product_repository.update_product(db,product_id,payload.price,payload.available_quantity)
    if product is None:
        logger.warning("Product update failed: product not found product_id=%s", product_id)
        raise NotFoundError(f"Product with id {product_id} not found")
    
    logger.info("Product updated successfully product_id=%s", product_id)
    return product

def update_category(db:Session,category_id:int,payload: CategoryUpdate,):
    name = payload.name.strip()
    category = product_repository.get_category(db, category_id)
    if category is None:
        raise NotFoundError("Category not found")
    existing_category = product_repository.get_category_by_name(
        db=db,
        name=name,
        exclude_category_id=category_id,
    )

    if existing_category is not None:
        raise BadRequestError("Category name already exists")

    updated_category = product_repository.update_category(
        db=db,
        category_id=category_id,
        name=name,
    )

    if updated_category is None:
        raise NotFoundError("Category not found")

    return updated_category

def delete_product(db: Session, product_id: int):
    product = product_repository.get_product(db, product_id)
    if product is None:
        logger.warning("Product deletion failed product_id=%s", product_id)
        raise NotFoundError("Product not found")
    product_repository.delete_product(db, product)
    logger.info("Product deleted successfully product_id=%s", product_id)
    

def create_category(db: Session, payload: CategoryCreate):
    return product_repository.create_category(db, payload)

def delete_category(db: Session, category_id: int):
    category = product_repository.get_category(db, category_id)
    if category is None:
        raise NotFoundError("Category not found")
    product_repository.delete_category(db, category)