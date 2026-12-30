"""HumanEval: the answer file is the completion that follows the prompt."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from adapter import VENDOR, run, use

use(VENDOR / "human-eval")
from human_eval.data import read_problems
from human_eval.execution import check_correctness

TASKS = {f"HumanEval_{n}": f"HumanEval/{n}" for n in range(5)}


def grade(task, answer):
    problem = read_problems()[TASKS[task]]
    result = check_correctness(problem, answer, timeout=3.0)
    print(result["result"], file=sys.stderr)
    return result["passed"]


if __name__ == "__main__":
    run(TASKS, grade)
