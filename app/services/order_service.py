from sqlalchemy.orm import Session
from decimal import Decimal

from app.models.order import Order, OrderDetail
from app.repositories import cart_repository, order_repository, product_repository
from app.schemas.order_schema import CheckoutRequest
from app.services.payment_client import charge_payment
from app.utils.exceptions import BadRequestError, NotFoundError
from app.utils.logging_config import get_logger

logger = get_logger(__name__)

async def checkout(db: Session,user_id:int, payload: CheckoutRequest):
    logger.info("Checkout started user_id=%s", user_id)
    cart_items = await cart_repository.get_by_user(db, user_id)

    if not cart_items:
        logger.warning("Checkout rejected: cart is empty user_id=%s", user_id)
        raise BadRequestError(
            "Cart is empty; add items before checkout"
        )

    details: list[OrderDetail] = []
    products_to_update = []
    total = Decimal("0.00")

    # Validate products and stock first.
    for item in cart_items:
        product = await product_repository.get_product_async(
            db,
            item.product_id,
        )

        if product is None:
            raise NotFoundError(
                f"Product {item.product_id} not found"
            )

        if item.quantity > product.available_quantity:
            raise BadRequestError(
                f"Ordered quantity for '{product.name}' "
                "exceeds available stock"
            )

        price = Decimal(str(product.price))
        total += price * item.quantity

        details.append(
            OrderDetail(
                product_id=product.id,
                quantity=item.quantity,
                price=price,
            )
        )

        products_to_update.append((product, item.quantity))

    # Process payment before modifying stock or creating the order.
    payment_result = await charge_payment(
    amount=total,
    token=payload.payment_token,
    currency=payload.currency,
)

    if payment_result.get("status") != "approved":
        logger.warning("Payment declined user_id=%s", user_id)
        raise BadRequestError("Payment was declined")

    try:
        for product, quantity in products_to_update:
            product.available_quantity -= quantity

        order = Order(
            user_id=user_id,
            payment_method=payload.payment_method,
            total_amount=total,
            details=details,
        )

        db.add(order)
        await db.flush()

        await cart_repository.clear_user_cart(db, user_id)

        await db.commit()
        await db.refresh(order)

        logger.info(
            "Checkout completed successfully user_id=%s order_id=%s",
            user_id,
            order.id,
        )

        return order
    except Exception:
        await db.rollback()
        logger.exception(
            "Checkout failed user_id=%s",
            user_id,
        )
        raise

def order_history(db: Session, user_id: int):
    return order_repository.get_by_user(db, user_id)


def order_details(db: Session, order_id: int):
    order = order_repository.get_by_id(db, order_id)
    if order is None:
        raise NotFoundError("Order not found")
    return order