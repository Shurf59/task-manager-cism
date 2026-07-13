import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field
from src.config import TaskPriority, TaskStatus

class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255, description="Название задачи")
    description: Optional[str] = Field(None, description="Описание задачи")
    priority: TaskPriority = Field(default=TaskPriority.MEDIUM, description="Приоритет задачи")

class TaskCreate(TaskBase):
    pass

class TaskStatusResponse(BaseModel):
    id: uuid.UUID
    status: TaskStatus

    model_config = ConfigDict(from_attributes=True)

class TaskResponse(TaskBase):
    id: uuid.UUID
    status: TaskStatus
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: Optional[str] = None
    error_info: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
