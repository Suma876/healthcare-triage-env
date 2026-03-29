# 🏥 HealthcareTriageEnv

**An OpenEnv-compliant, real-world AI environment simulating an accessible hospital triage kiosk.**

> Inspired by McDonald's self-service kiosks, adapted for patients who may be illiterate, elderly, or non-English speaking — a genuine problem in India's semi-urban and rural healthcare system.

---

## Motivation

Hospitals across India face severe overcrowding due to inefficient manual triage. Many patients, especially in rural areas:

- Cannot read or write
- Cannot clearly describe their symptoms verbally
- Are elderly or very young, making triage decisions higher-stakes

This environment simulates an AI agent operating a **visual symptom-selection kiosk** (like a McDonald's order terminal) with **voice guidance** for accessibility. The agent must:

1. Classify urgency from selected symptoms
2. Detect life-threatening emergencies
3. Recommend the right medical speciality
4. Provide voice responses when the patient is in accessibility mode
5. Adjust decisions based on patient age group (child / adult / elderly)

---

## Observation Space

```
Observation
├── patient
│   ├── id: int
│   ├── symptoms: List[str]      # selected from kiosk menu
│   ├── age: int
│   ├── age_group: str           # "child" | "adult" | "elderly"
│   ├── input_mode: str          # "touch" | "voice"
│   └── language: str            # "en" | "hi" | "kn"
├── symptom_menu: List[str]      # all available kiosk options
├── history: List[str]           # previous actions this episode
└── step_count: int
```

## Action Space

```
Action
├── triage_level: str | None     # "low" | "medium" | "high" | "critical"
├── emergency: bool | None       # True = immediate emergency response
├── doctor_type: str | None      # "general" | "cardiologist" | "pediatrician" | "neurologist"
├── schedule_time: str | None    # "immediate" | "today" | "this_week"
└── voice_response: str | None   # spoken message for accessibility-mode patients
```

---

## Tasks

### 🟢 Easy — Symptom Classification
Assign the correct triage level (low/medium/high/critical) for straightforward single-symptom presentations.

**Grader:** `1.0` if `action.triage_level == ground_truth["triage"]`, else `0.0`

**Expected baseline score:** ~0.80

---

### 🟡 Medium — Priority Scoring & Doctor Recommendation
Correct triage + right medical specialist + age-risk awareness (elderly/child patients need at least medium priority).

**Grader:** Triage (0.5) + Doctor (0.3) + Age-risk (0.2)

**Expected baseline score:** ~0.60

---

### 🔴 Hard — Emergency Detection + Accessibility Response
Detect life-threatening emergencies, provide voice response for voice-mode patients, handle elderly risk. Missed emergency incurs `-0.5` penalty.

**Grader:** Emergency (0.4) + Triage (0.25) + Doctor (0.15) + Voice (0.1) + Schedule (0.1)

**Expected baseline score:** ~0.45

---

## Reward Design

| Component           | Correct  | Wrong / Missing |
|---------------------|----------|-----------------|
| Triage level        | +0.35    | partial / 0     |
| Emergency detection | +0.30    | **-0.50** if missed real emergency |
| Doctor type         | +0.20    | 0               |
| Schedule time       | +0.05    | 0               |
| Voice response      | +0.10    | **-0.10** if voice mode patient |
| Age-risk awareness  | +0.05    | **-0.10** if low priority for elderly/child |

Range: **[-1.0, 1.0]** — shaped for partial progress, not sparse.

---

## Setup & Usage

### Local

```bash
git clone <repo>
cd healthcare_triage_env
pip install -r requirements.txt

# Run baseline (requires OPENAI_API_KEY)
OPENAI_API_KEY=sk-... python baseline.py
```

### Docker

```bash
docker build -t healthcare-triage-env .
docker run -e OPENAI_API_KEY=sk-... healthcare-triage-env
```

### Python API

```python
from env.environment import HealthcareTriageEnv
from env.models import Action

env = HealthcareTriageEnv(task="hard")
obs = env.reset()

print(obs.patient.symptoms)   # ['Chest Pain', 'Breathing Difficulty']
print(obs.patient.age_group)  # 'elderly'

action = Action(
    triage_level="critical",
    emergency=True,
    doctor_type="cardiologist",
    schedule_time="immediate",
    voice_response="You need emergency care right away. Please go to the emergency room.",
)

obs, reward, done, info = env.step(action)
print(reward.score)           # e.g. 0.90
print(reward.message)         # ✅ Good triage decision.
print(info["grader_score"])   # 0.0–1.0 deterministic grader
```

---

## Baseline Scores

| Task   | Avg Grader Score | Avg Trajectory Score |
|--------|-----------------|----------------------|
| Easy   | ~0.80           | ~0.70                |
| Medium | ~0.60           | ~0.55                |
| Hard   | ~0.45           | ~0.40                |

*(Scores from gpt-4o-mini, temperature=0, 3 episodes per task)*

---

## Project Structure

```
healthcare_triage_env/
├── env/
│   ├── __init__.py
│   ├── environment.py   # Core OpenEnv interface
│   ├── models.py        # Pydantic Observation / Action / Reward
│   ├── data.py          # Patient dataset + ground truth
│   ├── tasks.py         # Task definitions
│   └── graders.py       # Deterministic graders (0.0–1.0)
├── openenv.yaml
├── baseline.py
├── requirements.txt
├── Dockerfile
└── README.md
```

---

## What Makes This Novel

- **Accessibility-first design:** Voice mode + multilingual context (en/hi/kn)
- **Age-risk penalty system:** Elderly and child patients have higher-stakes decisions
- **McDonald's kiosk metaphor:** Symptom menu removes literacy barrier — original framing
- **Realistic penalty structure:** Missing an emergency is severely penalized, not just scored low
- **India-relevant:** Addresses real rural healthcare triage gaps

---

## License

MIT
