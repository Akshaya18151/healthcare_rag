from datetime import datetime
from sqlalchemy.orm import Session
from app.models import TimelineEvent

def get_timeline(db: Session, patient_id: int) -> list[TimelineEvent]:
    """Retrieves timeline events for a patient, ordered by event date descending."""
    return db.query(TimelineEvent).filter(
        TimelineEvent.patient_id == patient_id
    ).order_by(TimelineEvent.event_date.desc()).all()


def create_timeline_event(
    db: Session,
    patient_id: int,
    event_type: str,
    event_date: datetime,
    source_type: str,
    source_id: int,
    summary: str
) -> TimelineEvent:
    """Helper to record a new event on the patient's medical timeline."""
    event = TimelineEvent(
        patient_id=patient_id,
        event_type=event_type,
        event_date=event_date,
        source_type=source_type,
        source_id=source_id,
        summary=summary
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return event
