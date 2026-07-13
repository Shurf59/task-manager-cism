import uuid
from datetime import datetime
from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.config import TaskStatus
from src.models.task import TaskModel
from src.schemas.task import TaskCreate
from fastapi import HTTPException, status
from src.worker.celery_app import celery_app
from src.config import TaskPriority


class TaskService:
    def __init__(self, db_session: AsyncSession):
        self.db = db_session

    async def create_task(self, task_data: TaskCreate) -> TaskModel:
        db_task = TaskModel(
            title=task_data.title,
            description=task_data.description,
            priority=task_data.priority,
            status=TaskStatus.PENDING
        )
        self.db.add(db_task)
        await self.db.commit()
        await self.db.refresh(db_task)

        priority_str = task_data.priority.value.lower()  # high, medium, low
        task_name = f"run_{priority_str}_task"

        celery_app.send_task(
            name=task_name,
            args=[str(db_task.id)],
            queue=priority_str,
            routing_key=priority_str,
        )

        return db_task

    async def get_tasks(self, limit: int, offset: int, priority: Optional[TaskPriority],
                        status: Optional[TaskStatus]) -> List[TaskModel]:
        query = select(TaskModel)
        if priority:
            query = query.where(TaskModel.priority == priority)
        if status:
            query = query.where(TaskModel.status == status)

        query = query.offset(offset).limit(limit)
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_task_by_id(self, task_id: uuid.UUID) -> TaskModel:
        db_task = await self.db.get(TaskModel, task_id)
        if not db_task:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
        return db_task

    async def cancel_task(self, task_id: uuid.UUID) -> TaskModel:
        db_task = await self.get_task_by_id(task_id)

        if db_task.status in [TaskStatus.COMPLETED, TaskStatus.FAILED]:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot cancel finished task")

        db_task.status = TaskStatus.CANCELLED
        db_task.completed_at = datetime.utcnow()
        await self.db.commit()
        await self.db.refresh(db_task)
        return db_task
