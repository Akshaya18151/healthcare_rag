import re
from sqlalchemy.orm import Session
from app.models import ReportFinding, MedicalReport

def parse_numeric_value(val_str: str) -> float | None:
    """Helper to parse a float value from a string containing numbers and units."""
    # Find any float or integer number pattern
    match = re.search(r"[-+]?\d*\.\d+|\d+", val_str)
    if match:
        try:
            return float(match.group())
        except ValueError:
            return None
    return None


def get_finding_trends(db: Session, patient_id: int, parameter_name: str) -> dict:
    """
    Evaluates historical trend direction, latest value, previous value,
    and percentage change for a specific laboratory/clinical parameter.
    Does NOT compare values with different units.
    """
    # Query findings matching the parameter name belonging to this patient
    findings = db.query(ReportFinding).join(MedicalReport).filter(
        MedicalReport.patient_id == patient_id,
        ReportFinding.parameter == parameter_name
    ).order_by(MedicalReport.report_date.asc()).all()

    if not findings:
        return {
            "parameter": parameter_name,
            "latest_value": None,
            "previous_value": None,
            "difference": None,
            "pct_change": None,
            "direction": "UNKNOWN",
            "message": "No findings found for this parameter."
        }

    if len(findings) == 1:
        return {
            "parameter": parameter_name,
            "latest_value": findings[0].value,
            "previous_value": None,
            "difference": None,
            "pct_change": None,
            "direction": "UNKNOWN",
            "message": "Only one finding recorded. Insufficient historical data for trend analysis."
        }

    latest = findings[-1]
    previous = findings[-2]

    # Guard: Incompatible units
    if latest.unit != previous.unit:
        return {
            "parameter": parameter_name,
            "latest_value": latest.value,
            "previous_value": previous.value,
            "difference": None,
            "pct_change": None,
            "direction": "UNKNOWN",
            "unit_latest": latest.unit,
            "unit_previous": previous.unit,
            "message": "Warning: Parameter values have incompatible units and cannot be compared."
        }

    val_latest = parse_numeric_value(latest.value)
    val_previous = parse_numeric_value(previous.value)

    # Guard: Non-numeric values
    if val_latest is None or val_previous is None:
        return {
            "parameter": parameter_name,
            "latest_value": latest.value,
            "previous_value": previous.value,
            "difference": None,
            "pct_change": None,
            "direction": "UNKNOWN",
            "message": "Non-numeric values cannot be analyzed for trend direction."
        }

    difference = val_latest - val_previous
    
    if val_previous != 0:
        pct_change = (difference / val_previous) * 100.0
    else:
        pct_change = 0.0

    if abs(difference) < 1e-5:
        direction = "STABLE"
    elif difference > 0:
        direction = "INCREASING"
    else:
        direction = "DECREASING"

    return {
        "parameter": parameter_name,
        "latest_value": latest.value,
        "previous_value": previous.value,
        "difference": round(difference, 2),
        "pct_change": round(pct_change, 2),
        "direction": direction,
        "unit": latest.unit,
        "message": f"Trend detected: {direction} from {previous.value} to {latest.value} {latest.unit}."
    }


def get_vital_trends(db: Session, patient_id: int, vital_type: str) -> dict:
    """
    Evaluates historical trend direction, latest value, and difference
    for a specific patient vital type.
    """
    from app.models import PatientVital
    vitals = db.query(PatientVital).filter(
        PatientVital.patient_id == patient_id,
        PatientVital.vital_type == vital_type
    ).order_by(PatientVital.measurement_date.asc()).all()

    if not vitals:
        return {
            "vital_type": vital_type,
            "latest_value": None,
            "previous_value": None,
            "direction": "UNKNOWN",
            "message": "No measurements recorded."
        }

    if len(vitals) == 1:
        v = vitals[0]
        val_str = f"{v.value_systolic}/{v.value_diastolic}" if vital_type == "blood_pressure" else f"{v.value_numeric} {v.unit}"
        return {
            "vital_type": vital_type,
            "latest_value": val_str,
            "previous_value": None,
            "direction": "UNKNOWN",
            "message": "Only one reading recorded. Insufficient historical data for trend analysis."
        }

    latest = vitals[-1]
    previous = vitals[-2]

    if vital_type == "blood_pressure":
        val_latest = latest.value_systolic
        val_previous = previous.value_systolic
        latest_str = f"{latest.value_systolic}/{latest.value_diastolic}"
        previous_str = f"{previous.value_systolic}/{previous.value_diastolic}"
    else:
        val_latest = latest.value_numeric
        val_previous = previous.value_numeric
        latest_str = f"{val_latest} {latest.unit}"
        previous_str = f"{val_previous} {previous.unit}"

    difference = val_latest - val_previous
    if abs(difference) < 1e-5:
        direction = "STABLE"
    elif difference > 0:
        direction = "INCREASING"
    else:
        direction = "DECREASING"

    return {
        "vital_type": vital_type,
        "latest_value": latest_str,
        "previous_value": previous_str,
        "difference": round(difference, 2),
        "direction": direction,
        "message": f"Trend is {direction}."
    }

