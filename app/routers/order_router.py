from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.db.async_session import get_async_db
from app.models.user import User
from app.schemas.order_schema import CheckoutRequest, OrderRead, OrderWithDetails
from app.services import order_service
from app.utils.exceptions import BadRequestError, NotFoundError
from app.auth.dependencies import get_current_user,require_role

router = APIRouter(prefix="/api/orders", tags=["Orders"])
admin_order_router = APIRouter(prefix="/api/admin/orders",tags=["Admin Orders"],)

@router.post("/checkout", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
async def checkout(payload: CheckoutRequest, db: AsyncSession = Depends(get_async_db),current_user: User=Depends(get_current_user)):
    try:
        return await order_service.checkout(db=db, user_id=current_user.id,payload=payload)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except BadRequestError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/{user_id}", response_model=list[OrderRead])
def order_history(user_id: int, db: Session = Depends(get_db)):
    return order_service.order_history(db, user_id)


@router.get("/details/admin/{order_id}", response_model=OrderWithDetails)
def order_details(order_id: int, db: Session = Depends(get_db),current_user: User=Depends(get_current_user)):
    try:
        return order_service.order_details(db, order_id)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

@admin_order_router.get("")
def list_all_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin", "support")),
):
    return order_service.list_all_orders(db)

@admin_order_router.get("/{order_id}", response_model=OrderWithDetails)
def order_details(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin", "support")),
):
    try:
        return order_service.order_details(db, order_id)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc