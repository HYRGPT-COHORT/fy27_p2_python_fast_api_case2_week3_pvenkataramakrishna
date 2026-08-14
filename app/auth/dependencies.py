from fastapi import Depends,HTTPException,status
from fastapi.security import HTTPAuthorizationCredentials,HTTPBearer
from sqlalchemy.orm import Session
from sqlalchemy.ext.asyncio import AsyncSession
from jwt import decode
from jwt.exceptions import InvalidTokenError
from sqlalchemy import Select
from app.auth.config import JWT_SECRET_KEY,JWT_ALGORITHM
from app.db.session import get_db
from app.db.async_session import get_async_db
from app.models.user import User
from app.services.user_service import normalize_role

security=HTTPBearer()


def _get_token_role(payload: dict)->str | None:
    """
    Extracts the role from the JWT payload.
    """
    token_role=payload.get("role").lower()
    if token_role:
        return normalize_role(token_role)
    roles=payload.get("roles")
    if roles and isinstance(roles,list):
        return normalize_role(roles[0].lower())
    if roles and isinstance(roles,str):
        return normalize_role(roles.lower())
    return None

def _decode_token(token: str) -> dict:
    return decode(
        token,
        JWT_SECRET_KEY,
        algorithms=[JWT_ALGORITHM],
    )

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_async_db),
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = _decode_token(credentials.credentials)

        user_id_value = payload.get("sub")
        if user_id_value is None:
            raise credentials_exception

        user_id = int(user_id_value)

    except (InvalidTokenError, ValueError, TypeError, KeyError) as exc:
        raise credentials_exception from exc

    result = await db.execute(
        Select(User).where(User.id == user_id)
    )

    user = result.scalar_one_or_none()

    if user is None:
        raise credentials_exception

    token_role = _get_token_role(payload)

    if token_role is not None and user.role != token_role:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User Role Mismatch in Token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user

def require_role(*required_roles: str):
    allowed_roles = {
        role.strip().lower()
        for role in required_roles
    }

    def role_dependency(
        current_user: User = Depends(get_current_user),
    ) -> User:
        user_role = (current_user.role or "").lower()

        if user_role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=(
                    f"Required role: "
                    f"{', '.join(sorted(allowed_roles))}"
                ),
            )
        return current_user
    return role_dependency