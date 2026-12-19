from pydantic import BaseModel, Field


class RegisterSchema(BaseModel):
    username: str = Field(..., min_length=3, max_length=64)
    password: str = Field(..., min_length=4, max_length=128)
    first_name: str = ""
    last_name: str = ""


class LoginSchema(BaseModel):
    username: str
    password: str


class AuthUserRead(BaseModel):
    id: int
    username: str
    first_name: str
    last_name: str

    model_config = {"from_attributes": True}


class LoginResponse(BaseModel):
    user: AuthUserRead
    access_token: str
    token_type: str = "bearer"