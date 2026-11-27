from datetime import date, datetime, time

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Time,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Task(Base):
    __tablename__ = "tasks"

    task_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    title: Mapped[str] = mapped_column(String, nullable=False)

    completed: Mapped[bool] = mapped_column(Boolean, default=False)

    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.project_id"), nullable=False
    )

    priority: Mapped[str] = mapped_column(
        String, default="none", server_default=None, nullable=False
    )
    due_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )


class Project(Base):
    __tablename__ = "projects"

    project_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str | None] = mapped_column(String, nullable=True)


class RecurrenceRule(Base):
    __tablename__ = "recurrence_rules"
    __table_args__ = (
        CheckConstraint(
            "frequency IN ('daily', 'weekly')", name="ck_occurance_frequency"
        ),
    )
    recurrence_rule_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.project_id"), nullable=False
    )
    title: Mapped[str] = mapped_column(String, nullable=False)
    priority: Mapped[str] = mapped_column(String, nullable=False)
    frequency: Mapped[str] = mapped_column(String, nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    local_time: Mapped[time] = mapped_column(Time, nullable=False)
    timezone: Mapped[str] = mapped_column(String, nullable=False)
    active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default="true"
    )


class TaskOccurrence(Base):
    __tablename__ = "task_occurrences"
    __table_args__ = (
        UniqueConstraint(
            "recurrence_rule_id", "occurrence_date", name="uq_rule_occurrence_date"
        ),
        CheckConstraint(
            "status IN ('pending', 'completed', 'wont_do')", name="ck_occurrence_status"
        ),
    )

    occurrence_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    recurrence_rule_id: Mapped[int] = mapped_column(
        ForeignKey("recurrence_rules.recurrence_rule_id"), nullable=False
    )
    occurrence_date: Mapped[date] = mapped_column(Date, nullable=False)
    due_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    status: Mapped[str] = mapped_column(
        String, nullable=False, default="pending", server_default="pending"
    )
    completed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
