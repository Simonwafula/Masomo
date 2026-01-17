from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    role: str = "student"


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    role: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    sub: str
    type: str
    exp: datetime


class StudentProfileCreate(BaseModel):
    curriculum_id: Optional[int] = None
    grade_id: Optional[int] = None
    language_preference: str = "en"
    exam_date: Optional[datetime] = None
    subject_ids: Optional[list[int]] = None


class StudentProfileUpdate(BaseModel):
    curriculum_id: Optional[int] = None
    grade_id: Optional[int] = None
    language_preference: Optional[str] = None
    exam_date: Optional[datetime] = None
    onboarding_completed: Optional[bool] = None


class StudentProfileResponse(BaseModel):
    id: int
    user_id: int
    curriculum_id: Optional[int]
    grade_id: Optional[int]
    language_preference: str
    exam_date: Optional[datetime]
    onboarding_completed: bool

    class Config:
        from_attributes = True
