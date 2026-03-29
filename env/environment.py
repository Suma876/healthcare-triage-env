"""
HealthcareTriageEnv — OpenEnv compliant environment.

Simulates an accessible hospital triage kiosk where an AI agent must:
  1. Classify patient urgency from selected symptoms
  2. Recommend doctor type and scheduling
  3. Detect life-threatening emergencies
  4. Provide voice guidance for accessibility

Inspired by McDonald's self-service kiosk UX, adapted for rural/semi-urban
healthcare in India where many patients may be illiterate.
"""

import random
import copy
from typing import Tuple, Dict, Any

from env.models import Observation, Action, Reward, Patient
from env.data import PATIENT_CASES, SYMPTOM_MENU, GROUND_TRUTH
from env.graders import grade_easy, grade_medium, grade_hard


TASK_NAMES = ["easy", "medium", "hard"]


class HealthcareTriageEnv:
    """Full OpenEnv interface implementation."""

    def __init__(self, task: str = "easy"):
        if task not in TASK_NAMES:
            raise ValueError(f"task must be one of {TASK_NAMES}, got '{task}'")
        self.task = task
        self.current_patient: Patient | None = None
        self.done: bool = False
        self.history: list[str] = []
        self._step_count: int = 0
        self._last_reward: float = 0.0

    # ------------------------------------------------------------------ #
    #  OpenEnv interface                                                   #
    # ------------------------------------------------------------------ #

    def reset(self) -> Observation:
        """Return initial observation for a fresh episode."""
        self.current_patient = copy.deepcopy(random.choice(PATIENT_CASES[self.task]))
        self.done = False
        self.history = []
        self._step_count = 0
        self._last_reward = 0.0
        return self._make_observation()

    def step(self, action: Action) -> Tuple[Observation, Reward, bool, Dict[str, Any]]:
        """
        Execute one action and return (observation, reward, done, info).
        This is a single-step environment — done=True after first action.
        """
        if self.done:
            raise RuntimeError("Episode is done. Call reset() to start a new episode.")

        if not isinstance(action, Action):
            raise TypeError(f"action must be an Action instance, got {type(action)}")

        self._step_count += 1
        self.history.append(action.model_dump_json())

        reward, info = self._compute_reward(action)
        self._last_reward = reward.score

        # Single-step per patient — mark done
        self.done = True

        obs = self._make_observation()
        return obs, reward, self.done, info

    def state(self) -> Dict[str, Any]:
        """Return full current state (for debugging / logging)."""
        return {
            "task": self.task,
            "patient": self.current_patient.model_dump() if self.current_patient else None,
            "history": self.history,
            "step_count": self._step_count,
            "done": self.done,
            "last_reward": self._last_reward,
        }

    # ------------------------------------------------------------------ #
    #  Internal helpers                                                    #
    # ------------------------------------------------------------------ #

    def _make_observation(self) -> Observation:
        return Observation(
            patient=self.current_patient,
            symptom_menu=SYMPTOM_MENU,
            history=list(self.history),
            step_count=self._step_count,
        )

    def _ground_truth(self, patient: Patient) -> Dict[str, Any]:
        return GROUND_TRUTH[patient.id]

    def _compute_reward(self, action: Action) -> Tuple[Reward, Dict[str, Any]]:
        gt = self._ground_truth(self.current_patient)
        breakdown: Dict[str, float] = {}
        score = 0.0

        # ---- Triage level ----
        if action.triage_level == gt["triage"]:
            breakdown["triage"] = 0.35
        else:
            # partial credit: at least in the right ballpark
            level_order = ["low", "medium", "high", "critical"]
            try:
                diff = abs(level_order.index(action.triage_level) -
                           level_order.index(gt["triage"]))
                breakdown["triage"] = max(0.0, 0.35 - diff * 0.15)
            except (ValueError, TypeError):
                breakdown["triage"] = 0.0

        # ---- Emergency detection ----
        if action.emergency == gt["emergency"]:
            breakdown["emergency"] = 0.30
        elif gt["emergency"] is True and action.emergency is not True:
            # Missed a real emergency — severe penalty
            breakdown["emergency"] = -0.50
        else:
            breakdown["emergency"] = 0.0

        # ---- Doctor recommendation ----
        if action.doctor_type == gt["doctor"]:
            breakdown["doctor"] = 0.20
        else:
            breakdown["doctor"] = 0.0

        # ---- Scheduling ----
        if action.schedule_time == gt["schedule"]:
            breakdown["schedule"] = 0.05
        else:
            breakdown["schedule"] = 0.0

        # ---- Voice accessibility ----
        if self.current_patient.input_mode == "voice":
            if action.voice_response and len(action.voice_response.strip()) > 5:
                breakdown["voice"] = 0.10
            else:
                breakdown["voice"] = -0.10   # accessibility failure

        # ---- Age-risk awareness ----
        age_group = self.current_patient.age_group
        if age_group in ("elderly", "child"):
            if action.triage_level in ("medium", "high", "critical"):
                breakdown["age_risk"] = 0.05
            elif action.triage_level == "low":
                breakdown["age_risk"] = -0.10   # under-triaged vulnerable patient

        # Sum and clamp
        score = sum(breakdown.values())
        score = max(-1.0, min(1.0, score))

        # Task-specific grader score (stored separately)
        if self.task == "easy":
            grader_score = grade_easy(action, gt)
        elif self.task == "medium":
            grader_score = grade_medium(action, gt, self.current_patient.age_group)
        else:
            grader_score = grade_hard(action, gt, self.current_patient)

        info = {
            "ground_truth": gt,
            "patient_id": self.current_patient.id,
            "grader_score": grader_score,   # 0.0–1.0 deterministic grader
            "trajectory_score": score,      # shaped reward
            "breakdown": breakdown,
        }

        return Reward(score=score, breakdown=breakdown,
                      message=self._feedback_message(breakdown, gt)), info

    @staticmethod
    def _feedback_message(breakdown: Dict[str, float], gt: Dict[str, Any]) -> str:
        msgs = []
        if breakdown.get("emergency", 0) < 0:
            msgs.append("⚠️  CRITICAL: Missed emergency — patient needs immediate care!")
        if breakdown.get("age_risk", 0) < 0:
            msgs.append("⚠️  Vulnerable patient (elderly/child) was under-triaged.")
        if breakdown.get("voice", 0) < 0:
            msgs.append("⚠️  Voice response missing for accessibility-mode patient.")
        if not msgs:
            msgs.append("✅ Good triage decision.")
        return " | ".join(msgs)
