from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session
from decimal import Decimal

from app.models.category import Category
from app.models.product import Product
from app.schemas.product_schema import ProductUpdate,CategoryUpdate,CategoryCreate


def list_products(db: Session) -> list[Product]:
    return list(db.scalars(select(Product)).all())

def list_categories(db:Session) -> list[Category]:
    return list(db.scalars(select(Category)).all())


def get_product(
    db: Session,
    product_id: int,
) -> Product | None:
    return (
        db.query(Product)
        .filter(Product.id == product_id)
        .first()
    )

async def get_product_async(
    db: AsyncSession,
    product_id: int,
) -> Product | None:
    return await db.scalar(
        select(Product).where(Product.id == product_id)
    )

async def get_product_async(
    db: AsyncSession,
    product_id: int,
) -> Product | None:
    return await db.scalar(
        select(Product).where(Product.id == product_id)
    )

def search_products(db: Session, name: str | None, category: str | None) -> list[Product]:
    statement = select(Product)
    if name:
        statement = statement.where(Product.name.ilike(f"%{name}%"))
    if category:
        statement = statement.join(Category).where(Category.name.ilike(f"%{category}%"))
    return list(db.scalars(statement).all())

def create_product(db: Session, payload) -> Product:
    product = Product(**payload.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product

def delete_product(db: Session, product: Product) -> None:
    db.delete(product)
    db.commit()

def create_category(db: Session, payload: CategoryCreate) -> Category:
    category = Category(
        name=payload.name.strip()
    )

    db.add(category)
    db.commit()
    db.refresh(category)  # Loads the generated database ID

    return category
def delete_category(db: Session, category: Category) -> None:
    db.delete(category)
    db.commit()

def update_product(db: Session,product_id: int,price: Decimal,available_quantity:int,) -> Product:
    product = db.query(Product).filter(Product.id == product_id).first()
    if product is None:
        return None
    product.price = product.price
    product.available_quantity = product.available_quantity

    db.commit()
    db.refresh(product)

    return product

def get_category(db: Session, category_id: int) -> Category | None:
    return (
        db.query(Category)
        .filter(Category.id == category_id)
        .first()
    )

def update_Category(db:Session,category_id: int,name: str)->Category:
    category=get_category(db,category_id)

    if category is None:
        return None

    category.name =name

    db.commit()
    db.refresh(category)

    return category