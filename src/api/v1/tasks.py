import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from src.database import get_db
from src.config import TaskPriority, TaskStatus
from src.schemas.task import TaskResponse, TaskCreate, TaskStatusResponse
from src.services.task_service import TaskService

router = APIRouter(prefix="/tasks", tags=["Tasks"])

@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(task_data: TaskCreate, db: AsyncSession = Depends(get_db)):
    service = TaskService(db)
    return await service.create_task(task_data)

@router.get("", response_model=List[TaskResponse])
async def get_tasks(
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    priority: Optional[TaskPriority] = None,
    status: Optional[TaskStatus] = None,
    db: AsyncSession = Depends(get_db)
):
    service = TaskService(db)
    return await service.get_tasks(limit, offset, priority, status)

@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(task_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    service = TaskService(db)
    return await service.get_task_by_id(task_id)

@router.delete("/{task_id}", response_model=TaskResponse)
async def cancel_task(task_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    service = TaskService(db)
    return await service.cancel_task(task_id)

@router.get("/{task_id}/status", response_model=TaskStatusResponse)
async def get_task_status(task_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    service = TaskService(db)
    task = await service.get_task_by_id(task_id)
    return {"id": task.id, "status": task.status}
