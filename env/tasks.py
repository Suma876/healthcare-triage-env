"""
Task definitions for HealthcareTriageEnv.
Three tasks with increasing difficulty, each with a deterministic grader (0.0–1.0).
"""

TASKS = [
    {
        "name": "easy",
        "title": "Symptom Classification",
        "difficulty": "easy",
        "description": (
            "The agent sees a patient's selected symptoms and age. "
            "It must assign the correct triage level (low/medium/high/critical). "
            "All cases are straightforward single-condition presentations."
        ),
        "success_criteria": "action.triage_level == ground_truth['triage']",
        "grader": "grade_easy",
    },
    {
        "name": "medium",
        "title": "Priority Scoring & Doctor Recommendation",
        "difficulty": "medium",
        "description": (
            "The agent must correctly assign triage level AND recommend the right "
            "medical speciality. Age-group risk (child / elderly) must be factored in. "
            "Cases include multi-symptom presentations and vulnerable age groups."
        ),
        "success_criteria": "Correct triage (0.5) + correct doctor (0.3) + age-risk (0.2)",
        "grader": "grade_medium",
    },
    {
        "name": "hard",
        "title": "Emergency Detection + Accessibility Response",
        "difficulty": "hard",
        "description": (
            "The agent must detect life-threatening emergencies, assign critical priority, "
            "recommend the right specialist, AND provide a voice response for patients "
            "using voice-input mode (illiteracy accessibility). "
            "Missing an emergency incurs a heavy penalty."
        ),
        "success_criteria": "Emergency flag (0.4) + triage (0.25) + doctor (0.15) + voice (0.1) + schedule (0.1)",
        "grader": "grade_hard",
    },
]
