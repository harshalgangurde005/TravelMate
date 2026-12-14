
from datetime import datetime

from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    ConfigDict
)


# User registration
class UserCreate(BaseModel):

    full_name: str = Field(
        min_length=2,
        max_length=100
    )

    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=128
    )


# User login
class UserLogin(BaseModel):

    email: EmailStr

    password: str = Field(
        max_length=128
    )


# User response
class UserResponse(BaseModel):

    id: int
    full_name: str
    email: EmailStr
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


# JWT token response
class Token(BaseModel):

    access_token: str
    token_type: str = "bearer"
