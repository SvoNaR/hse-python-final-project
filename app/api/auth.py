from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps_auth import bearer_scheme, get_current_user
from app.db.deps import get_session
from app.models.user import User
from app.schemas.auth import AuthUserRead, LoginResponse, LoginSchema, RegisterSchema
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register/", response_model=AuthUserRead, status_code=201)
async def register(body: RegisterSchema, session: AsyncSession = Depends(get_session)):
    service = AuthService(session)
    try:
        user = await service.register(
            body.username,
            body.password,
            body.first_name,
            body.last_name,
        )
    except ValueError as err:
        raise HTTPException(400, str(err)) from err
    return user


@router.post("/login/", response_model=LoginResponse)
async def login(body: LoginSchema, session: AsyncSession = Depends(get_session)):
    service = AuthService(session)
    try:
        user, token = await service.login(body.username, body.password)
    except ValueError as err:
        raise HTTPException(401, str(err)) from err
    return LoginResponse(user=user, access_token=token)


@router.post("/logout/", status_code=204)
async def logout(
    _user: User = Depends(get_current_user),
    creds=Depends(bearer_scheme),
):
    if creds:
        AuthService.logout_token(creds.credentials)