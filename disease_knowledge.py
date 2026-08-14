# Local trusted disease knowledge database
DISEASE_KNOWLEDGE_BASE = {
    "cancer": {
        "id": "cancer",
        "name": "Cancer",
        "category": "Oncology",
        "overview": "Cancer refers to a large group of diseases characterized by the uncontrolled growth and division of abnormal cells that can invade and destroy surrounding healthy tissues.",
        "types": "Carcinoma (skin/tissue lining), Sarcoma (bone/soft tissue), Leukemia (blood/bone marrow), Lymphoma (immune system), and CNS cancers.",
        "symptoms": "Unexplained weight loss, chronic fatigue, persistent pain, changes in skin/moles, unusual bleeding or bruising, and persistent cough.",
        "causes": "Genetic mutations, carcinogen exposures (tobacco, radiation, asbestos), chronic infections (HPV, Hepatitis), obesity, and immune deficiencies.",
        "risk_factors": "Advanced age, family history of cancer, smoking, poor diet, lack of physical activity, and excessive alcohol consumption.",
        "diagnostic_tests": "Biopsy (definitive), imaging scans (CT, MRI, PET, ultrasound), blood chemistry, and tumor marker laboratory tests.",
        "general_treatment": "Surgery, chemotherapy, radiation therapy, immunotherapy, hormone therapy, and targeted drug therapies.",
        "warning_signs": "A thickening or lump in any part of the body, changes in bowel/bladder habits, non-healing sores, and difficulty swallowing.",
        "prevention": "Avoid tobacco, limit sun exposure, maintain a healthy diet and weight, get vaccinated (HPV, Hep B), and undergo routine screenings.",
        "seek_care": "Schedule medical evaluation for any new, persistent, or unexplained physical symptoms.",
        "sources": "World Health Organization (WHO), National Cancer Institute (NCI)"
    },
    "diabetes": {
        "id": "diabetes",
        "name": "Diabetes Mellitus",
        "category": "Endocrine & Metabolic",
        "overview": "Diabetes Mellitus is a chronic metabolic disorder characterized by elevated levels of blood glucose (blood sugar) due to defects in insulin secretion, insulin action, or both.",
        "types": "Type 1 Diabetes (autoimmune insulin deficiency), Type 2 Diabetes (insulin resistance and relative deficiency), and Gestational Diabetes (during pregnancy).",
        "symptoms": "Increased thirst (polydipsia), frequent urination (polyuria), extreme hunger, unexplained weight loss, fatigue, blurry vision, and slow-healing sores.",
        "causes": "Autoimmune destruction of pancreatic beta cells (Type 1); obesity, sedentary lifestyle, and genetic predisposition (Type 2).",
        "risk_factors": "Overweight/obesity, lack of exercise, family history of diabetes, high blood pressure, and abnormal cholesterol levels.",
        "diagnostic_tests": "Fasting Blood Glucose (FBG), Oral Glucose Tolerance Test (OGTT), HbA1c test, and Random Plasma Glucose test.",
        "general_treatment": "Healthy eating, regular physical activity, blood glucose monitoring, oral medications (e.g., Metformin), and insulin therapy.",
        "warning_signs": "Severe dehydration, rapid breathing, confusion, sweet-smelling breath (diabetic ketoacidosis), or loss of consciousness.",
        "prevention": "Maintain a healthy body weight, engage in at least 150 minutes of moderate exercise per week, and limit refined sugars.",
        "seek_care": "Seek medical advice if experiencing persistent symptoms or if standard screening tests return abnormal blood glucose results.",
        "sources": "American Diabetes Association (ADA), World Health Organization (WHO)"
    },
    "hypertension": {
        "id": "hypertension",
        "name": "Hypertension (High Blood Pressure)",
        "category": "Cardiovascular",
        "overview": "Hypertension is a common cardiovascular condition in which the long-term force of blood against artery walls is persistently high enough to cause health issues, such as heart disease and stroke.",
        "types": "Primary (Essential) Hypertension (no identifiable cause, develops gradually) and Secondary Hypertension (caused by an underlying condition like kidney disease).",
        "symptoms": "Often asymptomatic (called the 'silent killer'). Severe hypertension can cause headaches, shortness of breath, nosebleeds, chest pain, and visual changes.",
        "causes": "High sodium intake, physical inactivity, chronic stress, genetics, age, and renal or endocrine disease.",
        "risk_factors": "Family history, advanced age, obesity, tobacco use, high-salt diet, excessive alcohol consumption, and chronic kidney disease.",
        "diagnostic_tests": "Regular blood pressure cuff monitoring (sphygmomanometer), ambulatory monitoring, electrocardiogram (ECG), and echocardiogram.",
        "general_treatment": "Sodium restriction (DASH diet), weight management, regular exercise, limiting alcohol, and antihypertensive medications (e.g. Lisinopril, beta-blockers).",
        "warning_signs": "Hypertensive crisis (systolic > 180 or diastolic > 120 mmHg) accompanied by severe chest pain, headache, vision changes, or shortness of breath.",
        "prevention": "Eat a low-sodium diet rich in fruits/vegetables, exercise regularly, avoid tobacco, and manage stress levels.",
        "seek_care": "Get blood pressure checked at least once a year. Seek emergency care for hypertensive crisis symptoms.",
        "sources": "American Heart Association (AHA), World Health Organization (WHO)"
    },
    "anemia": {
        "id": "anemia",
        "name": "Anemia",
        "category": "Hematology",
        "overview": "Anemia is a medical condition in which the body does not have enough healthy red blood cells (RBCs) or hemoglobin to carry sufficient oxygen to your body's tissues, leading to chronic weakness.",
        "types": "Iron Deficiency Anemia (most common), Vitamin Deficiency Anemia (B12/folate), Aplastic Anemia, Hemolytic Anemia, and Sickle Cell Anemia.",
        "symptoms": "Fatigue, weakness, pale or yellowish skin, irregular heartbeat, shortness of breath, dizziness, cold hands and feet, and chest pain.",
        "causes": "Blood loss, inadequate production of red blood cells, or accelerated destruction of red blood cells.",
        "risk_factors": "Diet lacking in iron and vitamins, intestinal disorders (e.g., celiac disease), pregnancy, chronic diseases (e.g., kidney failure), and genetics.",
        "diagnostic_tests": "Complete Blood Count (CBC) measuring hemoglobin, hematocrit, and RBC counts; serum iron, ferritin, and transferrin tests.",
        "general_treatment": "Iron and vitamin supplements, dietary changes (eating red meat, leafy greens), treating underlying causes, or blood transfusions.",
        "warning_signs": "Severe shortness of breath, fainting (syncope), chest pain, rapid heart rate, or extreme paleness.",
        "prevention": "Eat a nutrient-rich diet containing iron, folate, vitamin B12, and vitamin C (which increases iron absorption).",
        "seek_care": "Consult a healthcare provider for fatigue that is persistent, unexplained, or interferes with daily tasks.",
        "sources": "National Heart, Lung, and Blood Institute (NHLBI), Mayo Clinic"
    }
}


def lookup_disease_knowledge(key: str) -> dict | None:
    """Retrieves structured disease metadata using case-insensitive key or disease ID."""
    if not key:
        return None
    key_clean = key.strip().lower()
    
    # Try exact match or substring match
    if key_clean in DISEASE_KNOWLEDGE_BASE:
        return DISEASE_KNOWLEDGE_BASE[key_clean]
        
    for k, val in DISEASE_KNOWLEDGE_BASE.items():
        if k in key_clean or key_clean in k or key_clean in val["name"].lower():
            return val
            
    return None
