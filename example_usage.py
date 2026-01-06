"""
Example usage of the Symptom Checker module.

This script demonstrates how to use the symptom checker programmatically
without the FastAPI server.

IMPORTANT MEDICAL SAFETY NOTES:
- This is not a medical diagnosis.
- Rules must be verified by a licensed doctor.
- Probabilities are placeholders.
"""

from symptom_checker.models import UserInput, Sex
from symptom_checker.processor import evaluate_symptoms


def example_1_common_cold():
    """Example 1: Common cold scenario."""
    print("\n" + "="*60)
    print("Example 1: Common Cold")
    print("="*60)
    
    user_input = UserInput(
        age=30,
        sex=Sex.MALE,
        symptoms=["cough", "runny nose", "sneezing", "mild fever"],
        duration="3 days",
        risk_factors=[],
        existing_conditions=None,
        medications=None
    )
    
    response = evaluate_symptoms(user_input)
    
    print(f"\nUrgency Level: {response.urgency_level.value}")
    print(f"Recommendation: {response.recommendation.value}")
    print(f"\nTop Conditions:")
    for i, condition in enumerate(response.conditions[:3], 1):
        print(f"  {i}. {condition.condition} (confidence: {condition.confidence:.2f})")
        print(f"     Matching symptoms: {', '.join(condition.matching_symptoms)}")
    print(f"\nSummary: {response.summary}")


def example_2_emergency():
    """Example 2: Emergency scenario with red flags."""
    print("\n" + "="*60)
    print("Example 2: Emergency Scenario (Red Flags)")
    print("="*60)
    
    user_input = UserInput(
        age=55,
        sex=Sex.FEMALE,
        symptoms=["chest pain", "difficulty breathing", "dizziness"],
        duration="15 minutes",
        risk_factors=["smoking", "family history"],
        existing_conditions=["hypertension", "diabetes"],
        medications=["metformin", "lisinopril"]
    )
    
    response = evaluate_symptoms(user_input)
    
    print(f"\nUrgency Level: {response.urgency_level.value}")
    print(f"Recommendation: {response.recommendation.value}")
    print(f"\n⚠️  RED FLAG DETECTED - EMERGENCY RECOMMENDATION")
    print(f"\nSummary: {response.summary}")


def example_3_ambiguous():
    """Example 3: Ambiguous symptoms."""
    print("\n" + "="*60)
    print("Example 3: Ambiguous Symptoms")
    print("="*60)
    
    user_input = UserInput(
        age=25,
        sex=Sex.FEMALE,
        symptoms=["fatigue", "restlessness", "difficulty concentrating"],
        duration="2 weeks",
        risk_factors=[],
        existing_conditions=None,
        medications=None
    )
    
    response = evaluate_symptoms(user_input)
    
    print(f"\nUrgency Level: {response.urgency_level.value}")
    print(f"Recommendation: {response.recommendation.value}")
    print(f"\nTop Conditions:")
    for i, condition in enumerate(response.conditions[:3], 1):
        print(f"  {i}. {condition.condition} (confidence: {condition.confidence:.2f})")
    print(f"\nSummary: {response.summary}")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("Symptom Checker - Example Usage")
    print("="*60)
    print("\n⚠️  REMINDER: This is not a medical diagnosis system.")
    print("   All assessments are placeholders and must be verified")
    print("   by licensed healthcare professionals.\n")
    
    try:
        example_1_common_cold()
        example_2_emergency()
        example_3_ambiguous()
        
        print("\n" + "="*60)
        print("Examples completed successfully!")
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

