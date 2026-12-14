"""Corrida aislada del Explorer sobre flask-class: útil para tener una traza de Langfuse
propia de este rol (solo lectura), sin repetir el resto del pipeline.

Uso: desde agent/, con el venv activado:
    python ../scripts/run_explorer_test.py
"""
import os
import sys

AGENT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "agent")
sys.path.insert(0, AGENT_DIR)

from dotenv import load_dotenv
load_dotenv(dotenv_path=os.path.join(AGENT_DIR, "..", ".env"))

from state import TaskState
from orchestrator import call_subagent

TASK = (
    "Explore this Flask + Flask-SQLAlchemy repo and summarize: the folder structure, "
    "the Todo model's current fields, which routes exist, and whether there's a tests/ "
    "folder or a migrations tool installed."
)


def main():
    task_state = TaskState(original_request="Test — Explorer trace demo")
    modes = {"plan_mode": False, "supervision_on": False}

    result = call_subagent("Explorer", TASK, task_state, modes)

    print("\n================= EXPLORER RESULT =================\n")
    print(result)


if __name__ == "__main__":
    main()
