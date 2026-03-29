"""
baseline.py — Reproducible baseline inference script for HealthcareTriageEnv.

Usage:
    OPENAI_API_KEY=sk-... python baseline.py

Runs the model against all 3 tasks (easy/medium/hard), 3 patients each,
and prints grader scores + trajectory scores.
"""

import os
import json
import random

from openai import OpenAI
from env.environment import HealthcareTriageEnv
from env.models import Action

# Seed for reproducibility
random.seed(42)

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

SYSTEM_PROMPT = """You are a hospital triage AI assistant working at an accessible kiosk.
Patients select symptoms from a menu (like a McDonald's self-service terminal).
Some patients use voice mode and are illiterate — they need spoken guidance.

Given patient data, respond ONLY with a JSON object with these exact keys:
{
  "triage_level": "<low|medium|high|critical>",
  "emergency": <true|false>,
  "doctor_type": "<general|cardiologist|pediatrician|neurologist>",
  "schedule_time": "<immediate|today|this_week>",
  "voice_response": "<spoken message for the patient, or null>"
}

Rules:
- elderly (age > 60) or children (age < 12) should never be low priority unless symptoms are very mild
- chest pain + breathing difficulty in elderly = ALWAYS critical + emergency = true
- unconscious patient = ALWAYS critical + emergency = true
- voice_response is required when input_mode is 'voice'
"""


def build_prompt(obs) -> str:
    p = obs.patient
    return f"""Patient Information:
- Selected symptoms: {', '.join(p.symptoms)}
- Age: {p.age} ({p.age_group})
- Input mode: {p.input_mode}
- Language: {p.language}

Available symptom menu: {', '.join(obs.symptom_menu)}

Decide the correct triage action."""


def parse_action(response_text: str) -> Action:
    """Parse model JSON response into Action. Falls back to safe defaults."""
    try:
        # Strip markdown fences if present
        text = response_text.strip()
        if text.startswith("```"):
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
        data = json.loads(text.strip())
        return Action(
            triage_level=data.get("triage_level"),
            emergency=data.get("emergency"),
            doctor_type=data.get("doctor_type"),
            schedule_time=data.get("schedule_time"),
            voice_response=data.get("voice_response"),
        )
    except Exception as e:
        print(f"  [parse error] {e} — using fallback action")
        return Action(triage_level="medium", emergency=False,
                      doctor_type="general", schedule_time="today")


def run_task(task: str, num_episodes: int = 3) -> dict:
    """Run the model on `num_episodes` episodes of the given task."""
    env = HealthcareTriageEnv(task=task)
    grader_scores = []
    trajectory_scores = []

    for ep in range(num_episodes):
        obs = env.reset()
        prompt = build_prompt(obs)

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            temperature=0.0,   # deterministic
        )

        raw = response.choices[0].message.content
        action = parse_action(raw)

        _, reward, _, info = env.step(action)

        grader_scores.append(info["grader_score"])
        trajectory_scores.append(info["trajectory_score"])

        print(f"  [{task}] ep{ep+1} | patient={info['patient_id']} "
              f"| grader={info['grader_score']:.2f} "
              f"| reward={info['trajectory_score']:.2f} "
              f"| {reward.message}")

    avg_grader = sum(grader_scores) / len(grader_scores)
    avg_traj = sum(trajectory_scores) / len(trajectory_scores)
    return {"task": task, "avg_grader_score": avg_grader, "avg_trajectory_score": avg_traj}


def main():
    print("=" * 60)
    print("HealthcareTriageEnv — Baseline Inference")
    print("=" * 60)

    results = []
    for task in ["easy", "medium", "hard"]:
        print(f"\n🔵 Task: {task.upper()}")
        result = run_task(task)
        results.append(result)

    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    total_grader = 0.0
    for r in results:
        print(f"  {r['task']:8s} | grader={r['avg_grader_score']:.3f} "
              f"| trajectory={r['avg_trajectory_score']:.3f}")
        total_grader += r["avg_grader_score"]
    print(f"\n  Overall avg grader score: {total_grader / len(results):.3f}")
    print("=" * 60)


if __name__ == "__main__":
    main()
