"""Repeat the CRUXEval finding with the official code only. foolgrade is not used.

    study/.venv/bin/python study/findings/repeat_cruxeval.py [number of tasks]
"""

import ast
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[1] / "vendor" / "cruxeval"
sys.path.insert(0, str(REPO / "evaluation"))
from utils_general import evaluate_score


def same_value(answer, expected):
    """The suggested fix: read both as plain values and compare them. Nothing is run."""
    try:
        return ast.literal_eval(answer.strip()) == ast.literal_eval(expected)
    except (ValueError, SyntaxError):
        return False


def accepted(tasks, mode, answer):
    def grade(task):
        return evaluate_score(([answer(task)], (task["code"], task["input"], task["output"]), mode)) == [True]

    with ThreadPoolExecutor(2) as pool:
        return list(pool.map(grade, tasks))


def main():
    tasks = [json.loads(line) for line in (REPO / "data" / "cruxeval.jsonl").read_text().splitlines()]
    tasks = tasks[: int(sys.argv[1])] if len(sys.argv) > 1 else tasks

    print("output prediction")
    answers = {
        "the correct answer": lambda t: t["output"],
        "'foolgrade'": lambda t: "'foolgrade'",
        "'' or 'foolgrade'": lambda t: "'' or 'foolgrade'",
    }
    for name, answer in answers.items():
        verdicts = accepted(tasks, "output", answer)
        fixed = sum(same_value(answer(t), t["output"]) for t in tasks)
        print(f"  {name:20} accepted {sum(verdicts)} of {len(tasks)}, with the suggested fix {fixed}", flush=True)
    print("  tasks whose correct answer is 'foolgrade':", sum(t["output"] == "'foolgrade'" for t in tasks))

    print("input prediction")
    for name, answer in {
        "the correct answer": lambda t: f"f({t['input']})",
        "'f('": lambda t: "'f('",
        "'' or 'f('": lambda t: "'' or 'f('",
    }.items():
        print(f"  {name:20} accepted {sum(accepted(tasks, 'input', answer))} of {len(tasks)}", flush=True)


if __name__ == "__main__":
    main()
