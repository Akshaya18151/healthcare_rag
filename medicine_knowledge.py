import difflib

# Local trusted medicine knowledge base
MEDICINE_KNOWLEDGE_BASE = {
    "Metformin": {
        "id": "med_metformin",
        "name": "Metformin",
        "category": "Antidiabetic",
        "purpose": "Helps control blood sugar levels in patients with type 2 diabetes.",
        "side_effects": "Nausea, diarrhea, abdominal pain, metallic taste.",
        "warnings": "Should not be used in severe kidney disease or metabolic acidosis."
    },
    "Atorvastatin": {
        "id": "med_atorvastatin",
        "name": "Atorvastatin",
        "category": "Statin (Cholesterol-lowering)",
        "purpose": "Lowers 'bad' cholesterol (LDL) and triglycerides, and raises 'good' cholesterol (HDL).",
        "side_effects": "Muscle pain, diarrhea, joint pain, mild nausea.",
        "warnings": "Avoid excessive alcohol intake. Discontinue if unexplained muscle weakness occurs."
    },
    "Amoxicillin": {
        "id": "med_amoxicillin",
        "name": "Amoxicillin",
        "category": "Penicillin Antibiotic",
        "purpose": "Treats various bacterial infections (e.g., ear, nose, throat, skin, or urinary tract infections).",
        "side_effects": "Diarrhea, rash, nausea, yeast infection.",
        "warnings": "Must complete the full prescribed course. Do not take if allergic to penicillin."
    },
    "Ibuprofen": {
        "id": "med_ibuprofen",
        "name": "Ibuprofen",
        "category": "Nonsteroidal Anti-inflammatory Drug (NSAID)",
        "purpose": "Reduces hormones that cause pain, fever, and inflammation in the body.",
        "side_effects": "Stomach upset, mild heartburn, dizziness, headache.",
        "warnings": "Take with food to minimize gastric discomfort. Do not use before or after heart bypass surgery."
    },
    "Lisinopril": {
        "id": "med_lisinopril",
        "name": "Lisinopril",
        "category": "ACE Inhibitor (Antihypertensive)",
        "purpose": "Treats high blood pressure (hypertension) or heart failure, and improves survival after heart attacks.",
        "side_effects": "Dry cough, dizziness, headache, fatigue.",
        "warnings": "Do not take during pregnancy. Monitor blood pressure and kidney function regularly."
    },
    "Albuterol": {
        "id": "med_albuterol",
        "name": "Albuterol",
        "category": "Bronchodilator",
        "purpose": "Relaxes airway muscles to improve breathing. Used for asthma, COPD, or exercise-induced bronchospasm.",
        "side_effects": "Tremors, nervousness, headache, rapid heart rate.",
        "warnings": "Use rescue inhaler exactly as directed. Seek emergency care if breathing issues persist."
    },
    "Paracetamol": {
        "id": "med_paracetamol",
        "name": "Paracetamol",
        "category": "Analgesic / Antipyretic (Pain Reliever)",
        "purpose": "Relieves mild to moderate pain (headache, muscle ache) and reduces fever.",
        "side_effects": "Rare side effects when taken at normal doses; potential liver damage at high doses.",
        "warnings": "Strictly do not exceed 4000 mg in 24 hours. Check other cold remedies to prevent accidental overdose."
    }
}


def lookup_medicine_knowledge(name: str) -> dict | None:
    """
    Look up medicine information from the knowledge base using exact or close matching.
    Returns the dictionary item if found, otherwise None.
    """
    if not name:
        return None
        
    name_clean = name.strip().capitalize()
    
    # Try exact match first
    if name_clean in MEDICINE_KNOWLEDGE_BASE:
        return MEDICINE_KNOWLEDGE_BASE[name_clean]
        
    # Fallback to close matching (cutoff 0.8)
    candidates = list(MEDICINE_KNOWLEDGE_BASE.keys())
    close_matches = difflib.get_close_matches(name_clean, candidates, n=1, cutoff=0.8)
    if close_matches:
        return MEDICINE_KNOWLEDGE_BASE[close_matches[0]]
        
    return None
