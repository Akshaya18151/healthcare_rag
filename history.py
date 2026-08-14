from sqlalchemy.orm import Session
from app.models import MedicalReport

def get_recent_reports(db: Session, patient_id: int, limit: int = 10) -> list[MedicalReport]:
    """Retrieve the patient's reports ordered by upload date descending."""
    return db.query(MedicalReport).filter(
        MedicalReport.patient_id == patient_id
    ).order_by(MedicalReport.upload_date.desc()).limit(limit).all()


def get_reports_by_date(db: Session, patient_id: int, start_date: str, end_date: str) -> list[MedicalReport]:
    """Retrieve patient's reports uploaded within a specific date range."""
    return db.query(MedicalReport).filter(
        MedicalReport.patient_id == patient_id,
        MedicalReport.report_date >= start_date,
        MedicalReport.report_date <= end_date
    ).order_by(MedicalReport.report_date.desc()).all()


def get_reports_by_type(db: Session, patient_id: int, report_type: str) -> list[MedicalReport]:
    """Retrieve patient's reports matching a specific category/type."""
    return db.query(MedicalReport).filter(
        MedicalReport.patient_id == patient_id,
        MedicalReport.report_type == report_type
    ).order_by(MedicalReport.report_date.desc()).all()
