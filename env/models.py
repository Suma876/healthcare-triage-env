from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class Patient(BaseModel):
    id: int
    symptoms: List[str]
    age: int
    input_mode: str = "touch"   # "touch" | "voice"
    language: str = "en"        # "en" | "hi" | "kn"
    age_group: str = "adult"    # "child" | "adult" | "elderly"


class Observation(BaseModel):
    patient: Patient
    symptom_menu: List[str]     # all available symptoms (kiosk options)
    history: List[str] = []
    step_count: int = 0


class Action(BaseModel):
    triage_level: Optional[str] = None        # "low" | "medium" | "high" | "critical"
    emergency: Optional[bool] = None
    doctor_type: Optional[str] = None         # "general", "cardiologist", "pediatrician", etc.
    schedule_time: Optional[str] = None       # "immediate" | "today" | "this_week"
    voice_response: Optional[str] = None      # spoken response for accessibility


class Reward(BaseModel):
    score: float = Field(..., ge=-1.0, le=1.0)
    breakdown: Dict[str, float] = {}
    message: str = ""
