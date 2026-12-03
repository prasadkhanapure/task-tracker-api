from datetime import UTC, datetime
from typing import Annotated
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, text
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Project, RecurrenceRule, TaskOccurrence
from app.schemas import (
    GenerateOccurrencesRequest,
    RecurrenceAnalyticsResponse,
    RecurrenceRuleCreate,
    RecurrenceRuleResponse,
    TaskOccurrenceResponse,
    TaskOccurrenceUpdate,
)
from app.services.recurrence_service import calculate_occurrence_dates

router = APIRouter(prefix="/recurrence-rules", tags=["RecurrenceRules"])


@router.post("/", status_code=201, response_model=RecurrenceRuleResponse)
def create_recurrence_rule(
    payload: RecurrenceRuleCreate, db: Annotated[Session, Depends(get_db)]
):

    project = db.get(Project, payload.project_id)
    if project is None:
        raise HTTPException(
            status_code=404,
            detail="Project not found",
        )

    try:
        ZoneInfo(payload.timezone)
    except ZoneInfoNotFoundError:
        raise HTTPException(
            status_code=422,
            detail="Invalid timezone",
        )

    new_rule = RecurrenceRule(
        project_id=payload.project_id,
        title=payload.title,
        priority=payload.priority,
        frequency=payload.frequency,
        start_date=payload.start_date,
        local_time=payload.local_time,
        timezone=payload.timezone,
    )

    try:
        db.add(new_rule)
        db.commit()
        db.refresh(new_rule)
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(status_code=500, detail="Unable to create Recurrence Rule")

    return new_rule


@router.post("/{recurrence_rule_id}/generate")
def generate_occurrences(
    recurrence_rule_id: int,
    payload: GenerateOccurrencesRequest,
    db: Annotated[Session, Depends(get_db)],
):

    if payload.end_date < payload.start_date:
        raise HTTPException(
            status_code=422, detail="End data can not be before start date"
        )

    number_of_days = (payload.end_date - payload.start_date).days + 1

    if number_of_days > 31:
        raise HTTPException(
            status_code=422,
            detail="Maximum allowed range is 31 days",
        )

    rule = db.get(RecurrenceRule, recurrence_rule_id)

    if rule is None:
        raise HTTPException(status_code=404, detail="Rule not found")
    if not rule.active:
        raise HTTPException(status_code=409, detail="Rule is inactive")

    occurrence_dates = calculate_occurrence_dates(
        frequency=rule.frequency,
        rule_start_date=rule.start_date,
        range_start=payload.start_date,
        range_end=payload.end_date,
    )

    new_occurrences = []

    for occurrence_date in occurrence_dates:
        due_at = datetime.combine(
            occurrence_date, rule.local_time, tzinfo=ZoneInfo(rule.timezone)
        )

        new_occurrences.append(
            {
                "recurrence_rule_id": rule.recurrence_rule_id,
                "occurrence_date": occurrence_date,
                "due_at": due_at,
                "status": "pending",
            }
        )

    if not new_occurrences:
        return {"generated": 0}

    insert_statement = (
        insert(TaskOccurrence)
        .values(new_occurrences)
        .on_conflict_do_nothing(constraint="uq_rule_occurrence_date")
        .returning(TaskOccurrence.occurrence_id)
    )

    try:
        created_ids = db.scalars(insert_statement).all()
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(status_code=500, detail="Unable to generate occurrence")

    return {"generated": len(created_ids)}


@router.get(
    "/{recurrence_rule_id}/occurrences", response_model=list[TaskOccurrenceResponse]
)
def get_occurrences(recurrence_rule_id: int, db: Annotated[Session, Depends(get_db)]):
    rule = db.get(RecurrenceRule, recurrence_rule_id)

    if rule is None:
        raise HTTPException(status_code=404, detail="Rule not found!")

    statement = (
        select(TaskOccurrence)
        .where(TaskOccurrence.recurrence_rule_id == recurrence_rule_id)
        .order_by(TaskOccurrence.occurrence_date)
    )

    occurrences = db.scalars(statement).all()
    return occurrences


@router.patch(
    "/{recurrence_rule_id}/occurrences/{occurrence_id}",
    response_model=TaskOccurrenceResponse,
)
def update_occurrence_status(
    recurrence_rule_id: int,
    occurrence_id: int,
    payload: TaskOccurrenceUpdate,
    db: Annotated[Session, Depends(get_db)],
):

    statement = select(TaskOccurrence).where(
        TaskOccurrence.recurrence_rule_id == recurrence_rule_id,
        TaskOccurrence.occurrence_id == occurrence_id,
    )

    occurrence = db.scalar(statement)

    if occurrence is None:
        raise HTTPException(status_code=404, detail="Occurrence is not found.")

    if occurrence.status == payload.status:
        return occurrence

    occurrence.status = payload.status

    if payload.status == "completed":
        occurrence.completed_at = datetime.now(UTC)
    else:
        occurrence.completed_at = None

    try:
        db.commit()
        db.refresh(occurrence)

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500, detail="Unable to update occurrence status"
        )

    return occurrence


@router.get("/analytics", response_model=list[RecurrenceAnalyticsResponse])
def get_reccurrence_analytics(db: Annotated[Session, Depends(get_db)]):
    statement = text("""
            WITH occurrence_stats AS (
                SELECT
                    recurrence_rule_id,
                    COUNT(*) AS total_occurrences,

                    COUNT(*) FILTER (
                        WHERE status = 'completed'
                    ) AS completed_occurrences,

                    COUNT(*) FILTER (
                        WHERE status = 'pending'
                    ) AS pending_occurrences,

                    COUNT(*) FILTER (
                        WHERE status = 'wont_do'
                    ) AS wont_do_occurrences

                FROM task_occurrences
                WHERE due_at <= NOW()
                GROUP BY recurrence_rule_id
            ),

            completion_stats AS (
                SELECT
                    *,
                    completed_occurrences * 100.0 / total_occurrences
                        AS completion_rate
                FROM occurrence_stats
            )

            SELECT
                rule.recurrence_rule_id,
                rule.title,
                stats.total_occurrences,
                stats.completed_occurrences,
                stats.pending_occurrences,
                stats.wont_do_occurrences,
                ROUND(stats.completion_rate, 2) AS completion_rate,

                DENSE_RANK() OVER (
                    ORDER BY stats.completion_rate DESC
                ) AS rank

            FROM completion_stats AS stats

            INNER JOIN recurrence_rules AS rule
                ON rule.recurrence_rule_id = stats.recurrence_rule_id

            ORDER BY stats.completion_rate DESC, rule.recurrence_rule_id;
        """)

    analytics = db.execute(statement).mappings().all()
    return analytics
