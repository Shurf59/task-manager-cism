import asyncio
import uuid
from datetime import datetime
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from src.config import settings, TaskStatus
from src.models.task import TaskModel
from src.worker.celery_app import celery_app


async def _execute_task(task_id: str):
    engine = create_async_engine(settings.DATABASE_URL)
    AsyncSessionLocal = async_sessionmaker(bind=engine, expire_on_commit=False)

    async with AsyncSessionLocal() as session:
        db_task = await session.get(TaskModel, uuid.UUID(task_id))
        if not db_task or db_task.status == TaskStatus.CANCELLED:
            await engine.dispose()
            return

        db_task.status = TaskStatus.IN_PROGRESS
        db_task.started_at = datetime.now()
        await session.commit()

        try:
            await asyncio.sleep(10)  # Имитация работы задачи

            db_task.status = TaskStatus.COMPLETED
            db_task.result = "Успешно обработано"
        except Exception as e:
            db_task.status = TaskStatus.FAILED
            db_task.error_info = str(e)
        finally:
            db_task.completed_at = datetime.now()
            await session.commit()

    await engine.dispose()


@celery_app.task(name="run_high_task")
def run_high_task(task_id: str):
    asyncio.run(_execute_task(task_id))


@celery_app.task(name="run_medium_task")
def run_medium_task(task_id: str):
    asyncio.run(_execute_task(task_id))


@celery_app.task(name="run_low_task")
def run_low_task(task_id: str):
    asyncio.run(_execute_task(task_id))
