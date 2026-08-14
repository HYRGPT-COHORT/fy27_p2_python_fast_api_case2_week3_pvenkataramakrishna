from sqlalchemy.orm import Session
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories import cart_repository, product_repository
from app.schemas.cart_schema import CartAdd, CartLine, CartSummary
from app.utils.exceptions import BadRequestError, NotFoundError
from app.models.cart import CartItem
from app.utils.logging_config import get_logger

logger = get_logger(__name__)

def _get_product_or_404(db: Session, product_id: int):
    product = product_repository.get_product(db, product_id)
    if product is None:
        raise NotFoundError("Product not found")
    return product


def add_to_cart(
    db: Session,
    payload: CartAdd,
    user_id: int,
) -> CartItem:
    logger.info(
        "Adding item to cart user_id=%s product_id=%s quantity=%s",
        user_id,
        payload.product_id,
        payload.quantity,
    )
    item= cart_repository.add(
        db=db,
        user_id=user_id,
        product_id=payload.product_id,
        quantity=payload.quantity,
    )
    logger.info(
        "Cart item added user_id=%s product_id=%s",
        user_id,
        payload.product_id,
    )
    return item


def update_cart_item(db: Session, cart_item_id: int, quantity: int):
    logger.info(
        "Cart item update started cart_item_id=%s quantity=%s",
        cart_item_id,
        quantity,
    )
    item = cart_repository.get_by_id(db, cart_item_id)
    if item is None:
        logger.warning(
            "Cart item not found cart_item_id=%s",
            cart_item_id,
        )
        raise NotFoundError("Cart item not found")
    product = _get_product_or_404(db, item.product_id)
    if quantity > product.available_quantity:
        logger.warning(
            "Cart quantity exceeds stock cart_item_id=%s",
            cart_item_id,
        )
        raise BadRequestError("Quantity cannot exceed available stock")
    item.quantity = quantity
    cart_repository.save(db)
    logger.info(
        "Cart item updated successfully cart_item_id=%s",
        cart_item_id,
    )
    return item


def remove_cart_item(db: Session, cart_item_id: int) -> None:
    item = cart_repository.get_by_id(db, cart_item_id)
    if item is None:
        raise NotFoundError("Cart item not found")
    cart_repository.delete(db, item)


async def view_cart(
    db: AsyncSession,
    user_id: int,
):
    return await cart_repository.get_by_user(db, user_id)

async def cart_summary(db: AsyncSession, user_id: int) -> CartSummary:   
    items = await cart_repository.get_by_user(db, user_id)               
    lines: list[CartLine] = []
    grand_total = 0
    total_items = 0
    for item in items:
        product = await _get_product_or_404(db, item.product_id)         
        line_total = product.price * item.quantity
        grand_total += line_total
        total_items += item.quantity
        lines.append(
            CartLine(
                product_id=product.id,
                product_name=product.name,
                quantity=item.quantity,
                price=product.price,
                line_total=line_total,
            )
        )
    return CartSummary(
        user_id=user_id, items=lines, total_items=total_items, grand_total=grand_total
    )