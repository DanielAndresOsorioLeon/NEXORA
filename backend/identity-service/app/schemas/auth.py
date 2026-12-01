from pydantic import BaseModel, EmailStr, ConfigDict
from uuid import UUID
from datetime import datetime


class LoginRequest(BaseModel):

    email: EmailStr

    password: str


class UserResponse(BaseModel):

    id: UUID

    email: EmailStr

    full_name: str

    is_active: bool

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class LoginResponse(BaseModel):

    access_token: str

    token_type: str = "bearer"

    expires_in: int

    user: UserResponse
