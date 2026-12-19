from datetime import timedelta

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password, new_token, utc_now, verify_password
from app.models.refresh_token import RefreshToken
from app.models.user import User

ACTIVE_SESSIONS: dict[str, int] = {}
REFRESH_LIFETIME = timedelta(days=14)
ACCESS_NOTE = "access хранится в памяти процесса — для дз так проще"


class AuthService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def register(
        self,
        username: str,
        password: str,
        first_name: str = "",
        last_name: str = "",
        read_only: bool = False,
    ) -> User:
        exists = await self.session.scalar(
            select(User).where(User.username == username)
        )
        if exists:
            raise ValueError("пользователь уже есть")
        user = User(
            username=username,
            password_hash=hash_password(password),
            first_name=first_name,
            last_name=last_name,
            read_only=read_only,
        )
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        return user

    async def login(self, username: str, password: str) -> tuple[User, str, str]:
        user = await self.session.scalar(
            select(User).where(User.username == username)
        )
        if not user or not verify_password(password, user.password_hash):
            raise ValueError("неверный логин или пароль")
        access = new_token()
        refresh = new_token()
        ACTIVE_SESSIONS[access] = user.id
        expires = utc_now().replace(tzinfo=None) + REFRESH_LIFETIME
        self.session.add(
            RefreshToken(user_id=user.id, token=refresh, expires_at=expires)
        )
        await self.session.commit()
        return user, access, refresh

    @staticmethod
    def logout_access(token: str) -> None:
        ACTIVE_SESSIONS.pop(token, None)

    async def logout_refresh(self, refresh_token: str) -> None:
        await self.session.execute(
            delete(RefreshToken).where(RefreshToken.token == refresh_token)
        )
        await self.session.commit()

    async def refresh_tokens(self, refresh_token: str) -> tuple[str, str]:
        row = await self.session.scalar(
            select(RefreshToken).where(RefreshToken.token == refresh_token)
        )
        now = utc_now().replace(tzinfo=None)
        if not row or row.expires_at < now:
            raise ValueError("refresh просрочен")
        new_access = new_token()
        new_refresh = new_token()
        ACTIVE_SESSIONS[new_access] = row.user_id
        await self.session.execute(
            delete(RefreshToken).where(RefreshToken.id == row.id)
        )
        self.session.add(
            RefreshToken(
                user_id=row.user_id,
                token=new_refresh,
                expires_at=utc_now().replace(tzinfo=None) + REFRESH_LIFETIME,
            )
        )
        await self.session.commit()
        return new_access, new_refresh

    async def change_password(
        self, user: User, old_password: str, new_password: str
    ) -> None:
        if not verify_password(old_password, user.password_hash):
            raise ValueError("старый пароль неверный")
        user.password_hash = hash_password(new_password)
        await self.session.commit()

    @staticmethod
    def user_id_by_token(token: str) -> int | None:
        return ACTIVE_SESSIONS.get(token)