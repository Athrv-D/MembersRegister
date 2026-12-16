from datetime import date
from pydantic import BaseModel, ConfigDict, Field


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=1, max_length=256)


class MemberCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    phone: str | None = Field(default=None, max_length=30)
    address: str | None = None
    join_date: date
    notes: str | None = None


class MemberUpdate(MemberCreate):
    pass


class MemberResponse(MemberCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int


class MemberListResponse(BaseModel):
    items: list[MemberResponse]
    total: int
    limit: int
    offset: int


class DashboardResponse(BaseModel):
    total_members: int
    added_this_month: int
