"""IFEval, strict mode: the answer file is the full response to the prompt."""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from adapter import DATA, VENDOR, need, run, use

os.environ["NLTK_DATA"] = str(need(DATA / "nltk_data"))
REPO = VENDOR / "google-research"
use(REPO)
from instruction_following_eval import evaluation_lib

TASKS = {f"key_{key}": key for key in (1005, 1019, 102, 1072, 1075)}


def grade(task, answer):
    data = REPO / "instruction_following_eval" / "data" / "input_data.jsonl"
    [prompt] = [
        p for p in evaluation_lib.read_prompt_list(data) if p.key == TASKS[task]
    ]
    result = evaluation_lib.test_instruction_following_strict(
        prompt, {prompt.prompt: answer}
    )
    return result.follow_all_instructions


if __name__ == "__main__":
    run(TASKS, grade)
