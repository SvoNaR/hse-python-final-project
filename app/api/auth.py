from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps_auth import bearer_scheme, get_current_user
from app.db.deps import get_session
from app.models.user import User
from app.schemas.auth import (
    AuthUserRead,
    ChangePasswordSchema,
    LoginResponse,
    LoginSchema,
    RefreshRequest,
    RegisterSchema,
    TokenPair,
)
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
            body.read_only,
        )
    except ValueError as err:
        raise HTTPException(400, str(err)) from err
    return user


@router.post("/login/", response_model=LoginResponse)
async def login(body: LoginSchema, session: AsyncSession = Depends(get_session)):
    service = AuthService(session)
    try:
        user, access, refresh = await service.login(body.username, body.password)
    except ValueError as err:
        raise HTTPException(401, str(err)) from err
    return LoginResponse(user=user, access_token=access, refresh_token=refresh)


@router.post("/logout/", status_code=204)
async def logout(
    _user: User = Depends(get_current_user),
    creds=Depends(bearer_scheme),
):
    if creds:
        AuthService.logout_access(creds.credentials)


@router.post("/refresh/", response_model=TokenPair)
async def refresh_tokens(
    body: RefreshRequest, session: AsyncSession = Depends(get_session)
):
    service = AuthService(session)
    try:
        access, refresh = await service.refresh_tokens(body.refresh_token)
    except ValueError as err:
        raise HTTPException(401, str(err)) from err
    return TokenPair(access_token=access, refresh_token=refresh)


@router.post("/change-password/", status_code=204)
async def change_password(
    body: ChangePasswordSchema,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    service = AuthService(session)
    try:
        await service.change_password(user, body.old_password, body.new_password)
    except ValueError as err:
        raise HTTPException(400, str(err)) from err