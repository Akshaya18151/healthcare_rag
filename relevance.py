import re
from sqlalchemy.orm import Session
from app.models import ReportFinding, MedicalReport

# Map user query keywords to standard medical finding parameters
RELEVANCE_MAP = {
    r"sugar|glucose|diabet|hba1c|fasting": ["Glucose", "HbA1c", "Hemoglobin A1c"],
    r"bp|blood pressure|systolic|diastolic|hypertension": ["Blood pressure", "BP", "Systolic", "Diastolic"],
    r"pulse|heart rate|bpm|tachycardia|bradycardia": ["Heart rate", "Pulse"],
    r"oxygen|spo2|saturation|hypoxia": ["SpO2"],
    r"hemoglobin|hb|anemia|iron": ["Hemoglobin"],
    r"cholesterol|lipid|ldl|hdl|triglycerid": ["Cholesterol", "LDL", "HDL", "Triglycerides"],
    r"platelet|plt|thrombocyt": ["Platelets"],
    r"wbc|white blood|leukocyt": ["WBC", "White blood cells"],
    r"rbc|red blood|erythrocyt": ["RBC", "Red blood cells"],
    r"temp|temperature|fever|feverish": ["Temperature"]
}

def identify_relevant_parameters(question: str) -> list[str]:
    """Analyzes a question and extracts matching parameter names from the keyword map."""
    relevant_parameters = []
    question_lower = question.lower()
    
    for pattern, params in RELEVANCE_MAP.items():
        if re.search(pattern, question_lower):
            relevant_parameters.extend(params)
            
    return list(set(relevant_parameters))


def get_relevant_findings(db: Session, patient_id: int, question: str) -> list[ReportFinding]:
    """
    Retrieves finding records that are directly relevant to the user's question.
    If no specific keywords are detected, returns all recent findings as fallback context.
    """
    relevant_params = identify_relevant_parameters(question)
    
    query = db.query(ReportFinding).join(MedicalReport).filter(
        MedicalReport.patient_id == patient_id
    )
    
    if relevant_params:
        # Filter by relevant parameters
        findings = query.filter(ReportFinding.parameter.in_(relevant_params)).all()
    else:
        # Fallback to recent findings across all parameters (latest per parameter)
        all_findings = query.order_by(MedicalReport.report_date.desc()).all()
        # Deduplicate to keep only the latest finding for each parameter
        seen_params = set()
        findings = []
        for f in all_findings:
            if f.parameter not in seen_params:
                seen_params.add(f.parameter)
                findings.append(f)
                
    return findings
