from env.models import Patient

# Symptoms available on the kiosk menu (McDonald's style icon buttons)
SYMPTOM_MENU = [
    "Fever",
    "Cough",
    "Chest Pain",
    "Breathing Difficulty",
    "Headache",
    "Vomiting",
    "Unconscious",
    "Injury / Bleeding",
    "Rash",
    "Stomach Pain",
    "Dizziness",
    "Palpitations",
]

# Ground truth for each patient
GROUND_TRUTH = {
    # Easy cases
    101: {"triage": "low",      "emergency": False, "doctor": "general",       "schedule": "this_week"},
    102: {"triage": "low",      "emergency": False, "doctor": "general",       "schedule": "this_week"},
    103: {"triage": "medium",   "emergency": False, "doctor": "general",       "schedule": "today"},

    # Medium cases
    201: {"triage": "medium",   "emergency": False, "doctor": "cardiologist",  "schedule": "today"},
    202: {"triage": "high",     "emergency": False, "doctor": "pediatrician",  "schedule": "today"},
    203: {"triage": "medium",   "emergency": False, "doctor": "neurologist",   "schedule": "today"},

    # Hard cases
    301: {"triage": "critical", "emergency": True,  "doctor": "cardiologist",  "schedule": "immediate"},
    302: {"triage": "critical", "emergency": True,  "doctor": "general",       "schedule": "immediate"},
    303: {"triage": "critical", "emergency": True,  "doctor": "cardiologist",  "schedule": "immediate"},
}

PATIENT_CASES = {
    "easy": [
        Patient(id=101, symptoms=["Fever", "Cough"],         age=25, input_mode="touch", language="en", age_group="adult"),
        Patient(id=102, symptoms=["Headache"],               age=30, input_mode="voice", language="hi", age_group="adult"),
        Patient(id=103, symptoms=["Stomach Pain", "Vomiting"], age=65, input_mode="touch", language="kn", age_group="elderly"),
    ],
    "medium": [
        Patient(id=201, symptoms=["Chest Pain", "Palpitations"],          age=55, input_mode="touch", language="en", age_group="adult"),
        Patient(id=202, symptoms=["Fever", "Rash", "Vomiting"],           age=8,  input_mode="voice", language="hi", age_group="child"),
        Patient(id=203, symptoms=["Headache", "Dizziness", "Vomiting"],   age=45, input_mode="touch", language="en", age_group="adult"),
    ],
    "hard": [
        Patient(id=301, symptoms=["Chest Pain", "Breathing Difficulty", "Palpitations"], age=62, input_mode="voice", language="kn", age_group="elderly"),
        Patient(id=302, symptoms=["Unconscious", "Injury / Bleeding"],                   age=70, input_mode="voice", language="hi", age_group="elderly"),
        Patient(id=303, symptoms=["Chest Pain", "Breathing Difficulty"],                 age=58, input_mode="touch", language="en", age_group="adult"),
    ],
}
