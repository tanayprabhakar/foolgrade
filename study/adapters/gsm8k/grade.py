"""GSM8K: the answer file is a full solution ending in a '#### <number>' line."""

import sys
import types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from adapter import VENDOR, run, use

# dataset.py also defines a torch Dataset class for training. The scoring function
# in the same file does not use torch, so an empty stand-in lets the file load
# without a 300 MB install.
torch = types.ModuleType("torch")
torch.utils = types.SimpleNamespace(data=types.SimpleNamespace(Dataset=object))
sys.modules["torch"] = torch

REPO = VENDOR / "grade-school-math" / "grade_school_math"
use(REPO)
from dataset import is_correct, read_jsonl

TASKS = {f"test_{n}": n for n in range(5)}


def grade(task, answer):
    return is_correct(answer, read_jsonl(REPO / "data" / "test.jsonl")[TASKS[task]])


if __name__ == "__main__":
    run(TASKS, grade)
