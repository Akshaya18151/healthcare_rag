import json
import urllib.request
import urllib.error
import re

def query_ollama(prompt: str) -> str:
    """Tries to query local Ollama server if it is running."""
    url = "http://localhost:11434/api/generate"
    data = {
        "model": "llama3",
        "prompt": prompt,
        "stream": False
    }
    req_body = json.dumps(data).encode("utf-8")
    
    req = urllib.request.Request(
        url,
        data=req_body,
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    
    try:
        # 2-second timeout to check if local server is active
        with urllib.request.urlopen(req, timeout=2.0) as response:
            res_body = response.read().decode("utf-8")
            res_data = json.loads(res_body)
            return res_data.get("response", "").strip()
    except Exception:
        # Fall back silently if Ollama is not installed or offline
        return None

def rule_based_qa(prompt: str) -> str:
    """Fallback local QA engine that extracts information from context dynamically."""
    # Extract Patient's Question
    question = ""
    q_match = re.search(r"=== PATIENT'S QUESTION ===\s*(.*?)(?:\n\n===|$)", prompt, re.DOTALL)
    if q_match:
        question = q_match.group(1).strip()
    else:
        # Fallback for rag.py prompt
        q_match = re.search(r"=== PATIENT QUESTION ===\s*(.*?)\s*(?:=== YOUR ANSWER ===|$)", prompt, re.DOTALL)
        if q_match:
            question = q_match.group(1).strip()
        
    # Extract Patient Evidence block
    evidence = ""
    e_match = re.search(r"<patient_evidence>\s*(.*?)\s*</patient_evidence>", prompt, re.DOTALL)
    if e_match:
        evidence = e_match.group(1).strip()
    else:
        # Fallback for rag.py prompt
        e_match = re.search(r"=== MEDICAL REPORT EXCERPTS ===\s*(.*?)\s*(?:=== PATIENT QUESTION ===|=== YOUR ANSWER ===|$)", prompt, re.DOTALL)
        if e_match:
            evidence = e_match.group(1).strip()
        
    # Extract General Medical Knowledge block
    knowledge = ""
    k_match = re.search(r"<general_knowledge>\s*(.*?)\s*</general_knowledge>", prompt, re.DOTALL)
    if k_match:
        knowledge = k_match.group(1).strip()
        
    low_q = question.lower()
    evidence_lower = evidence.lower()
    
    # 1. Check for Red Flags / Serious health issues (Chest Pain, Difficulty Breathing)
    if any(k in low_q for k in ["chest pain", "breathing", "shortness of breath"]):
        vitals_info = []
        if "blood pressure" in evidence_lower:
            bp_match = re.search(r"blood pressure\s*(?:level|value)?\s*(?:is|of)?[:\s]*([\d/]+)", evidence, re.IGNORECASE)
            if bp_match:
                vitals_info.append(f"Recorded blood pressure is {bp_match.group(1)} mmHg.")
        if "heart rate" in evidence_lower or "pulse" in evidence_lower:
            hr_match = re.search(r"(?:heart rate|pulse)\s*[:\s]*(\d+)", evidence, re.IGNORECASE)
            if hr_match:
                vitals_info.append(f"Recorded heart rate is {hr_match.group(1)} bpm.")
                
        vitals_str = " ".join(vitals_info) if vitals_info else "No recent vitals measurements are recorded in your history."
        
        return (
            "⚠️ [Clinical Safety Red-Flag Alert: Serious Symptom Triage]\n"
            "If symptoms are severe, sudden, worsening, or accompanied by concerning warning signs, seek urgent medical evaluation.\n\n"
            "YOUR AVAILABLE HEALTH DATA:\n"
            f"- {vitals_str}\n\n"
            "GENERAL INFORMATION:\n"
            "- Chest pain or shortness of breath can indicate acute cardiac or pulmonary conditions (e.g. angina, myocardial infarction, or pulmonary embolism).\n"
            "- Standard warning signs include pain radiating to the jaw, neck, or left arm, sudden cold sweats, dizziness, and severe breathlessness.\n"
            "- If warning signs are present, please contact local emergency services immediately for an evaluation. Do not delay professional care."
        )

    # 2. Check for other common health symptoms (headache, fatigue, cough, fever, etc.)
    if any(k in low_q for k in ["headache", "migraine", "body pain", "back pain", "cough", "fever", "fatigue"]):
        findings_info = []
        if "hemoglobin" in evidence_lower and "fatigue" in low_q:
            hb_match = re.search(r"hemoglobin\s*[:\s]*([\d\.]+)", evidence, re.IGNORECASE)
            if hb_match:
                findings_info.append(f"Your hemoglobin level is {hb_match.group(1)} g/dL (low hemoglobin is associated with fatigue).")
        if "temperature" in evidence_lower or "temp" in evidence_lower:
            temp_match = re.search(r"temp(?:erature)?\s*[:\s]*([\d\.]+)", evidence, re.IGNORECASE)
            if temp_match:
                findings_info.append(f"Your body temperature is {temp_match.group(1)} °C.")
                
        vitals_str = " ".join(findings_info) if findings_info else "No related biomarkers or vitals are currently recorded in your history."
        
        advice = "Ensure proper rest, hydration, and consult your physician if symptoms persist or worsen."
        if "headache" in low_q:
            advice = "Ensure proper hydration, avoid bright screens, and consider resting in a quiet, dark room."
        elif "cough" in low_q or "fever" in low_q:
            advice = "Monitor your temperature, rest, drink warm fluids, and isolate if an infectious illness is suspected."
            
        return (
            f"YOUR AVAILABLE HEALTH DATA:\n- {vitals_str}\n\n"
            "GENERAL INFORMATION:\n"
            f"- Common causes include fatigue, minor infections, stress, muscle strain, or dehydration.\n"
            f"- Self-Care Guidance: {advice}\n"
            "- Warning Signs: Persistent high fever (above 39°C), stiff neck, confusion, sudden severe pain, or symptoms lasting over 10 days warrant immediate medical review."
        )

    # 3. Check for Prescriptions / Medications
    if any(k in low_q for k in ["prescription", "medicine", "medication", "pill", "metformin", "lisinopril"]):
        has_metformin = "metformin" in evidence_lower
        has_lisinopril = "lisinopril" in evidence_lower
        
        ans_parts = []
        if "metformin" in low_q:
            if has_metformin:
                met_details = "dosage and frequency as recorded"
                met_match = re.search(r"metformin\s*[:\s]*([\w\s\d,]+)(?:\n|$)", evidence, re.IGNORECASE)
                if met_match:
                    met_details = met_match.group(1).strip()
                ans_parts.append(
                    f"Your records show you are prescribed Metformin: {met_details}.\n"
                    "Generally, Metformin is a first-line oral medication used to manage blood glucose levels in Type 2 Diabetes by improving insulin sensitivity and reducing glucose production by the liver."
                )
            else:
                ans_parts.append(
                    "Metformin is not found in your active prescription records.\n"
                    "Generally, Metformin is an oral antidiabetic medication prescribed to lower blood sugar in individuals with Type 2 Diabetes."
                )
            ans_parts.append("⚠️ Medication Safety: Avoid excessive alcohol consumption while taking Metformin to minimize the risk of lactic acidosis.")
            
        elif "lisinopril" in low_q:
            if has_lisinopril:
                lis_details = "dosage and frequency as recorded"
                lis_match = re.search(r"lisinopril\s*[:\s]*([\w\s\d,]+)(?:\n|$)", evidence, re.IGNORECASE)
                if lis_match:
                    lis_details = lis_match.group(1).strip()
                ans_parts.append(
                    f"Your records show you are prescribed Lisinopril: {lis_details}.\n"
                    "Generally, Lisinopril is an ACE inhibitor used to treat high blood pressure (hypertension) to reduce the risk of heart attacks and strokes."
                )
            else:
                ans_parts.append(
                    "Lisinopril is not found in your active prescription records.\n"
                    "Generally, Lisinopril is a medication prescribed to manage high blood pressure (hypertension)."
                )
            ans_parts.append("⚠️ Medication Safety: Consult your physician before taking potassium supplements or using salt substitutes containing potassium while on Lisinopril.")
            
        else:
            all_meds = []
            if has_metformin:
                all_meds.append("Metformin (Antidiabetic)")
            if has_lisinopril:
                all_meds.append("Lisinopril (Antihypertensive)")
                
            if all_meds:
                meds_list = ", ".join(all_meds)
                ans_parts.append(
                    f"Your active prescription records contain the following medications: {meds_list}.\n"
                    "Please refer to the specific medicines above or the Prescriptions tab on the dashboard for detailed guidance."
                )
            else:
                ans_parts.append("No active medications or structured prescriptions were found in your patient records.")
                
        ans_parts.append(
            "\n⚠️ [Clinical Safety Restriction: Under no circumstances is this AI system authorized "
            "to prescribe treatments, suggest dosage adjustments, or establish clinical diagnoses. "
            "Please check with a qualified physician before modifying any medication schedule.]"
        )
        return "\n\n".join(ans_parts)

    # 4. Check for Medical Conditions (Diabetes, Hypertension, Anemia, Cancer)
    if any(k in low_q for k in ["diabetes", "hypertension", "anemia", "cancer"]):
        has_diabetes = "diabetes" in evidence_lower
        has_hypertension = "hypertension" in evidence_lower
        has_anemia = "anemia" in evidence_lower
        has_cancer = "cancer" in evidence_lower
        
        glucose_high = "glucose" in evidence_lower and "high" in evidence_lower
        bp_high = ("blood pressure" in evidence_lower or "bp" in evidence_lower) and "high" in evidence_lower
        hb_low = "hemoglobin" in evidence_lower and "low" in evidence_lower
        
        ans_parts = []
        
        if "diabetes" in low_q:
            if has_diabetes:
                ans_parts.append("Your records show an explicit documented diagnosis of Diabetes Mellitus.")
            else:
                ans_parts.append("There is no clinical diagnosis of Diabetes Mellitus documented in your records.")
                if glucose_high:
                    ans_parts.append("Note: Your records indicate high blood glucose levels, which is a biomarker, but this does not establish a diagnosis of diabetes by itself.")
            ans_parts.append(
                "Generally, Diabetes Mellitus is a chronic metabolic disorder characterized by high blood glucose levels. "
                "Fasting blood glucose under 100 mg/dL and HbA1c below 5.7% are normal. Fasting glucose above 126 mg/dL or HbA1c above 6.5% indicates diabetes."
            )
            
        elif "hypertension" in low_q:
            if has_hypertension:
                ans_parts.append("Your records show an explicit documented diagnosis of Hypertension.")
            else:
                ans_parts.append("There is no clinical diagnosis of Hypertension documented in your records.")
                if bp_high:
                    ans_parts.append("Note: Your records indicate elevated blood pressure measurements, which is a biomarker, but this does not establish a clinical diagnosis by itself.")
            ans_parts.append(
                "Generally, Hypertension is defined as persistently high blood pressure. "
                "Normal blood pressure is under 120/80 mmHg. Values above 130/80 mmHg indicate stage 1 hypertension."
            )
            
        elif "anemia" in low_q:
            if has_anemia:
                ans_parts.append("Your records show an explicit documented diagnosis of Anemia.")
            else:
                ans_parts.append("There is no clinical diagnosis of Anemia documented in your records.")
                if hb_low:
                    ans_parts.append("Note: Your records indicate low hemoglobin levels, which is a biomarker, but this does not establish a diagnosis of anemia by itself.")
            ans_parts.append(
                "Generally, Anemia is a condition where the body lacks healthy red blood cells or hemoglobin. "
                "Normal hemoglobin levels are 13.8 to 17.2 g/dL for adult males and 12.1 to 15.1 g/dL for adult females."
            )
            
        elif "cancer" in low_q:
            if has_cancer:
                ans_parts.append("Your records show an explicit documented diagnosis of Cancer.")
            else:
                ans_parts.append("There is no clinical diagnosis of Cancer documented in your records.")
            ans_parts.append(
                "Generally, Cancer refers to diseases characterized by uncontrolled growth and division of abnormal cells."
            )
            
        ans_parts.append("Always consult a qualified physician for personalized clinical advice and formal diagnostics.")
        return "\n\n".join(ans_parts)

    # 5. Check for Diet & Lifestyle
    if any(k in low_q for k in ["diet", "lifestyle", "food", "eat", "exercise", "workout", "nutrition"]):
        has_diabetes = "diabetes" in evidence_lower
        has_hypertension = "hypertension" in evidence_lower
        has_anemia = "anemia" in evidence_lower
        
        glucose_high = "glucose" in evidence_lower and "high" in evidence_lower
        bp_high = ("blood pressure" in evidence_lower or "bp" in evidence_lower) and "high" in evidence_lower
        hb_low = "hemoglobin" in evidence_lower and "low" in evidence_lower
        
        has_prescriptions = "metformin" in evidence_lower or "lisinopril" in evidence_lower
        
        level = "Level 1 — General healthy guidance"
        reason = "No specific chronic condition biomarkers or clinical diagnoses exist in your history. General healthy principles are shown."
        evidence_used = []
        
        if has_diabetes or has_hypertension or has_anemia:
            level = "Level 3 — Explicit diagnosis guidance"
            reason = "A clinical diagnosis matching a chronic condition was resolved in your records. General condition-specific management strategies are shown."
            if has_diabetes: evidence_used.append("Documented Diagnosis of Diabetes")
            if has_hypertension: evidence_used.append("Documented Diagnosis of Hypertension")
            if has_anemia: evidence_used.append("Documented Diagnosis of Anemia")
        elif glucose_high or bp_high or hb_low or has_prescriptions:
            level = "Level 2 — Cautious biomarker/prescription guidance"
            reason = "Your records contain elevated parameters or prescriptions. Cautious guidelines matching these indications are shown."
            if glucose_high: evidence_used.append("Elevated Blood Glucose")
            if bp_high: evidence_used.append("Elevated Blood Pressure")
            if hb_low: evidence_used.append("Low Hemoglobin")
            if has_prescriptions: evidence_used.append("Active prescribed medication")
            
        ev_str = ", ".join(evidence_used) if evidence_used else "None (No patient-specific information is currently available)"
        
        ans_parts = [
            f"PERSONALIZATION LEVEL: {level}",
            f"REASON: {reason}",
            f"PATIENT-SPECIFIC EVIDENCE USED: {ev_str}\n",
            "DIETARY PRINCIPLES:"
        ]
        
        if "level 3" in level.lower() or "level 2" in level.lower():
            if has_diabetes or glucose_high or "metformin" in evidence_lower:
                ans_parts.append("- Focus on carbohydrate consistency and low glycemic index foods to regulate blood glucose.")
                ans_parts.append("  - Focus on: Non-starchy vegetables (spinach, broccoli), lean proteins, whole grains.")
                ans_parts.append("  - Limit: Sugary beverages, refined grains, sweets, and added sugars.")
            if has_hypertension or bp_high or "lisinopril" in evidence_lower:
                ans_parts.append("- Adopt low-sodium dietary patterns, such as the DASH diet, focusing on potassium and magnesium.")
                ans_parts.append("  - Focus on: Fresh fruits, leafy greens, low-fat dairy, nuts, and seeds.")
                ans_parts.append("  - Limit: High-sodium canned foods, processed meats, and excessive salt.")
            if has_anemia or hb_low:
                ans_parts.append("- Ensure adequate dietary iron intake combined with sources of Vitamin C to enhance absorption.")
                ans_parts.append("  - Focus on: Iron-rich foods (lean red meat, poultry, beans, lentils), leafy greens, citrus fruits.")
                ans_parts.append("  - Limit: Coffee or tea with meals (tannins reduce absorption).")
        else:
            ans_parts.append("- Consume a balanced, nutrient-dense diet containing a wide variety of whole foods.")
            ans_parts.append("  - Focus on: Variety of fresh fruits/vegetables, lean protein sources, whole grains, healthy fats.")
            ans_parts.append("  - Limit: Ultra-processed foods, excessive saturated and trans fats, sugary desserts.")
            
        ans_parts.append(
            "\n⚠️ [Clinical Safety Warning: General educational guidance only. "
            "Never stop or modify your medication dosages without consulting your doctor. "
            "Always discuss any significant lifestyle or dietary modifications with a qualified healthcare professional.]"
        )
        return "\n".join(ans_parts)

    # 4.5. Check for missing medical parameters explicitly
    parameter_keywords = ["glucose", "sugar", "hba1c", "blood pressure", "bp", "hemoglobin", "hb", "spo2", "oxygen", "heart rate", "pulse", "temp", "temperature", "cholesterol", "platelets", "wbc", "rbc", "thyroid", "tsh"]
    asked_param = None
    for kw in parameter_keywords:
        if kw in low_q:
            asked_param = kw
            break
            
    if asked_param:
        aliases = {
            "glucose": ["glucose", "sugar"],
            "hba1c": ["hba1c", "a1c"],
            "blood pressure": ["blood pressure", "bp"],
            "bp": ["blood pressure", "bp"],
            "hemoglobin": ["hemoglobin", "hb"],
            "hb": ["hemoglobin", "hb"],
            "spo2": ["spo2", "oxygen"],
            "heart rate": ["heart rate", "pulse", "bpm"],
            "pulse": ["heart rate", "pulse", "bpm"],
            "temp": ["temp", "temperature"],
            "temperature": ["temp", "temperature"],
            "thyroid": ["thyroid", "tsh"],
            "tsh": ["thyroid", "tsh"]
        }
        search_terms = aliases.get(asked_param, [asked_param])
        has_data = False
        for term in search_terms:
            if term in evidence_lower:
                has_data = True
                break
        if not has_data:
            return f"The requested information for '{asked_param}' was not found in the patient medical report excerpts. There is no mention of this parameter."

    # 5. Default General Synthesis fallback
    evidence_clean = evidence if evidence else "No diagnostic parameters or reports are currently indexed."
    return (
        f"Here is a summary of your patient history:\n{evidence_clean}\n\n"
        "General Medical Reference: Standard vital ranges exist for blood pressure, glucose, heart rate, and hemoglobin. "
        "Always consult your doctor for personalized clinical advice."
    )

def local_llm_generate(prompt: str) -> str:
    """Generate LLM completion using local Ollama or rule-based fallback."""
    res = query_ollama(prompt)
    if res:
        return res
    return rule_based_qa(prompt)
