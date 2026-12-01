
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field
from .models import Priority, Role, TicketStatus


class ORM(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class RegisterIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class UserOut(ORM):
    id: int
    name: str
    email: str
    role: Role
    is_active: bool


class UserUpdate(BaseModel):
    role: Role | None = None
    is_active: bool | None = None


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut

class AuthorOut(ORM):
    id: int
    name: str


class TicketIn(BaseModel):
    title: str
    description: str
    priority: Priority


class TicketUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    priority: Priority | None = None
    status: TicketStatus | None = None


class TicketOut(ORM):
    id: int
    title: str
    description: str
    priority: Priority
    status: TicketStatus
    author_id: int
    created_at: datetime
    author: AuthorOut | None = None
