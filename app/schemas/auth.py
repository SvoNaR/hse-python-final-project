from pydantic import BaseModel, Field


class RegisterSchema(BaseModel):
    username: str = Field(..., min_length=3, max_length=64)
    password: str = Field(..., min_length=4, max_length=128)
    first_name: str = ""
    last_name: str = ""
    read_only: bool = False


class LoginSchema(BaseModel):
    username: str
    password: str


class AuthUserRead(BaseModel):
    id: int
    username: str
    first_name: str
    last_name: str
    role: str
    read_only: bool

    model_config = {"from_attributes": True}


class LoginResponse(BaseModel):
    user: AuthUserRead
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    refresh_token: str


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class ChangePasswordSchema(BaseModel):
    old_password: str
    new_password: str = Field(..., min_length=4, max_length=128)