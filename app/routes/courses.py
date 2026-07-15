from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import Any

from app.core.database import get_db
from app.core.security import get_current_admin
from app.models.course import Course
from app.schemas.course import CourseCreate, CourseUpdate, CourseResponse

router = APIRouter(prefix="/courses", tags=["courses"])

def success_response(data: Any, message: str = "Success"):
    return {"status": "success", "message": message, "data": data}

@router.get("/", dependencies=[Depends(get_current_admin)])
async def read_courses(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Course).offset(skip).limit(limit))
    courses = result.scalars().all()
    data = [CourseResponse.model_validate(c).model_dump() for c in courses]
    return success_response(data=data)

@router.post("/", status_code=status.HTTP_201_CREATED, dependencies=[Depends(get_current_admin)])
async def create_course(course_in: CourseCreate, db: AsyncSession = Depends(get_db)):
    course = Course(**course_in.model_dump())
    db.add(course)
    await db.commit()
    await db.refresh(course)
    
    data = CourseResponse.model_validate(course).model_dump()
    return success_response(data=data, message="Course created successfully")

@router.get("/{course_id}", dependencies=[Depends(get_current_admin)])
async def read_course(course_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Course).where(Course.id == course_id))
    course = result.scalars().first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
        
    data = CourseResponse.model_validate(course).model_dump()
    return success_response(data=data)

@router.put("/{course_id}", dependencies=[Depends(get_current_admin)])
async def update_course(course_id: int, course_in: CourseUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Course).where(Course.id == course_id))
    course = result.scalars().first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
        
    update_data = course_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(course, field, value)
        
    await db.commit()
    await db.refresh(course)
    
    data = CourseResponse.model_validate(course).model_dump()
    return success_response(data=data, message="Course updated successfully")

@router.delete("/{course_id}", dependencies=[Depends(get_current_admin)])
async def delete_course(course_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Course).where(Course.id == course_id))
    course = result.scalars().first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
        
    await db.delete(course)
    await db.commit()
    
    return success_response(data=None, message="Course deleted successfully")
