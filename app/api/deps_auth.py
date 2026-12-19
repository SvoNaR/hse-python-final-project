from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.deps import get_session
from app.models.user import User
from app.services.auth_service import AuthService

bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    session: AsyncSession = Depends(get_session),
) -> User:
    if not creds or creds.scheme.lower() != "bearer":
        raise HTTPException(401, "нужна авторизация")
    uid = AuthService.user_id_by_token(creds.credentials)
    if not uid:
        raise HTTPException(401, "сессия истекла")
    user = await session.get(User, uid)
    if not user or not user.is_active:
        raise HTTPException(401, "пользователь недоступен")
    return user


async def require_writer(user: User = Depends(get_current_user)) -> User:
    if user.read_only and user.role != "admin":
        raise HTTPException(403, "только чтение")
    return user