from sqlalchemy.orm import Session
from app.models import Patient, MedicalReport, ReportFinding
from .history import get_recent_reports
from .memory import get_diagnoses, get_medications, get_symptoms
from .relevance import get_relevant_findings

class PatientContextService:
    @staticmethod
    def get_patient(db: Session, patient_id: int) -> Patient | None:
        """Fetch patient by ID."""
        return db.query(Patient).filter(Patient.id == patient_id).first()

    @staticmethod
    def get_reports(db: Session, patient_id: int) -> list[MedicalReport]:
        """Fetch all medical reports for the patient."""
        return db.query(MedicalReport).filter(MedicalReport.patient_id == patient_id).all()

    @staticmethod
    def get_report_findings(db: Session, patient_id: int) -> list[ReportFinding]:
        """Fetch all findings extracted from reports belonging to the patient."""
        return db.query(ReportFinding).join(MedicalReport).filter(
            MedicalReport.patient_id == patient_id
        ).all()

    @staticmethod
    def get_recent_findings(db: Session, patient_id: int, limit: int = 15) -> list[ReportFinding]:
        """Fetch recent findings ordered by report date descending."""
        return db.query(ReportFinding).join(MedicalReport).filter(
            MedicalReport.patient_id == patient_id
        ).order_by(MedicalReport.report_date.desc()).limit(limit).all()

    @staticmethod
    def get_abnormal_findings(db: Session, patient_id: int) -> list[ReportFinding]:
        """Fetch findings that have been flagged as HIGH, LOW, ABNORMAL, or REVIEW_REQUIRED."""
        abnormal_statuses = ["HIGH", "LOW", "ABNORMAL", "REVIEW_REQUIRED"]
        return db.query(ReportFinding).join(MedicalReport).filter(
            MedicalReport.patient_id == patient_id,
            ReportFinding.status.in_(abnormal_statuses)
        ).all()

    @staticmethod
    def get_explicit_diagnoses(db: Session, patient_id: int) -> list[dict]:
        """Fetch diagnoses explicitly extracted from documents."""
        records = get_diagnoses(db, patient_id)
        return [{"id": r.id, "diagnosis": r.diagnosis, "confidence": r.confidence, "source_report_id": r.report_id} for r in records]

    @staticmethod
    def get_medications(db: Session, patient_id: int) -> list[dict]:
        """Fetch medications explicitly extracted from documents."""
        records = get_medications(db, patient_id)
        return [{"id": r.id, "medication_name": r.medication_name, "dosage": r.dosage, "frequency": r.frequency, "confidence": r.confidence, "source_report_id": r.report_id} for r in records]

    @staticmethod
    def get_symptoms(db: Session, patient_id: int) -> list[dict]:
        """Fetch symptoms explicitly recorded for the patient."""
        records = get_symptoms(db, patient_id)
        return [{"id": r.id, "symptom": r.symptom, "confidence": r.confidence, "source_report_id": r.report_id} for r in records]

    @classmethod
    def build_context(cls, db: Session, patient_id: int) -> dict:
        """Builds a full, structured static context representation for the patient."""
        patient = cls.get_patient(db, patient_id)
        if not patient:
            return {}

        reports = get_recent_reports(db, patient_id, limit=5)
        findings = cls.get_recent_findings(db, patient_id, limit=10)
        abnormal = cls.get_abnormal_findings(db, patient_id)
        diagnoses = cls.get_explicit_diagnoses(db, patient_id)
        medications = cls.get_medications(db, patient_id)
        symptoms = cls.get_symptoms(db, patient_id)

        context = {
            "patient_info": {
                "id": patient.id,
                "first_name": patient.first_name,
                "last_name": patient.last_name,
                "date_of_birth": patient.date_of_birth,
                "gender": patient.gender
            },
            "recent_reports": [{"id": r.id, "filename": r.filename, "report_date": r.report_date} for r in reports],
            "recent_findings": [{"parameter": f.parameter, "value": f.value, "unit": f.unit, "status": f.status} for f in findings],
            "flagged_findings": [{"parameter": f.parameter, "value": f.value, "unit": f.unit, "status": f.status} for f in abnormal],
            "explicit_diagnoses": [d["diagnosis"] for d in diagnoses],
            "medications": [f"{m['medication_name']} ({m['dosage'] or 'N/A'})" for m in medications],
            "symptoms": [s["symptom"] for s in symptoms]
        }
        return context

    @classmethod
    def build_relevant_context(cls, db: Session, patient_id: int, question: str) -> dict:
        """Builds a condensed, relevance-filtered context tailored for a specific question."""
        patient = cls.get_patient(db, patient_id)
        if not patient:
            return {}

        reports = get_recent_reports(db, patient_id, limit=5)
        findings = get_relevant_findings(db, patient_id, question)
        abnormal = cls.get_abnormal_findings(db, patient_id)
        
        # Only fetch diagnoses, symptoms, and medications if they might relate to the question
        diagnoses = cls.get_explicit_diagnoses(db, patient_id)
        medications = cls.get_medications(db, patient_id)
        symptoms = cls.get_symptoms(db, patient_id)

        context = {
            "patient_info": {
                "id": patient.id,
                "first_name": patient.first_name,
                "last_name": patient.last_name
            },
            "recent_reports": [{"id": r.id, "filename": r.filename, "report_date": r.report_date} for r in reports],
            "relevant_findings": [{"parameter": f.parameter, "value": f.value, "unit": f.unit, "status": f.status, "confidence": getattr(f.report, "confidence", 1.0)} for f in findings],
            "flagged_findings": [{"parameter": f.parameter, "value": f.value, "unit": f.unit, "status": f.status} for f in abnormal],
            "explicit_diagnoses": [d["diagnosis"] for d in diagnoses],
            "medications": [f"{m['medication_name']} ({m['dosage'] or 'N/A'})" for m in medications],
            "symptoms": [s["symptom"] for s in symptoms]
        }
        return context
