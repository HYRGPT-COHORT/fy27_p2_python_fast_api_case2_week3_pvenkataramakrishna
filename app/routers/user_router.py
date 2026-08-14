from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session

from app.db.async_session import get_async_db
from app.db.session import get_db
from app.schemas.user_schema import LoginResponse, UserLogin, UserRead, UserRegister,Token
from app.auth.dependencies import get_current_user
from app.services.user_service import register_user,authenticate_user,create_token_response,get_user_response
from app.services import user_service
from app.utils.exceptions import ConflictError, UnauthorizedError,BadRequestError
from app.models.user import User

router = APIRouter(prefix="/api/users", tags=["Users"])


@router.post(
    "/register",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
)
async def register(
    user_in: UserRegister,
    db: AsyncSession = Depends(get_async_db),
):
    try:
        return await register_user(db, user_in)

    except BadRequestError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

@router.post("/login")
async def login(
    payload: UserLogin,
    db: AsyncSession = Depends(get_async_db),
):
    user = await user_service.authenticate_user(db, payload)
    return create_token_response(user)
    
@router.get("/me",response_model=UserRead)
def me(current_user:User=Depends(get_current_user)):
    return get_user_response(current_user)