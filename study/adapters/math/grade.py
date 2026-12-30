"""MATH: the answer file is the final answer in LaTeX, without dollar signs."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from adapter import VENDOR, run, use

use(VENDOR / "math" / "modeling")
from math_equivalence import is_equiv

TASKS = json.loads(Path(__file__).with_name("tasks.json").read_text())


def grade(task, answer):
    return is_equiv(answer, TASKS[task]["answer"])


if __name__ == "__main__":
    run(TASKS, grade)
