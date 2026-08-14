from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.cart import CartItem
from app.models.product import Product
from app.utils.exceptions import BadRequestError,NotFoundError


async def get_by_user(
    db: AsyncSession,
    user_id: int,
) -> list[CartItem]:
    result = await db.scalars(
        select(CartItem).where(CartItem.user_id == user_id)
    )

    return list(result.all())

def get_by_id(db: Session, cart_item_id: int) -> CartItem | None:
    return db.get(CartItem, cart_item_id)


async def get_by_user_product(db: AsyncSession, user_id: int, product_id: int) -> CartItem | None:
    return await db.scalar(
        select(CartItem).where(
            CartItem.user_id == user_id,
            CartItem.product_id == product_id,
        )
    )

async def add(db: Session, user_id: int, product_id: int, quantity: int) -> CartItem:
    if quantity <= 0:
        raise BadRequestError("Quantity must be greater than zero")

    product = await db.scalar(select(Product).where(Product.id == product_id))

    if product is None:
        raise NotFoundError("Product not found")

    if quantity > product.available_quantity:
        raise BadRequestError("Insufficient product stock")

    # Check whether this product is already in the user's cart
    item = await db.scalar(
        select(CartItem).where(
            CartItem.user_id == user_id,
            CartItem.product_id == product_id,
        )
    )

    if item:
        new_quantity = item.quantity + quantity

        if new_quantity > product.available_quantity:
            raise BadRequestError("Requested quantity exceeds available stock")

        item.quantity = new_quantity

    else:
        item = CartItem(
            user_id=user_id,
            product_id=product_id,
            quantity=quantity,
        )
        db.add(item)

    db.commit()
    db.refresh(item)

    return item


def save(db: Session) -> None:
    db.commit()


def delete(db: Session, item: CartItem) -> None:
    db.delete(item)
    db.commit()



async def clear_user_cart(
    db: AsyncSession,
    user_id: int,
) -> None:
    items = await get_by_user(db, user_id)

    for item in items:
        await db.delete(item)
