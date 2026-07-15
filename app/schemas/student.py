from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime

class StudentBase(BaseModel):
    rollNo: str = Field(..., min_length=2, max_length=20)
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    department: Optional[str] = None
    class_name: Optional[str] = Field(None, alias="class")
    status: str = "Active"

class StudentCreate(StudentBase):
    pass

class StudentUpdate(BaseModel):
    rollNo: Optional[str] = Field(None, min_length=2, max_length=20)
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    email: Optional[EmailStr] = None
    department: Optional[str] = None
    class_name: Optional[str] = Field(None, alias="class")
    status: Optional[str] = None

class StudentResponse(StudentBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
        populate_by_name = True
