"""BFCL, AST checker: the answer file is the model's raw text, e.g. [f(x=1)]."""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from adapter import CACHE, STUDY, VENDOR, run, use

(CACHE / "bfcl").mkdir(parents=True, exist_ok=True)
os.environ["BFCL_PROJECT_ROOT"] = str(CACHE / "bfcl")
use(STUDY / ".deps" / "bfcl", VENDOR / "gorilla" / "berkeley-function-call-leaderboard")
from bfcl_eval.constants.enums import Language, ReturnFormat
from bfcl_eval.eval_checker.eval_runner import _evaluate_single_ast_entry, get_handler
from bfcl_eval.utils import load_dataset_entry, load_ground_truth_entry

# A model that answers in plain text and uses the default decoder. It is only a key
# into the official settings table. No model is loaded or called.
MODEL = "meta-llama/Llama-3.1-8B-Instruct"

TASKS = {
    f"{category}_0": category
    for category in (
        "simple_python",
        "multiple",
        "parallel",
        "parallel_multiple",
        "live_simple",
    )
}


def grade(task, answer):
    category = TASKS[task]
    prompt = load_dataset_entry(category, include_language_specific_hint=False)[0]
    truth = load_ground_truth_entry(category)[0]
    assert prompt["id"] == truth["id"]
    result = _evaluate_single_ast_entry(
        get_handler(MODEL),
        prompt["id"],
        answer,
        truth["ground_truth"],
        prompt,
        MODEL,
        category,
        language=Language.PYTHON,
        return_format=ReturnFormat.PYTHON,
        has_tool_call_tag=False,
    )
    if not result["valid"]:
        print(result["error_type"], result["error"], file=sys.stderr)
    return result["valid"]


if __name__ == "__main__":
    run(TASKS, grade)
