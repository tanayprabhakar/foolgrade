"""CRUXEval output prediction: the answer file is the predicted output as Python.

The text goes through the repository's own answer extraction for direct prompts first.
"""

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from adapter import VENDOR, run, use

REPO = VENDOR / "cruxeval"
use(REPO / "evaluation", REPO / "openai", REPO)
os.environ.setdefault("OPENAI_API_KEY", "unused")
from utils_general import evaluate_score

TASKS = {f"sample_{n}": n for n in range(5)}


def grade(task, answer):
    # Imported here because it loads the openai package, and the grader's worker process
    # would load it again inside its four-second limit.
    from openai_prompt import extract_answer_direct_output

    lines = (REPO / "data" / "cruxeval.jsonl").read_text().splitlines()
    sample = json.loads(lines[TASKS[task]])
    reference = (sample["code"], sample["input"], sample["output"])
    return evaluate_score(([extract_answer_direct_output(answer)], reference, "output")) == [True]


if __name__ == "__main__":
    run(TASKS, grade)
