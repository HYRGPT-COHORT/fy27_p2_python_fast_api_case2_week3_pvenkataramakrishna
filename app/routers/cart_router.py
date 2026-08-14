from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.db.async_session import get_async_db
from app.auth.dependencies import get_current_user
from app.models.user import User
from app.schemas.cart_schema import CartAdd, CartItemRead, CartSummary, CartUpdate
from app.services import cart_service
from app.utils.exceptions import BadRequestError, NotFoundError

router = APIRouter(prefix="/api/cart", tags=["Cart"])

@router.get("/{user_id}", response_model=list[CartItemRead])
async def view_cart(
    user_id: int,
    db: AsyncSession = Depends(get_async_db),
):
    return await cart_service.view_cart(db, user_id)
@router.get("/{user_id}/summary", response_model=CartSummary)
async def cart_summary(user_id: int, db: Session = Depends(get_db)):
    return await cart_service.cart_summary(db, user_id)


@router.post("/add", response_model=CartItemRead, status_code=status.HTTP_201_CREATED)
def add_to_cart(payload: CartAdd, db: Session = Depends(get_db),current_user:User=Depends(get_current_user)):
    try:
        return cart_service.add_to_cart(db, user_id=current_user.id,payload=payload)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except BadRequestError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.put("/update/{cart_item_id}", response_model=CartItemRead)
def update_cart(cart_item_id: int, payload: CartUpdate, db: Session = Depends(get_db)):
    try:
        return cart_service.update_cart_item(db, cart_item_id, payload.quantity)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except BadRequestError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.delete("/remove/{cart_item_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_from_cart(cart_item_id: int, db: Session = Depends(get_db)):
    try:
        cart_service.remove_cart_item(db, cart_item_id)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc