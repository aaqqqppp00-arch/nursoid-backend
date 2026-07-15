from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import Any, List

from app.core.database import get_db
from app.core.security import get_current_admin
from app.models.student import Student
from app.schemas.student import StudentCreate, StudentUpdate, StudentResponse

router = APIRouter(prefix="/students", tags=["students"])

def success_response(data: Any, message: str = "Success"):
    return {"status": "success", "message": message, "data": data}

@router.get("/", dependencies=[Depends(get_current_admin)])
async def read_students(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Student).offset(skip).limit(limit))
    students = result.scalars().all()
    # Pydantic validation
    data = [StudentResponse.model_validate(s).model_dump() for s in students]
    return success_response(data=data)

@router.post("/", status_code=status.HTTP_201_CREATED, dependencies=[Depends(get_current_admin)])
async def create_student(student_in: StudentCreate, db: AsyncSession = Depends(get_db)):
    # Check email duplicate
    result = await db.execute(select(Student).where(Student.email == student_in.email))
    if result.scalars().first():
        raise HTTPException(status_code=400, detail="Email already registered")
    
    student = Student(**student_in.model_dump())
    db.add(student)
    await db.commit()
    await db.refresh(student)
    
    data = StudentResponse.model_validate(student).model_dump()
    return success_response(data=data, message="Student created successfully")

@router.get("/{student_id}", dependencies=[Depends(get_current_admin)])
async def read_student(student_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Student).where(Student.id == student_id))
    student = result.scalars().first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
        
    data = StudentResponse.model_validate(student).model_dump()
    return success_response(data=data)

@router.put("/{student_id}", dependencies=[Depends(get_current_admin)])
async def update_student(student_id: int, student_in: StudentUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Student).where(Student.id == student_id))
    student = result.scalars().first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
        
    update_data = student_in.model_dump(exclude_unset=True)
    if "email" in update_data and update_data["email"] != student.email:
        check = await db.execute(select(Student).where(Student.email == update_data["email"]))
        if check.scalars().first():
            raise HTTPException(status_code=400, detail="Email already registered")
            
    for field, value in update_data.items():
        setattr(student, field, value)
        
    await db.commit()
    await db.refresh(student)
    
    data = StudentResponse.model_validate(student).model_dump()
    return success_response(data=data, message="Student updated successfully")

@router.delete("/{student_id}", dependencies=[Depends(get_current_admin)])
async def delete_student(student_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Student).where(Student.id == student_id))
    student = result.scalars().first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
        
    await db.delete(student)
    await db.commit()
    
    return success_response(data=None, message="Student deleted successfully")
