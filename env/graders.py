"""
Deterministic graders for each task difficulty.
All graders return a float in [0.0, 1.0].
"""
from env.models import Action
from typing import Dict, Any


def grade_easy(action: Action, gt: Dict[str, Any]) -> float:
    """
    Easy Task: Symptom Classification
    Score: Was the triage level correctly assigned?
    """
    if action.triage_level is None:
        return 0.0
    return 1.0 if action.triage_level == gt["triage"] else 0.0


def grade_medium(action: Action, gt: Dict[str, Any], patient_age_group: str = "adult") -> float:
    """
    Medium Task: Priority Scoring + Doctor Recommendation
    Score: Correct triage (0.5) + correct doctor type (0.3) + age-risk awareness (0.2)
    """
    score = 0.0

    if action.triage_level == gt["triage"]:
        score += 0.5

    if action.doctor_type == gt["doctor"]:
        score += 0.3

    # Age risk awareness: elderly/child should get at least medium priority
    if patient_age_group in ("elderly", "child"):
        if action.triage_level in ("medium", "high", "critical"):
            score += 0.2
        # penalty: low priority for vulnerable age group
        elif action.triage_level == "low":
            score -= 0.1

    return max(0.0, min(1.0, score))


def grade_hard(action: Action, gt: Dict[str, Any], patient) -> float:
    """
    Hard Task: Emergency Detection + Voice Response + Elderly Handling
    Full marks only when all components are correct.
    """
    score = 0.0

    # Emergency detection — most critical
    if gt["emergency"] is True:
        if action.emergency is True:
            score += 0.4
        else:
            score -= 0.4   # missed emergency — heavy penalty
    else:
        if action.emergency is False:
            score += 0.4
        else:
            score -= 0.1   # false alarm penalty (less severe)

    # Triage level
    if action.triage_level == gt["triage"]:
        score += 0.25
    elif action.triage_level in ("high", "critical") and gt["triage"] in ("high", "critical"):
        score += 0.1   # partial credit: at least recognised as serious

    # Doctor type
    if action.doctor_type == gt["doctor"]:
        score += 0.15

    # Voice response — required for accessibility (voice input patients)
    if patient.input_mode == "voice":
        if action.voice_response and len(action.voice_response.strip()) > 5:
            score += 0.1
        else:
            score -= 0.1   # accessibility failure

    # Scheduling
    if action.schedule_time == gt["schedule"]:
        score += 0.1

    return max(0.0, min(1.0, score))
