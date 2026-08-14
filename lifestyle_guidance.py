from sqlalchemy.orm import Session
from app.models import ReportFinding, ExplicitDiagnosis, PrescriptionItem, MedicalReport


def generate_personalized_guidance(db: Session, patient_id: int) -> dict:
    """
    Computes cautious, evidence-grounded diet and lifestyle suggestions
    based strictly on available lab findings, explicit diagnoses, and prescriptions.
    """
    # 1. Query Patient Evidence
    diagnoses = db.query(ExplicitDiagnosis).filter(ExplicitDiagnosis.patient_id == patient_id).all()
    findings = db.query(ReportFinding).join(MedicalReport).filter(
        MedicalReport.patient_id == patient_id
    ).all()
    prescriptions = db.query(PrescriptionItem).join(MedicalReport).filter(
        MedicalReport.patient_id == patient_id,
        MedicalReport.document_type == "prescription"
    ).all()

    # Query manual vitals
    from app.models import PatientVital
    vitals = db.query(PatientVital).filter(PatientVital.patient_id == patient_id).all()

    # Extract conditions and metrics
    has_diabetes_dx = any("diabetes" in d.diagnosis.lower() for d in diagnoses)
    has_hypertension_dx = any("hypertension" in d.diagnosis.lower() for d in diagnoses)
    has_anemia_dx = any("anemia" in d.diagnosis.lower() for d in diagnoses)

    glucose_high = any(f.parameter == "Glucose" and f.status == "HIGH" for f in findings)
    hba1c_high = any(f.parameter == "HbA1c" and f.status == "HIGH" for f in findings)
    
    # Blood pressure is high if either lab findings indicate HIGH or manual vitals show systolic >= 130 or diastolic >= 80
    bp_high = any(f.parameter == "Blood pressure" and f.status == "HIGH" for f in findings)
    vitals_bp_high = any(
        v.vital_type == "blood_pressure" and (
            (v.value_systolic is not None and v.value_systolic >= 130) or 
            (v.value_diastolic is not None and v.value_diastolic >= 80)
        )
        for v in vitals
    )
    bp_high = bp_high or vitals_bp_high

    hb_low = any(f.parameter == "Hemoglobin" and f.status == "LOW" for f in findings)
    rbc_low = any(f.parameter == "RBC" and f.status == "LOW" for f in findings)

    has_metformin = any("metformin" in item.medicine_name.lower() for item in prescriptions)
    has_lisinopril = any("lisinopril" in item.medicine_name.lower() for item in prescriptions)

    # 2. Determine Personalization Level
    level = "Level 1 — General healthy guidance"
    reason = "No specific chronic condition biomarkers or clinical diagnoses exist in your history. General healthy principles are shown."
    
    if has_diabetes_dx or has_hypertension_dx or has_anemia_dx:
        level = "Level 3 — Explicit diagnosis guidance"
        reason = "A clinical diagnosis matching a chronic condition was resolved in your records. General condition-specific management strategies are shown."
    elif glucose_high or hba1c_high or bp_high or hb_low or rbc_low or prescriptions:
        level = "Level 2 — Cautious biomarker/prescription guidance"
        reason = "Your records contain elevated parameters or prescriptions. Cautious guidelines matching these indications are shown."

    # 3. Assemble Guidance Modules
    diet_principles = []
    foods_to_include = []
    foods_to_limit = []
    lifestyle_habits = [
        "Aim for 7 to 9 hours of quality sleep per night.",
        "Stay well-hydrated by drinking water throughout the day (aim for 2 to 3 liters, unless medically restricted).",
        "Manage stress through techniques like mindfulness, yoga, or deep breathing."
    ]
    activity_guidelines = [
        "Aim for at least 150 minutes of moderate-intensity aerobic exercise (e.g. brisk walking) per week, plus strength training twice a week."
    ]
    warnings = []

    # Diabetic indicators
    if has_diabetes_dx or glucose_high or hba1c_high or has_metformin:
        diet_principles.append("Focus on carbohydrate consistency and low glycemic index foods to help regulate blood glucose levels.")
        foods_to_include.extend(["Non-starchy vegetables (spinach, broccoli)", "Lean proteins (chicken, fish, tofu)", "High-fiber whole grains (oats, quinoa)"])
        foods_to_limit.extend(["Sugary beverages, sodas, and juices", "Refined grains (white bread, white rice)", "Sweets, pastries, and added sugars"])
        
        if has_metformin:
            warnings.append("⚠️ Medication Safety: Avoid excessive alcohol consumption while taking Metformin to minimize the risk of lactic acidosis.")

    # Hypertensive indicators
    if has_hypertension_dx or bp_high or has_lisinopril:
        diet_principles.append("Adopt low-sodium dietary patterns, such as the DASH diet, focusing on potassium and magnesium-rich inputs.")
        foods_to_include.extend(["Fresh fruits (bananas, oranges)", "Leafy green vegetables", "Low-fat dairy", "Nuts, seeds, and legumes"])
        foods_to_limit.extend(["High-sodium canned foods and pre-packaged meals", "Processed meats (sausages, bacon)", "Excessive table salt"])
        
        if has_lisinopril:
            warnings.append("⚠️ Medication Safety: Consult your physician before taking potassium supplements or using salt substitutes containing potassium while on Lisinopril.")

    # Anemic indicators
    if has_anemia_dx or hb_low or rbc_low:
        diet_principles.append("Ensure adequate dietary iron intake combined with sources of Vitamin C to enhance absorption.")
        foods_to_include.extend(["Iron-rich foods (lean red meat, poultry, beans, lentils)", "Dark leafy greens (spinach, kale)", "Vitamin C sources (citrus fruits, bell peppers) to boost absorption"])
        foods_to_limit.extend(["Drinking tea or coffee with meals (tannins can reduce iron absorption)", "Calcium-rich foods in excessive amounts immediately after iron meals"])

    # Fallback to General healthy principles if empty
    if not diet_principles:
        diet_principles.append("Consume a balanced, nutrient-dense diet containing a wide variety of whole foods.")
        foods_to_include.extend(["Variety of fresh fruits and vegetables", "Lean protein sources", "Whole grains", "Healthy fats (olive oil, avocados)"])
        foods_to_limit.extend(["Ultra-processed foods", "Excessive saturated fats and trans fats", "Sugary snacks and desserts"])

    # 4. Meal Structure Example
    meal_structure = {
        "Breakfast": "A source of complex carbohydrates paired with lean protein (e.g. oatmeal topped with berries and ground flaxseeds, or eggs with spinach).",
        "Lunch": "A large portion of leafy greens or mixed vegetables, a portion of lean protein, and a healthy fat dressing.",
        "Dinner": "Baked or grilled fish or chicken, steamed non-starchy vegetables (like asparagus or zucchini), and a small side of brown rice or sweet potato.",
        "Snacks": "A handful of raw almonds or walnuts, or sliced cucumber with hummus."
    }

    # 5. Missing Inputs Checklist
    missing_info = []
    # Check if weight/BMI exists (vitals will be implemented in Phase 11)
    missing_info.extend([
        "Accurate body weight and Body Mass Index (BMI)",
        "Food allergies or intolerances (e.g. gluten, lactose, nuts)",
        "Dietary preferences or restrictions (e.g. vegetarian, vegan, halal)",
        "Current level of daily physical activity",
        "Renal function metrics (such as GFR/Creatinine, which are critical for specifying exact protein or fluid limits)"
    ])

    return {
        "level": level,
        "reason": reason,
        "diet_principles": diet_principles,
        "foods_to_include": list(set(foods_to_include)),
        "foods_to_limit": list(set(foods_to_limit)),
        "meal_structure": meal_structure,
        "lifestyle_habits": lifestyle_habits,
        "activity_guidelines": activity_guidelines,
        "warnings": warnings,
        "missing_info": missing_info,
        "safety_note": (
            "Safety Warning: The diet and lifestyle guidance provided is for informational and educational purposes only. "
            "It does not constitute a medically prescribed diet or treatment plan. "
            "Never stop or modify your medication dosages without consulting your doctor. "
            "Always discuss any significant lifestyle or dietary modifications with a qualified healthcare professional."
        ),
        "sources": "World Health Organization (WHO), American Heart Association (AHA), American Diabetes Association (ADA)"
    }
