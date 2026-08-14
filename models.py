from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Index, Text
from sqlalchemy.orm import relationship
from .database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    
    patients = relationship("Patient", back_populates="user", cascade="all, delete-orphan")
    conversations = relationship("Conversation", back_populates="user", cascade="all, delete-orphan")



class Patient(Base):
    __tablename__ = "patients"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    date_of_birth = Column(String, nullable=True)
    gender = Column(String, nullable=True)
    
    user = relationship("User", back_populates="patients")
    reports = relationship("MedicalReport", back_populates="patient", cascade="all, delete-orphan")
    timeline_events = relationship("TimelineEvent", back_populates="patient", cascade="all, delete-orphan")
    diagnoses = relationship("ExplicitDiagnosis", back_populates="patient", cascade="all, delete-orphan")
    medications = relationship("ExplicitMedication", back_populates="patient", cascade="all, delete-orphan")
    symptoms = relationship("ExplicitSymptom", back_populates="patient", cascade="all, delete-orphan")
    conversations = relationship("Conversation", back_populates="patient", cascade="all, delete-orphan")
    vitals = relationship("PatientVital", back_populates="patient", cascade="all, delete-orphan")




class MedicalReport(Base):
    __tablename__ = "medical_reports"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    filename = Column(String, nullable=False)
    doc_id = Column(String, unique=True, index=True, nullable=False)
    upload_date = Column(DateTime, default=datetime.utcnow)
    report_date = Column(String, nullable=True, index=True)
    report_type = Column(String, nullable=True)
    status = Column(String, default="processed") # processed, failed
    ocr_used = Column(Boolean, default=False)
    handwriting_detected = Column(Boolean, default=False)
    document_type = Column(String, default="report", index=True)
    uncertainty_status = Column(String, nullable=True)
    confidence = Column(Float, default=1.0)
    extracted_text = Column(Text, nullable=True)
    
    patient = relationship("Patient", back_populates="reports")
    findings = relationship("ReportFinding", back_populates="report", cascade="all, delete-orphan")
    diagnoses = relationship("ExplicitDiagnosis", back_populates="report")
    medications = relationship("ExplicitMedication", back_populates="report")
    symptoms = relationship("ExplicitSymptom", back_populates="report")
    prescription_items = relationship("PrescriptionItem", back_populates="report", cascade="all, delete-orphan")


    __table_args__ = (
        Index("idx_reports_patient_date", "patient_id", "report_date"),
    )


class ReportFinding(Base):
    __tablename__ = "report_findings"
    
    id = Column(Integer, primary_key=True, index=True)
    report_id = Column(Integer, ForeignKey("medical_reports.id"), nullable=False, index=True)
    parameter = Column(String, nullable=False, index=True) # test_name
    value = Column(String, nullable=False)
    unit = Column(String, nullable=True)
    status = Column(String, default="UNKNOWN") # NORMAL, HIGH, LOW, ABNORMAL, UNKNOWN, REVIEW_REQUIRED
    is_uncertain = Column(Boolean, default=False)
    warning = Column(String, nullable=True)
    
    report = relationship("MedicalReport", back_populates="findings")


class ExplicitDiagnosis(Base):
    __tablename__ = "explicit_diagnoses"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    report_id = Column(Integer, ForeignKey("medical_reports.id"), nullable=True, index=True)
    diagnosis = Column(String, nullable=False, index=True)
    date_recorded = Column(DateTime, default=datetime.utcnow)
    confidence = Column(Float, default=1.0)
    source = Column(String, nullable=True)

    patient = relationship("Patient", back_populates="diagnoses")
    report = relationship("MedicalReport", back_populates="diagnoses")


class ExplicitMedication(Base):
    __tablename__ = "explicit_medications"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    report_id = Column(Integer, ForeignKey("medical_reports.id"), nullable=True, index=True)
    medication_name = Column(String, nullable=False, index=True)
    dosage = Column(String, nullable=True)
    frequency = Column(String, nullable=True)
    date_recorded = Column(DateTime, default=datetime.utcnow)
    confidence = Column(Float, default=1.0)
    source = Column(String, nullable=True)

    patient = relationship("Patient", back_populates="medications")
    report = relationship("MedicalReport", back_populates="medications")


class ExplicitSymptom(Base):
    __tablename__ = "explicit_symptoms"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    report_id = Column(Integer, ForeignKey("medical_reports.id"), nullable=True, index=True)
    symptom = Column(String, nullable=False, index=True)
    date_recorded = Column(DateTime, default=datetime.utcnow)
    confidence = Column(Float, default=1.0)
    source = Column(String, nullable=True)

    patient = relationship("Patient", back_populates="symptoms")
    report = relationship("MedicalReport", back_populates="symptoms")


class TimelineEvent(Base):
    __tablename__ = "timeline_events"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    event_type = Column(String, nullable=False) # REPORT_UPLOADED, REPORT_ANALYZED, FINDING_RECORDED
    event_date = Column(DateTime, nullable=False, index=True)
    source_type = Column(String, nullable=False) # report, finding, diagnosis, medication, symptom
    source_id = Column(Integer, nullable=False)
    summary = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    patient = relationship("Patient", back_populates="timeline_events")


class Conversation(Base):
    __tablename__ = "conversations"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    title = Column(String, nullable=False, default="New Conversation")
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, index=True)
    
    user = relationship("User", back_populates="conversations")
    patient = relationship("Patient", back_populates="conversations")
    messages = relationship("ChatMessage", back_populates="conversation", cascade="all, delete-orphan")


class ChatMessage(Base):
    __tablename__ = "chat_messages"
    
    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"), nullable=False, index=True)
    role = Column(String, nullable=False) # user or assistant
    content = Column(Text, nullable=False)
    language = Column(String, nullable=True) # en, ta, tanglish
    sources_json = Column(Text, nullable=True) # JSON string array representing references
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    conversation = relationship("Conversation", back_populates="messages")


class PrescriptionItem(Base):
    __tablename__ = "prescription_items"
    
    id = Column(Integer, primary_key=True, index=True)
    report_id = Column(Integer, ForeignKey("medical_reports.id"), nullable=False, index=True)
    medicine_name = Column(String, nullable=False, index=True)
    dosage = Column(String, nullable=True)
    frequency = Column(String, nullable=True)
    duration = Column(String, nullable=True)
    route = Column(String, nullable=True)
    timing = Column(String, nullable=True)
    instructions = Column(String, nullable=True)
    confidence = Column(String, default="HIGH") # HIGH, MEDIUM, LOW, UNKNOWN
    is_uncertain = Column(Boolean, default=False)
    uncertainty_explanation = Column(String, nullable=True)
    
    report = relationship("MedicalReport", back_populates="prescription_items")


class PatientVital(Base):
    __tablename__ = "patient_vitals"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    vital_type = Column(String, nullable=False, index=True) # blood_pressure, heart_rate, spo2, temperature, weight
    value_systolic = Column(Float, nullable=True) # for BP
    value_diastolic = Column(Float, nullable=True) # for BP
    value_numeric = Column(Float, nullable=True) # for other vitals
    unit = Column(String, nullable=False) # mmHg, bpm, %, F, kg
    measurement_date = Column(DateTime, default=datetime.utcnow, index=True)
    source = Column(String, default="manual") # manual, report
    notes = Column(String, nullable=True)
    
    patient = relationship("Patient", back_populates="vitals")



