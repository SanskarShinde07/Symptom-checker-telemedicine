"""
Rule-based triage and condition mapping logic.

IMPORTANT MEDICAL SAFETY NOTES:
- This is not a medical diagnosis.
- Rules must be verified by a licensed doctor.
- Probabilities are placeholders.
"""

from typing import Dict, List, Set

# Red-flag symptoms that require immediate emergency attention
RED_FLAG_SYMPTOMS: Set[str] = {
    "chest pain",
    "severe chest pain",
    "difficulty breathing",
    "shortness of breath",
    "severe difficulty breathing",
    "loss of consciousness",
    "unconscious",
    "severe headache",
    "sudden severe headache",
    "severe abdominal pain",
    "severe pain",
    "seizure",
    "convulsion",
    "severe allergic reaction",
    "anaphylaxis",
    "severe bleeding",
    "uncontrolled bleeding",
    "stroke symptoms",
    "facial drooping",
    "slurred speech",
    "sudden weakness",
    "severe dizziness",
    "severe confusion",
    "high fever",  # > 40°C context
    "severe dehydration",
    "severe trauma",
    "severe burn",
}

# Common conditions database
COMMON_CONDITIONS: Dict[str, Dict] = {
    "Common Cold": {
        "symptoms": ["cough", "runny nose", "sneezing", "sore throat", "mild fever", "headache", "fatigue"],
        "typical_duration": ["days", "week"],
        "severity": ["mild", "moderate"],
    },
    "Influenza (Flu)": {
        "symptoms": ["fever", "chills", "body aches", "fatigue", "cough", "headache", "sore throat"],
        "typical_duration": ["week", "weeks"],
        "severity": ["moderate", "severe"],
    },
    "Upper Respiratory Infection": {
        "symptoms": ["cough", "sore throat", "runny nose", "congestion", "fever", "headache"],
        "typical_duration": ["days", "week"],
        "severity": ["mild", "moderate"],
    },
    "Gastroenteritis": {
        "symptoms": ["nausea", "vomiting", "diarrhea", "abdominal pain", "fever", "dehydration"],
        "typical_duration": ["days", "week"],
        "severity": ["mild", "moderate", "severe"],
    },
    "Migraine": {
        "symptoms": ["headache", "nausea", "sensitivity to light", "sensitivity to sound", "aura"],
        "typical_duration": ["hours", "days"],
        "severity": ["moderate", "severe"],
    },
    "Sinusitis": {
        "symptoms": ["facial pain", "congestion", "runny nose", "headache", "fever", "fatigue"],
        "typical_duration": ["days", "weeks"],
        "severity": ["mild", "moderate"],
    },
    "Bronchitis": {
        "symptoms": ["cough", "chest discomfort", "fatigue", "fever", "shortness of breath"],
        "typical_duration": ["week", "weeks"],
        "severity": ["mild", "moderate"],
    },
    "Urinary Tract Infection": {
        "symptoms": ["frequent urination", "burning urination", "pelvic pain", "fever", "cloudy urine"],
        "typical_duration": ["days"],
        "severity": ["mild", "moderate"],
    },
    "Allergic Reaction": {
        "symptoms": ["rash", "itching", "sneezing", "runny nose", "watery eyes", "swelling"],
        "typical_duration": ["hours", "days"],
        "severity": ["mild", "moderate", "severe"],
    },
    "Anxiety": {
        "symptoms": ["anxiety", "worry", "restlessness", "fatigue", "difficulty concentrating", "irritability"],
        "typical_duration": ["days", "weeks", "months"],
        "severity": ["mild", "moderate", "severe"],
    },
    "Depression": {
        "symptoms": ["sadness", "fatigue", "loss of interest", "sleep problems", "appetite changes"],
        "typical_duration": ["weeks", "months"],
        "severity": ["mild", "moderate", "severe"],
    },
    "Hypertension": {
        "symptoms": ["headache", "dizziness", "chest pain", "shortness of breath"],
        "typical_duration": ["chronic"],
        "severity": ["mild", "moderate", "severe"],
    },
}

# Symptom to condition mapping (many-to-many relationship)
SYMPTOM_CONDITION_MAP: Dict[str, List[str]] = {
    "fever": ["Common Cold", "Influenza (Flu)", "Upper Respiratory Infection", "Gastroenteritis", "Sinusitis", "Bronchitis", "Urinary Tract Infection"],
    "cough": ["Common Cold", "Influenza (Flu)", "Upper Respiratory Infection", "Bronchitis"],
    "headache": ["Common Cold", "Influenza (Flu)", "Upper Respiratory Infection", "Migraine", "Sinusitis", "Hypertension"],
    "sore throat": ["Common Cold", "Influenza (Flu)", "Upper Respiratory Infection"],
    "runny nose": ["Common Cold", "Upper Respiratory Infection", "Sinusitis", "Allergic Reaction"],
    "fatigue": ["Common Cold", "Influenza (Flu)", "Upper Respiratory Infection", "Sinusitis", "Bronchitis", "Anxiety", "Depression"],
    "nausea": ["Gastroenteritis", "Migraine"],
    "vomiting": ["Gastroenteritis"],
    "diarrhea": ["Gastroenteritis"],
    "abdominal pain": ["Gastroenteritis"],
    "body aches": ["Influenza (Flu)"],
    "chills": ["Influenza (Flu)"],
    "congestion": ["Upper Respiratory Infection", "Sinusitis"],
    "chest discomfort": ["Bronchitis"],
    "shortness of breath": ["Bronchitis", "Hypertension"],
    "frequent urination": ["Urinary Tract Infection"],
    "burning urination": ["Urinary Tract Infection"],
    "pelvic pain": ["Urinary Tract Infection"],
    "rash": ["Allergic Reaction"],
    "itching": ["Allergic Reaction"],
    "sneezing": ["Common Cold", "Allergic Reaction"],
    "watery eyes": ["Allergic Reaction"],
    "swelling": ["Allergic Reaction"],
    "anxiety": ["Anxiety"],
    "worry": ["Anxiety"],
    "restlessness": ["Anxiety"],
    "sadness": ["Depression"],
    "loss of interest": ["Depression"],
    "dizziness": ["Hypertension", "Migraine"],
    "chest pain": ["Hypertension"],
    "sensitivity to light": ["Migraine"],
    "sensitivity to sound": ["Migraine"],
    "aura": ["Migraine"],
    "facial pain": ["Sinusitis"],
}

# Safe treatment category mapping for mild symptoms only
# IMPORTANT: These are general categories, NOT specific medications or dosages
# Using user-friendly, simple names
MILD_TREATMENT_MAP: Dict[str, List[str]] = {
    "fever": ["General fever-relief medicine (non-prescription)", "Hydration and rest"],
    "mild fever": ["General fever-relief medicine (non-prescription)", "Hydration and rest"],
    "headache": ["General pain-relief medicine (non-prescription)", "Hydration and rest"],
    "cough": ["Cough or cold-relief product (non-prescription)", "Steam inhalation", "Warm liquids"],
    "sore throat": ["Warm saltwater gargles", "Warm liquids", "Hydration and rest"],
    "runny nose": ["Cough or cold-relief product (non-prescription)", "Hydration and rest"],
    "congestion": ["Cough or cold-relief product (non-prescription)", "Steam inhalation", "Warm liquids"],
    "sneezing": ["Basic allergy-relief product (non-prescription)", "Hydration and rest"],
    "cold": ["Cough or cold-relief product (non-prescription)", "Hydration and rest"],
    "fatigue": ["Hydration and rest"],
    "body aches": ["General pain-relief medicine (non-prescription)", "Hydration and rest", "Warm liquids"],
    "chills": ["Warm liquids", "Hydration and rest"],
    "nausea": ["Hydration and rest", "Warm liquids"],
    "mild abdominal pain": ["Hydration and rest", "Warm liquids"],
    "rash": ["Keep area clean and dry", "Avoid irritants"],
    "itching": ["Keep area clean and dry", "Avoid irritants"],
    "watery eyes": ["Basic allergy-relief product (non-prescription)", "Avoid irritants"],
    "swelling": ["Rest affected area", "Keep area clean and dry"],
}

# General safe treatment categories that apply to most mild cases
GENERAL_MILD_TREATMENTS: List[str] = [
    "Hydration and rest",
    "Warm liquids",
]

# Watch-for warnings mapping for mild symptoms
# IMPORTANT: These are general, non-medical warnings for monitoring
WATCH_FOR_MAP: Dict[str, List[str]] = {
    "fever": ["Fever lasting more than 3 days", "Very high fever developing"],
    "mild fever": ["Fever lasting more than 3 days", "Very high fever developing"],
    "cough": ["Cough becoming severe", "Chest discomfort", "New breathing issues"],
    "sore throat": ["Severe throat pain", "Difficulty swallowing"],
    "cold": ["Symptoms lasting more than a week"],
    "headache": ["Severe headache developing", "Visual changes"],
    "runny nose": ["Symptoms lasting more than a week", "Severe congestion"],
    "congestion": ["Symptoms lasting more than a week", "Breathing difficulty"],
    "nausea": ["Persistent vomiting", "Unable to keep fluids down"],
    "vomiting": ["Persistent vomiting", "Unable to keep fluids down"],
    "diarrhea": ["Severe or persistent diarrhea", "Signs of dehydration"],
    "abdominal pain": ["Severe abdominal pain", "Persistent pain"],
    "fatigue": ["Extreme fatigue", "Unable to perform daily activities"],
    "body aches": ["Severe body aches", "Unable to move normally"],
    "rash": ["Rash spreading", "Rash becoming severe"],
    "itching": ["Severe itching", "Skin breaking or bleeding"],
}

# Default warnings for moderate cases
MODERATE_WARNINGS: List[str] = [
    "Symptoms worsening within 24 hours",
    "High fever developing",
    "Breathing problems",
    "Severe or persistent vomiting",
    "Please consult a doctor promptly",
]


def get_conditions_for_symptoms(symptoms: List[str]) -> Dict[str, int]:
    """
    Map symptoms to conditions and count matches.
    
    Args:
        symptoms: List of symptom strings
        
    Returns:
        Dictionary mapping condition names to match counts
    """
    condition_counts: Dict[str, int] = {}
    
    for symptom in symptoms:
        symptom_lower = symptom.lower().strip()
        if symptom_lower in SYMPTOM_CONDITION_MAP:
            for condition in SYMPTOM_CONDITION_MAP[symptom_lower]:
                condition_counts[condition] = condition_counts.get(condition, 0) + 1
    
    return condition_counts


def has_red_flags(symptoms: List[str], severity: str) -> bool:
    """
    Check if symptoms contain red-flag indicators.
    
    Args:
        symptoms: List of symptom strings
        severity: Severity level (mild/moderate/severe)
        
    Returns:
        True if red flags detected, False otherwise
    """
    symptoms_lower = [s.lower().strip() for s in symptoms]
    
    # Check for red-flag symptoms
    for symptom in symptoms_lower:
        if symptom in RED_FLAG_SYMPTOMS:
            return True
    
    # Severe symptoms combined with certain keywords are red flags
    if severity == "severe":
        severe_keywords = ["pain", "breathing", "bleeding", "confusion", "weakness"]
        for symptom in symptoms_lower:
            for keyword in severe_keywords:
                if keyword in symptom:
                    return True
    
    return False


def get_red_flag_symptoms(symptoms: List[str]) -> List[str]:
    """
    Extract red-flag symptoms from the symptom list.
    
    Args:
        symptoms: List of symptom strings
        
    Returns:
        List of red-flag symptoms found
    """
    symptoms_lower = [s.lower().strip() for s in symptoms]
    found_red_flags = []
    
    for symptom in symptoms_lower:
        if symptom in RED_FLAG_SYMPTOMS:
            found_red_flags.append(symptom)
    
    return found_red_flags

