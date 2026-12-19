from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password, new_token, verify_password
from app.models.user import User

# активные сессии: token -> user_id (для дз 9)
ACTIVE_SESSIONS: dict[str, int] = {}


class AuthService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def register(
        self, username: str, password: str, first_name: str = "", last_name: str = ""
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
        )
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        return user

    async def login(self, username: str, password: str) -> tuple[User, str]:
        user = await self.session.scalar(
            select(User).where(User.username == username)
        )
        if not user or not verify_password(password, user.password_hash):
            raise ValueError("неверный логин или пароль")
        token = new_token()
        ACTIVE_SESSIONS[token] = user.id
        return user, token

    @staticmethod
    def logout_token(token: str) -> None:
        ACTIVE_SESSIONS.pop(token, None)

    @staticmethod
    def user_id_by_token(token: str) -> int | None:
        return ACTIVE_SESSIONS.get(token)