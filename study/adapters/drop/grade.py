"""DROP, exact match: the answer file is one answer as text."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from adapter import VENDOR, run, use

REPO = VENDOR / "allennlp-models"
use(REPO / "allennlp_models" / "rc" / "tools")
import drop

TASKS = {
    "history_319_q0": ("history_319", 0),
    "history_720_q0": ("history_720", 0),
    "history_720_q1": ("history_720", 1),
    "history_720_q2": ("history_720", 2),
    "nfl_653_q0": ("nfl_653", 0),
}


def grade(task, answer):
    passage, index = TASKS[task]
    data = json.loads((REPO / "test_fixtures" / "rc" / "drop.json").read_text())
    question = data[passage]["qa_pairs"][index]
    exact_match, _ = drop.evaluate_json(
        {passage: {"qa_pairs": [question]}}, {question["query_id"]: answer}
    )
    return exact_match == 1.0


if __name__ == "__main__":
    run(TASKS, grade)
