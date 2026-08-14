"""
monitor.py
----------
Healthcare vital-signs monitoring module.
Validates incoming vitals, detects abnormal values, and produces
human-readable health alerts with severity levels.
"""

from dataclasses import dataclass, field
from typing import List


# ── Normal ranges (inclusive) ─────────────────────────────────────────────────
RANGES = {
    "heart_rate": {
        "critical_low": 40,
        "low":          60,
        "high":         100,
        "critical_high": 150,
        "unit":         "bpm",
        "label":        "Heart Rate",
    },
    "spo2": {
        "critical_low": 90,
        "low":          95,
        "high":         100,   # SpO2 cannot exceed 100 %
        "critical_high": 100,
        "unit":         "%",
        "label":        "SpO2",
    },
    "temperature": {
        "critical_low": 35.0,
        "low":          36.1,
        "high":         37.2,
        "critical_high": 39.5,
        "unit":         "°C",
        "label":        "Body Temperature",
    },
}


@dataclass
class Alert:
    """Represents a single health alert for one vital sign."""
    vital: str          # e.g. "heart_rate"
    label: str          # e.g. "Heart Rate"
    value: float
    unit: str
    severity: str       # "normal" | "warning" | "critical"
    message: str
    advice: str


@dataclass
class MonitorResult:
    """Aggregated result of a vitals monitoring check."""
    alerts: List[Alert] = field(default_factory=list)
    overall_status: str = "normal"   # "normal" | "warning" | "critical"
    summary: str = ""


def _classify(vital_key: str, value: float) -> Alert:
    """
    Classify a single vital reading and build an Alert.

    Args:
        vital_key: One of "heart_rate", "spo2", "temperature".
        value:     The measured value.

    Returns:
        Alert with severity and advisory message.
    """
    r = RANGES[vital_key]
    label = r["label"]
    unit = r["unit"]

    if value <= r["critical_low"]:
        severity = "critical"
        direction = "dangerously low"
        advice = "Seek emergency medical attention immediately."
    elif value < r["low"]:
        severity = "warning"
        direction = "below normal"
        advice = "Monitor closely and consult a healthcare provider."
    elif value > r["critical_high"]:
        severity = "critical"
        direction = "dangerously high"
        advice = "Seek emergency medical attention immediately."
    elif value > r["high"]:
        severity = "warning"
        direction = "above normal"
        advice = "Monitor closely and consult a healthcare provider."
    else:
        severity = "normal"
        direction = "within normal range"
        advice = "No action required. Continue routine monitoring."

    message = f"{label} is {direction}: {value} {unit}."
    return Alert(vital_key, label, value, unit, severity, message, advice)


def check_vitals(heart_rate: float, spo2: float, temperature: float) -> MonitorResult:
    """
    Evaluate all three vitals and return a MonitorResult.

    Args:
        heart_rate:  Heart rate in bpm.
        spo2:        Blood oxygen saturation in %.
        temperature: Body temperature in °C.

    Returns:
        MonitorResult with per-vital Alerts and an overall status.
    """
    readings = {
        "heart_rate": heart_rate,
        "spo2": spo2,
        "temperature": temperature,
    }

    alerts: List[Alert] = []
    severities = []

    for key, val in readings.items():
        alert = _classify(key, val)
        alerts.append(alert)
        severities.append(alert.severity)

    # Overall status = worst individual severity
    if "critical" in severities:
        overall = "critical"
        summary = (
            "⚠️ CRITICAL: One or more vitals are at dangerous levels. "
            "Please seek emergency medical care immediately."
        )
    elif "warning" in severities:
        overall = "warning"
        summary = (
            "⚠️ WARNING: Some vitals are outside the normal range. "
            "Please consult a healthcare provider as soon as possible."
        )
    else:
        overall = "normal"
        summary = "✅ All vitals are within normal limits. Keep up the good work!"

    return MonitorResult(alerts=alerts, overall_status=overall, summary=summary)


def format_monitor_response(result: MonitorResult) -> dict:
    """
    Serialize a MonitorResult into a JSON-safe dict for the Flask API.

    Args:
        result: MonitorResult from check_vitals().

    Returns:
        dict ready to be returned as JSON.
    """
    return {
        "overall_status": result.overall_status,
        "summary": result.summary,
        "alerts": [
            {
                "vital": a.vital,
                "label": a.label,
                "value": a.value,
                "unit": a.unit,
                "severity": a.severity,
                "message": a.message,
                "advice": a.advice,
            }
            for a in result.alerts
        ],
    }
