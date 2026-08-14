from sqlalchemy.orm import Session
from app.models import ExplicitDiagnosis, ExplicitMedication, ExplicitSymptom

def add_explicit_diagnosis(
    db: Session,
    patient_id: int,
    report_id: int | None,
    diagnosis: str,
    confidence: float = 1.0,
    source: str | None = None
) -> ExplicitDiagnosis:
    """Stores a confirmed diagnosis explicitly mentioned in the medical document."""
    # Check if duplicate already exists
    exists = db.query(ExplicitDiagnosis).filter(
        ExplicitDiagnosis.patient_id == patient_id,
        ExplicitDiagnosis.diagnosis == diagnosis
    ).first()
    if exists:
        return exists

    diag = ExplicitDiagnosis(
        patient_id=patient_id,
        report_id=report_id,
        diagnosis=diagnosis,
        confidence=confidence,
        source=source
    )
    db.add(diag)
    db.commit()
    db.refresh(diag)
    return diag


def add_explicit_medication(
    db: Session,
    patient_id: int,
    report_id: int | None,
    medication_name: str,
    dosage: str | None = None,
    frequency: str | None = None,
    confidence: float = 1.0,
    source: str | None = None
) -> ExplicitMedication:
    """Stores a medication record explicitly identified in clinical documents."""
    exists = db.query(ExplicitMedication).filter(
        ExplicitMedication.patient_id == patient_id,
        ExplicitMedication.medication_name == medication_name,
        ExplicitMedication.dosage == dosage
    ).first()
    if exists:
        return exists

    med = ExplicitMedication(
        patient_id=patient_id,
        report_id=report_id,
        medication_name=medication_name,
        dosage=dosage,
        frequency=frequency,
        confidence=confidence,
        source=source
    )
    db.add(med)
    db.commit()
    db.refresh(med)
    return med


def add_explicit_symptom(
    db: Session,
    patient_id: int,
    report_id: int | None,
    symptom: str,
    confidence: float = 1.0,
    source: str | None = None
) -> ExplicitSymptom:
    """Stores a symptom record explicitly identified in reports or patient input."""
    exists = db.query(ExplicitSymptom).filter(
        ExplicitSymptom.patient_id == patient_id,
        ExplicitSymptom.symptom == symptom
    ).first()
    if exists:
        return exists

    sym = ExplicitSymptom(
        patient_id=patient_id,
        report_id=report_id,
        symptom=symptom,
        confidence=confidence,
        source=source
    )
    db.add(sym)
    db.commit()
    db.refresh(sym)
    return sym


def get_diagnoses(db: Session, patient_id: int) -> list[ExplicitDiagnosis]:
    """Retrieve all diagnoses explicitly recorded for a patient."""
    return db.query(ExplicitDiagnosis).filter(ExplicitDiagnosis.patient_id == patient_id).all()


def get_medications(db: Session, patient_id: int) -> list[ExplicitMedication]:
    """Retrieve all medications explicitly recorded for a patient."""
    return db.query(ExplicitMedication).filter(ExplicitMedication.patient_id == patient_id).all()


def get_symptoms(db: Session, patient_id: int) -> list[ExplicitSymptom]:
    """Retrieve all symptoms explicitly recorded for a patient."""
    return db.query(ExplicitSymptom).filter(ExplicitSymptom.patient_id == patient_id).all()
