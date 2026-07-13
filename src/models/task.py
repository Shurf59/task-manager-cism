import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Enum, DateTime, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from src.config import TaskPriority, TaskStatus


class Base(DeclarativeBase):
    pass


class TaskModel(Base):
    __tablename__ = "tasks"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    priority: Mapped[TaskPriority] = mapped_column(Enum(TaskPriority), default=TaskPriority.MEDIUM)
    status: Mapped[TaskStatus] = mapped_column(Enum(TaskStatus), default=TaskStatus.NEW)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now())
    started_at: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[datetime] = mapped_column(DateTime, nullable=True)

    result: Mapped[str] = mapped_column(Text, nullable=True)
    error_info: Mapped[str] = mapped_column(Text, nullable=True)
