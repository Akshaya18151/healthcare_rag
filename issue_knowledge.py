# Local trusted health issues knowledge database
HEALTH_ISSUES_BASE = {
    # ── Common / Lower-Risk Pains ──
    "headache": {
        "id": "headache",
        "name": "Headache",
        "severity": "COMMON",
        "overview": "A headache is a very common condition characterized by pain or discomfort in the head or neck region. Most headaches are primary (tension-type or migraine) and not dangerous.",
        "symptoms": "Dull aching pain, tightness across the forehead, throbbing sensation, sensitivity to light/sound (migraines), or neck stiffness.",
        "causes": "Stress, fatigue, muscle strain, dehydration, sinus congestion, caffeine withdrawal, or eye strain.",
        "risk_factors": "Lack of sleep, irregular meals, high stress levels, poor posture, and excessive screen time.",
        "self_care": "Rest in a quiet/dark room, drink plenty of water, apply a warm or cold compress to the head, and practice gentle neck stretching.",
        "warning_signs": "Sudden onset of extremely severe pain ('thunderclap'), fever, confusion, difficulty speaking, double vision, or headache after a head injury.",
        "seek_care": "Seek emergency care for thunderclap headaches or headaches accompanied by neurological symptoms. Consult a physician for persistent daily headaches.",
        "sources": "World Health Organization (WHO), Mayo Clinic"
    },
    "back_pain": {
        "id": "back_pain",
        "name": "Mild Back Pain",
        "severity": "COMMON",
        "overview": "Mild back pain is a frequent physical discomfort, often localized to the lumbar (lower back) region, typically resolving with self-care within a few weeks.",
        "symptoms": "Muscle aches, shooting or stabbing pain, limited flexibility, or inability to stand upright comfortably.",
        "causes": "Muscle or ligament strain from improper lifting, poor posture, sedentary lifestyle, or mild degenerative disc changes.",
        "risk_factors": "Lack of exercise, excess body weight, occupational hazards (heavy lifting/sitting), and stress.",
        "self_care": "Remain active (avoid prolonged bed rest), perform gentle core strengthening and walking, apply heat or ice packs, and practice proper lifting mechanics.",
        "warning_signs": "Pain accompanied by numbness/weakness in legs, loss of bowel or bladder control, fever, unexplained weight loss, or pain after a fall/injury.",
        "seek_care": "Seek immediate care for leg weakness or bowel/bladder dysfunction. Consult a doctor for chronic pain that does not improve after 4 weeks.",
        "sources": "National Institute of Neurological Disorders and Stroke (NINDS)"
    },
    "common_cold": {
        "id": "common_cold",
        "name": "Common Cold",
        "severity": "COMMON",
        "overview": "The common cold is a viral infection of the upper respiratory tract. It is typically harmless, self-limiting, and resolves within 7 to 10 days.",
        "symptoms": "Runny or stuffy nose, sore throat, cough, congestion, mild body aches, low-grade fever, and sneezing.",
        "causes": "Infection by respiratory viruses, most commonly rhinoviruses.",
        "risk_factors": "A weakened immune system, seasonal changes (fall/winter), close contact with infected individuals, and poor hand hygiene.",
        "self_care": "Get plenty of rest, stay well-hydrated, gargle with warm salt water for throat relief, and use saline nasal drops to ease congestion.",
        "warning_signs": "High fever, difficulty breathing, wheezing, severe sore throat causing pain when swallowing, or symptoms worsening after starting to improve.",
        "seek_care": "Consult a doctor if symptoms persist beyond 10 days, or if you develop breathing difficulties or a high fever.",
        "sources": "Centers for Disease Control and Prevention (CDC)"
    },
    "fatigue": {
        "id": "fatigue",
        "name": "Fatigue",
        "severity": "COMMON",
        "overview": "Fatigue is a persistent feeling of tiredness, exhaustion, or lack of energy that is not relieved by rest. It can be a normal response to physical exertion or stress.",
        "symptoms": "Physical exhaustion, difficulty concentrating, low motivation, sleepiness, irritability, and slowed reflexes.",
        "causes": "Lack of sleep, high stress, poor nutrition, sedentary lifestyle, or mild viral infections.",
        "risk_factors": "Shift work, high-demand workloads, chronic stress, poor sleep hygiene, and irregular schedules.",
        "self_care": "Optimize sleep routines (7-9 hours), consume balanced meals, engage in regular physical activity, and practice stress-management techniques.",
        "warning_signs": "Fatigue accompanied by severe chest pain, shortness of breath, unexplained weight loss, fever, or feeling extremely depressed.",
        "seek_care": "Consult a healthcare provider for chronic, unexplained fatigue that lasts more than 2-3 weeks or impairs daily functioning.",
        "sources": "National Institutes of Health (NIH)"
    },
    # ── Serious / Red-Flag symptoms ──
    "chest_pain": {
        "id": "chest_pain",
        "name": "Chest Pain",
        "severity": "SERIOUS",
        "overview": "Chest pain is a critical symptom that can indicate a life-threatening cardiovascular emergency, such as a heart attack, or pulmonary embolism.",
        "symptoms": "Pressure, fullness, squeezing or aching pain in the center of the chest; radiating pain to the shoulder, arm, back, neck, or jaw.",
        "causes": "Myocardial infarction (heart attack), angina, pulmonary embolism, aortic dissection, pericarditis, gastroesophageal reflux (GERD), or panic attack.",
        "risk_factors": "History of cardiovascular disease, high blood pressure, high cholesterol, diabetes, smoking, and family history of heart disease.",
        "self_care": "Do NOT attempt self-care. Limit physical activity immediately, sit down, and seek professional emergency medical evaluation.",
        "warning_signs": "Pain radiating to jaw/left arm, shortness of breath, cold sweating, lightheadedness, nausea, or rapid heart rate.",
        "seek_care": "Call emergency medical services (e.g., 911) immediately. Do not drive yourself to the hospital.",
        "sources": "American Heart Association (AHA), World Health Organization (WHO)"
    },
    "difficulty_breathing": {
        "id": "difficulty_breathing",
        "name": "Difficulty Breathing",
        "severity": "SERIOUS",
        "overview": "Difficulty breathing (dyspnea) is a subjective feeling of air hunger or labored respiration, often signaling an acute cardiac or pulmonary impairment.",
        "symptoms": "Shortness of breath, rapid breathing (tachypnea), wheezing, gasping, chest tightness, or blue coloration of lips/fingernails (cyanosis).",
        "causes": "Asthma exacerbation, pneumonia, COPD flare-up, heart failure, pulmonary embolism, severe allergic reaction (anaphylaxis), or anxiety.",
        "risk_factors": "Smoking, chronic lung conditions, heart disease, history of severe allergies, and recent immobilization (risk of blood clots).",
        "self_care": "Avoid physical exertion. Assist the person to sit upright and use any prescribed emergency inhalers if available.",
        "warning_signs": "Inability to speak in full sentences, cyanosis (blue skin/lips), confusion, stridor (high-pitched gasping sound), or severe chest pain.",
        "seek_care": "Seek emergency medical care immediately for sudden onset, severe dyspnea, or blue coloration of skin/lips.",
        "sources": "American Lung Association (ALA)"
    },
    "severe_bleeding": {
        "id": "severe_bleeding",
        "name": "Severe Bleeding",
        "severity": "SERIOUS",
        "overview": "Severe bleeding refers to rapid, uncontrolled loss of blood from the circulatory system, which can quickly lead to shock, organ failure, or death.",
        "symptoms": "Spurting or continuous heavy flow of bright red or dark blood; dizziness, weakness, rapid pulse, and pale skin.",
        "causes": "Trauma, deep lacerations, arterial punctures, or bleeding disorders.",
        "risk_factors": "Hazardous occupations, recreational activities, use of blood-thinning medications, and bleeding conditions.",
        "self_care": "Apply firm, continuous direct pressure to the wound using clean dressings. Elevate the injured limb if possible. Do NOT remove soaked dressings; layer clean ones on top.",
        "warning_signs": "Bleeding that does not stop after 10 minutes of direct pressure, blood spurting from a wound, confusion, or cold, clammy skin.",
        "seek_care": "Seek immediate emergency medical care for any uncontrolled, rapid, or arterial bleeding.",
        "sources": "American Red Cross"
    }
}


def lookup_issue_knowledge(key: str) -> dict | None:
    """Retrieves structured health issue metadata using case-insensitive key or ID."""
    if not key:
        return None
    key_clean = key.strip().lower()
    
    if key_clean in HEALTH_ISSUES_BASE:
        return HEALTH_ISSUES_BASE[key_clean]
        
    for k, val in HEALTH_ISSUES_BASE.items():
        if k in key_clean or key_clean in k or key_clean in val["name"].lower():
            return val
            
    return None
