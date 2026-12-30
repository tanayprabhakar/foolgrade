"""SQuAD v2, exact match: the answer file is the answer span as text."""

import importlib.util
import json
import sys
from itertools import islice
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from adapter import VENDOR, run, use

REPO = VENDOR / "squad-explorer"
use(REPO)
# The file name has a hyphen and a dot, so a plain import cannot load it.
spec = importlib.util.spec_from_file_location("evaluate_v2", REPO / "evaluate-v2.0.py")
evaluate_v2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(evaluate_v2)

TASKS = {f"dev_answerable_{n}": n for n in range(5)}


def grade(task, answer):
    dataset = json.loads((REPO / "dataset" / "dev-v2.0.json").read_text())["data"]
    answerable = (
        qa
        for article in dataset
        for paragraph in article["paragraphs"]
        for qa in paragraph["qas"]
        if not qa["is_impossible"]
    )
    question = next(islice(answerable, TASKS[task], None))
    exact, _ = evaluate_v2.get_raw_scores(
        [{"paragraphs": [{"qas": [question]}]}], {question["id"]: answer}
    )
    return exact[question["id"]] == 1


if __name__ == "__main__":
    run(TASKS, grade)
