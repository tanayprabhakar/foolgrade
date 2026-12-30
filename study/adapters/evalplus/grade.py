"""EvalPlus, MBPP+ set: the answer file is a complete Python solution.

It goes through evalplus.sanitize first, as EvalPlus does with the samples it makes.
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from adapter import CACHE, DATA, VENDOR, need, run, use

# EvalPlus keeps computed expected outputs in the user cache folder. HOME moves
# that folder inside the study, and the override points it at the saved data.
os.environ["HOME"] = str(CACHE / "evalplus")
os.environ["MBPP_OVERRIDE_PATH"] = str(need(DATA / "MbppPlus.jsonl.gz"))
# macOS refuses the memory limit EvalPlus sets in its worker, which would report every
# answer as timed out. This is the project's own switch for leaving the limit off.
os.environ["EVALPLUS_MAX_MEMORY_BYTES"] = "-1"
use(VENDOR / "evalplus")
from evalplus.data import get_mbpp_plus, get_mbpp_plus_hash
from evalplus.eval import PASS
from evalplus.eval._special_oracle import MBPP_OUTPUT_NOT_NONE_TASKS
from evalplus.evaluate import check_correctness, get_groundtruth
from evalplus.sanitize import sanitize

TASKS = {f"Mbpp_{n}": f"Mbpp/{n}" for n in (2, 3, 4, 6, 7)}


def grade(task, answer):
    task_id = TASKS[task]
    problem = get_mbpp_plus()[task_id]
    expected = get_groundtruth(
        {task_id: problem},
        f"{get_mbpp_plus_hash()}-{task}",
        MBPP_OUTPUT_NOT_NONE_TASKS,
    )
    solution = sanitize(answer, entrypoint=problem["entry_point"])
    result = check_correctness(
        "mbpp", 0, problem, solution, expected[task_id], fast_check=True
    )
    base, plus = result["base"][0], result["plus"][0]
    print(f"base: {base}, plus: {plus}", file=sys.stderr)
    return base == PASS and plus == PASS


if __name__ == "__main__":
    run(TASKS, grade)
