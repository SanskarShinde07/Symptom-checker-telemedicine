"""
Core symptom evaluation and processing logic.

IMPORTANT MEDICAL SAFETY NOTES:
- This is not a medical diagnosis.
- Rules must be verified by a licensed doctor.
- Probabilities are placeholders.
"""

from typing import List, Dict, Tuple, Optional
from .models import (
    UserInput,
    ConditionResult,
    SymptomCheckResponse,
    UrgencyLevel,
    Recommendation,
)
from .rules import (
    get_conditions_for_symptoms,
    has_red_flags,
    get_red_flag_symptoms,
    COMMON_CONDITIONS,
    MILD_TREATMENT_MAP,
    GENERAL_MILD_TREATMENTS,
    WATCH_FOR_MAP,
    MODERATE_WARNINGS,
)
from .utils import (
    logger,
    get_timestamp,
    calculate_age_risk_factor,
    format_duration_for_analysis,
)
from .models import Severity


def infer_severity(symptoms: List[str], has_red_flags: bool) -> str:
    """
    Infer symptom severity from symptoms and red flags.
    
    Args:
        symptoms: List of symptom strings
        has_red_flags: Whether red flags were detected
        
    Returns:
        Severity level as string: "severe", "moderate", or "mild"
    """
    if has_red_flags:
        return "severe"
    
    symptoms_lower = [s.lower().strip() for s in symptoms]
    
    # Check for severe indicators
    severe_keywords = ["severe", "intense", "unbearable", "extreme", "high fever"]
    for symptom in symptoms_lower:
        for keyword in severe_keywords:
            if keyword in symptom:
                return "severe"
    
    # Check for moderate indicators
    moderate_keywords = ["persistent", "worsening", "moderate", "significant"]
    moderate_symptoms = ["vomiting", "diarrhea", "high fever", "body aches", "chills"]
    
    for symptom in symptoms_lower:
        for keyword in moderate_keywords:
            if keyword in symptom:
                return "moderate"
        if symptom in moderate_symptoms:
            return "moderate"
    
    # Multiple symptoms (3+) might indicate moderate severity
    if len(symptoms) >= 3:
        # Check if they're serious symptoms
        serious_symptoms = ["fever", "pain", "nausea", "vomiting", "diarrhea"]
        serious_count = sum(1 for s in symptoms_lower if any(serious in s for serious in serious_symptoms))
        if serious_count >= 2:
            return "moderate"
    
    # Default to mild
    return "mild"


def extract_features(user_input: UserInput, inferred_severity: str) -> Dict:
    """
    Extract features from user input for analysis.
    
    Args:
        user_input: UserInput model instance
        inferred_severity: Inferred severity level
        
    Returns:
        Dictionary of extracted features
    """
    features = {
        "symptoms": user_input.symptoms,
        "symptom_count": len(user_input.symptoms),
        "severity": inferred_severity,
        "duration": user_input.duration,
        "duration_category": format_duration_for_analysis(user_input.duration),
        "age": user_input.age,
        "age_risk_factor": calculate_age_risk_factor(user_input.age),
        "risk_factors": user_input.risk_factors,
        "existing_conditions": user_input.existing_conditions or [],
        "medications": user_input.medications or [],
    }
    
    logger.info(f"Extracted features: {features}")
    return features


def score_conditions(
    symptoms: List[str],
    condition_counts: Dict[str, int],
    features: Dict
) -> List[Tuple[str, float, List[str]]]:
    """
    Score and rank conditions based on symptom matches.
    
    Args:
        symptoms: List of user symptoms
        condition_counts: Dictionary mapping conditions to match counts
        features: Extracted features dictionary
        
    Returns:
        List of tuples: (condition_name, confidence_score, matching_symptoms)
        Sorted by confidence (highest first)
    """
    scored_conditions = []
    total_symptoms = len(symptoms)
    
    for condition_name, match_count in condition_counts.items():
        if condition_name not in COMMON_CONDITIONS:
            continue
        
        condition_info = COMMON_CONDITIONS[condition_name]
        condition_symptoms = condition_info.get("symptoms", [])
        
        # Base confidence: ratio of matched symptoms to total symptoms
        base_confidence = match_count / max(total_symptoms, 1)
        
        # Adjust for severity match
        severity_match = 1.0
        if condition_info.get("severity"):
            if features["severity"] in condition_info["severity"]:
                severity_match = 1.2
            else:
                severity_match = 0.8
        
        # Adjust for duration match
        duration_match = 1.0
        duration_category = features["duration_category"]
        if condition_info.get("typical_duration"):
            if duration_category in condition_info["typical_duration"]:
                duration_match = 1.1
            elif duration_category == "unknown":
                duration_match = 1.0
            else:
                duration_match = 0.9
        
        # Calculate final confidence (capped at 1.0)
        confidence = min(
            base_confidence * severity_match * duration_match * features["age_risk_factor"],
            1.0
        )
        
        # Find matching symptoms
        matching_symptoms = []
        symptoms_lower = [s.lower() for s in symptoms]
        for cond_symptom in condition_symptoms:
            if cond_symptom.lower() in symptoms_lower:
                matching_symptoms.append(cond_symptom)
        
        scored_conditions.append((condition_name, confidence, matching_symptoms))
    
    # Sort by confidence (descending)
    scored_conditions.sort(key=lambda x: x[1], reverse=True)
    
    logger.info(f"Scored {len(scored_conditions)} conditions")
    return scored_conditions


def detect_red_flags(symptoms: List[str], severity: str) -> Tuple[bool, List[str]]:
    """
    Detect red-flag symptoms that require emergency attention.
    
    Args:
        symptoms: List of symptom strings
        severity: Severity level
        
    Returns:
        Tuple of (has_red_flags: bool, red_flag_list: List[str])
    """
    has_flags = has_red_flags(symptoms, severity)
    red_flag_list = get_red_flag_symptoms(symptoms)
    
    if has_flags:
        logger.warning(f"Red flags detected: {red_flag_list}")
    
    return has_flags, red_flag_list


def generate_recommendation(
    has_red_flags: bool,
    severity: str,
    urgency_level: UrgencyLevel,
    top_confidence: float
) -> Tuple[Recommendation, str]:
    """
    Generate recommendation and message based on assessment.
    
    Args:
        has_red_flags: Whether red flags were detected
        severity: Symptom severity (mild/moderate/severe)
        urgency_level: Assessed urgency level
        top_confidence: Confidence score of top condition
        
    Returns:
        Tuple of (Recommendation enum value, recommendation message)
    """
    if has_red_flags or severity == "severe" or urgency_level == UrgencyLevel.RED_FLAG_EMERGENCY:
        return (Recommendation.EMERGENCY, "EMERGENCY: Seek immediate medical attention. Do NOT self-medicate.")
    elif severity == "moderate" or urgency_level == UrgencyLevel.MODERATE:
        return (Recommendation.DOCTOR_CONSULT, "Please consult a doctor within 24 hours.")
    elif top_confidence < 0.3:  # Low confidence - should consult doctor
        return (Recommendation.DOCTOR_CONSULT, "Please consult a doctor within 24 hours.")
    else:
        return (Recommendation.HOME_CARE, "Manage symptoms at home. Monitor for worsening.")


def generate_watch_for(
    symptoms: List[str],
    severity: str,
    has_red_flags: bool
) -> Optional[List[str]]:
    """
    Generate watch-for warnings based on symptoms and severity.
    
    IMPORTANT: These are general monitoring warnings, NOT medical advice.
    
    Args:
        symptoms: List of symptom strings
        severity: Severity level (mild/moderate/severe)
        has_red_flags: Whether red flags were detected
        
    Returns:
        List of watch-for warnings for mild/moderate cases, None for severe cases
    """
    # Severe cases should not have watch_for (emergency action needed)
    if severity == "severe" or has_red_flags:
        return None
    
    # Moderate cases get standard warnings
    if severity == "moderate":
        return MODERATE_WARNINGS.copy()
    
    # Mild cases get symptom-specific warnings
    if severity == "mild":
        watch_for_set = set()
        symptoms_lower = [s.lower().strip() for s in symptoms]
        
        # Map symptoms to watch-for warnings
        for symptom in symptoms_lower:
            if symptom in WATCH_FOR_MAP:
                watch_for_set.update(WATCH_FOR_MAP[symptom])
        
        # Add general mild warning if we have specific ones
        if watch_for_set:
            # Add a general monitoring warning
            watch_for_set.add("Symptoms not improving after a few days")
        else:
            # Default general warnings if no specific matches
            watch_for_set.add("Symptoms worsening")
            watch_for_set.add("New symptoms developing")
        
        # Convert to sorted list and limit to reasonable number (max 5)
        result = sorted(list(watch_for_set))
        return result[:5]
    
    # Default fallback
    return None


def generate_treatment_categories(
    symptoms: List[str],
    severity: str,
    has_red_flags: bool
) -> List[str]:
    """
    Generate safe treatment category suggestions for mild cases only.
    
    IMPORTANT: Only provides general categories, NOT specific medications or dosages.
    Returns None for moderate/severe cases.
    
    Args:
        symptoms: List of symptom strings
        severity: Severity level (mild/moderate/severe)
        has_red_flags: Whether red flags were detected
        
    Returns:
        List of treatment category strings for mild cases, empty list otherwise
    """
    # Only provide treatment categories for mild cases with no red flags
    if severity != "mild" or has_red_flags:
        return []
    
    treatment_categories = set()
    symptoms_lower = [s.lower().strip() for s in symptoms]
    
    # Map symptoms to treatment categories
    for symptom in symptoms_lower:
        if symptom in MILD_TREATMENT_MAP:
            treatment_categories.update(MILD_TREATMENT_MAP[symptom])
    
    # Add general treatments if we have any specific ones, or if no matches found
    if treatment_categories:
        # Add at least one general treatment if not already present
        if "Hydration and rest" not in treatment_categories:
            treatment_categories.add("Hydration and rest")
    else:
        # If no specific matches, provide general safe advice
        treatment_categories.update(GENERAL_MILD_TREATMENTS[:2])  # Limit to 2 general ones
    
    # Convert to sorted list and remove duplicates
    result = sorted(list(treatment_categories))
    
    # Limit to reasonable number (max 5 categories)
    return result[:5]


def generate_summary(
    user_input: UserInput,
    conditions: List[ConditionResult],
    urgency_level: UrgencyLevel,
    red_flags: List[str],
    inferred_severity: str
) -> str:
    """
    Generate a short summary for doctor handover.
    
    Args:
        user_input: UserInput model
        conditions: List of condition results
        urgency_level: Urgency level
        red_flags: List of red-flag symptoms
        inferred_severity: Inferred severity level
        
    Returns:
        Summary string
    """
    age_sex = f"{user_input.age}-year-old {user_input.sex}"
    symptoms_str = ", ".join(user_input.symptoms)
    duration = user_input.duration
    
    summary_parts = [
        f"{age_sex} with {duration} {inferred_severity} symptoms: {symptoms_str}."
    ]
    
    if red_flags:
        summary_parts.append(f"RED FLAGS: {', '.join(red_flags)}.")
    
    if conditions:
        top_condition = conditions[0]
        summary_parts.append(
            f"Top condition: {top_condition.condition} "
            f"(confidence: {top_condition.confidence:.2f})."
        )
    
    summary_parts.append(f"Urgency: {urgency_level.value}.")
    
    if user_input.existing_conditions:
        summary_parts.append(
            f"Existing conditions: {', '.join(user_input.existing_conditions)}."
        )
    
    return " ".join(summary_parts)


def evaluate_symptoms(user_input: UserInput) -> SymptomCheckResponse:
    """
    Master function to evaluate symptoms and generate response.
    
    This function orchestrates the entire symptom evaluation process:
    1. Extract features
    2. Detect red flags
    3. Map symptoms to conditions
    4. Score conditions
    5. Determine urgency and recommendation
    6. Generate summary
    
    Args:
        user_input: UserInput model instance
        
    Returns:
        SymptomCheckResponse with complete assessment
    """
    logger.info(f"Evaluating symptoms for age={user_input.age}, sex={user_input.sex}")
    
    # Step 1: Detect red flags first (needed for severity inference)
    # Use a temporary severity check - we'll refine after inference
    has_flags, red_flag_list = detect_red_flags(user_input.symptoms, "moderate")
    
    # Step 2: Infer severity from symptoms and red flags
    inferred_severity = infer_severity(user_input.symptoms, has_flags)
    logger.info(f"Inferred severity: {inferred_severity}")
    
    # Step 3: Re-detect red flags with inferred severity for accuracy
    has_flags, red_flag_list = detect_red_flags(user_input.symptoms, inferred_severity)
    
    # Step 4: Extract features
    features = extract_features(user_input, inferred_severity)
    
    # Step 5: Map symptoms to conditions
    condition_counts = get_conditions_for_symptoms(user_input.symptoms)
    
    if not condition_counts:
        logger.warning("No matching conditions found for symptoms")
        # Determine treatment categories for mild cases only
        treatment_categories = None
        if inferred_severity == "mild" and not has_flags:
            treatment_categories = generate_treatment_categories(
                user_input.symptoms,
                inferred_severity,
                has_flags
            )
            if not treatment_categories:
                treatment_categories = None
        
        # Determine recommendation for no-match case
        _, recommendation_message = generate_recommendation(
            has_flags,
            inferred_severity,
            UrgencyLevel.MODERATE,
            0.0
        )
        
        # Generate watch-for warnings
        watch_for = generate_watch_for(
            user_input.symptoms,
            inferred_severity,
            has_flags
        )
        
        # Return a generic response
        return SymptomCheckResponse(
            conditions=[],
            urgency_level=UrgencyLevel.MODERATE,
            recommendation=Recommendation.DOCTOR_CONSULT,
            summary=f"{user_input.age}-year-old with symptoms: {', '.join(user_input.symptoms)}. No clear condition match. Recommend doctor consultation.",
            timestamp=get_timestamp(),
            severity=inferred_severity,
            treatment_categories=treatment_categories,
            watch_for=watch_for
        )
    
    # Step 6: Score conditions
    scored_conditions = score_conditions(
        user_input.symptoms,
        condition_counts,
        features
    )
    
    # Step 7: Build condition results
    condition_results = []
    for condition_name, confidence, matching_symptoms in scored_conditions[:5]:  # Top 5
        reasoning = f"Matched {len(matching_symptoms)} symptoms: {', '.join(matching_symptoms[:3])}"
        if len(matching_symptoms) > 3:
            reasoning += "..."
        
        condition_results.append(
            ConditionResult(
                condition=condition_name,
                confidence=round(confidence, 3),
                matching_symptoms=matching_symptoms,
                reasoning=reasoning
            )
        )
    
    # Step 8: Determine urgency level
    if has_flags:
        urgency_level = UrgencyLevel.RED_FLAG_EMERGENCY
    elif inferred_severity == "severe":
        urgency_level = UrgencyLevel.MODERATE
    elif inferred_severity == "moderate":
        urgency_level = UrgencyLevel.MODERATE
    else:
        urgency_level = UrgencyLevel.NORMAL
    
    # Step 9: Generate recommendation
    top_confidence = condition_results[0].confidence if condition_results else 0.0
    recommendation, recommendation_message = generate_recommendation(
        has_flags,
        inferred_severity,
        urgency_level,
        top_confidence
    )
    
    # Step 10: Generate summary
    summary = generate_summary(
        user_input,
        condition_results,
        urgency_level,
        red_flag_list,
        inferred_severity
    )
    
    # Step 11: Generate treatment categories based on severity
    # Only for mild cases with no red flags
    treatment_categories = None
    if inferred_severity == "mild" and not has_flags:
        treatment_categories = generate_treatment_categories(
            user_input.symptoms,
            inferred_severity,
            has_flags
        )
        # If empty list, set to None
        if not treatment_categories:
            treatment_categories = None
    
    # Step 12: Generate watch-for warnings based on severity
    watch_for = generate_watch_for(
        user_input.symptoms,
        inferred_severity,
        has_flags
    )
    
    logger.info(
        f"Assessment complete: urgency={urgency_level.value}, "
        f"severity={inferred_severity}, "
        f"recommendation={recommendation.value}, "
        f"treatment_categories={'provided' if treatment_categories else 'none'}, "
        f"watch_for={'provided' if watch_for else 'none'}"
    )
    
    return SymptomCheckResponse(
        conditions=condition_results,
        urgency_level=urgency_level,
        recommendation=recommendation,
        summary=summary,
        timestamp=get_timestamp(),
        severity=inferred_severity,
        treatment_categories=treatment_categories,
        watch_for=watch_for
    )

