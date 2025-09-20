from pydantic import BaseModel
from typing import Optional
from datetime import datetime



class Token(BaseModel):
    access_token: str
    token_type: str

class IssueBase(BaseModel):
    title: str
    description: Optional[str] = None
    latitude: float
    longitude: float
    photo_url: Optional[str] = None

class IssueCreate(IssueBase):
    pass

class Issue(IssueBase):
    id: int
    owner_id: int
    status: str
    timestamp: datetime

    class Config:
        from_attributes = True





class UserBase(BaseModel):
    email: str
    full_name: Optional[str] = None

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int
    is_active: bool
    issues: list[Issue] = []

    class Config:
        from_attributes = True