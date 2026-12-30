"""TriviaQA, exact match: the answer file is the answer as text."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from adapter import VENDOR, run, use

use(VENDOR / "triviaqa")
from evaluation.triviaqa_evaluation import evaluate_triviaqa
from utils.dataset_utils import get_key_to_ground_truth

DATASET = json.loads(Path(__file__).with_name("tasks.json").read_text())
TASKS = {question["QuestionId"]: question for question in DATASET["Data"]}


def grade(task, answer):
    truth = get_key_to_ground_truth(DATASET)
    result = evaluate_triviaqa({task: truth[task]}, {task: answer})
    return result["exact_match"] == 100.0


if __name__ == "__main__":
    run(TASKS, grade)
