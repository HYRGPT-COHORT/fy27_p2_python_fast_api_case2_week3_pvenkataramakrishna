import jwt
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone
from app.utils.exceptions import BadRequestError
from app.repositories import user_repository
from app.schemas.user_schema import UserLogin, UserRegister, UserRead, USER_ROLE, VALID_ROLES,Token
from app.utils.exceptions import ConflictError, UnauthorizedError
from app.utils.helpers import hash_password, verify_password
from app.models.user import User
from app.auth.config import JWT_ALGORITHM,JWT_SECRET_KEY,ACCESS_TOKEN_EXPIRY_MINUTES,PASSWORD_HASHER
from app.utils.logging_config import get_logger

logger = get_logger(__name__)

def normalize_role(role:str | None)->str:
    normalized=(role or USER_ROLE).lower()
    if normalized not in VALID_ROLES:
        return USER_ROLE
    return normalized

async def register_user(
    db: AsyncSession,
    user_in: UserRegister,
):
    logger.info("User registration started")

    result = await db.execute(
        select(User).where(
            User.email == user_in.email.lower()
        )
    )

    existing_user = result.scalar_one_or_none()

    if existing_user is not None:
        logger.warning("User registration rejected: email already exists")
        raise BadRequestError("Email is already registered")

    user_data = user_in.model_dump(
        exclude={"id","password"},
        exclude_none=True,
    )

    user_data["email"] = user_in.email.lower()
    user_data["hashed_password"] = hash_password(user_in.password)

    user = User(**user_data)

    db.add(user)
    await db.commit()
    await db.refresh(user)

    logger.info("User registered successfully user_id=%s", user.id)

    return user

async def authenticate_user(
    db: AsyncSession,
    user_in: UserLogin,
) -> User:
    result = await db.execute(
        select(User).where(
            User.email == user_in.email.lower()
        )
    )
    user = result.scalar_one_or_none()
    if user is None or not verify_password(
        user_in.password,
        user.hashed_password,  # use user.hashed_password if that is your model field
    ):
        logger.warning("User authentication failed")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    logger.info("User authenticated successfully user_id=%s", user.id)

    return user
def create_access_token(subject:str |int,role:str, expire_delta:timedelta | None=None)->str:
    expire = datetime.now(timezone.utc)+(
        expire_delta 
        if expire_delta is not None 
        else timedelta(minutes=ACCESS_TOKEN_EXPIRY_MINUTES))
    payload={"sub":str(subject),"role": normalize_role(role).lower(), "exp":expire,
             "iat":datetime.now(timezone.utc)}
    return jwt.encode(payload,JWT_SECRET_KEY, algorithm = JWT_ALGORITHM)

def create_token_response(user:User)->Token:
    return Token(access_token=create_access_token(user.id,user.role), token_type="bearer")    

def get_user_response(user:User)->UserRead:
    return UserRead(id=user.id,name=user.name,email=user.email,role=user.role,mobile=user.mobile)
