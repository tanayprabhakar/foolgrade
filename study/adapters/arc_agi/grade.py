"""ARC-AGI-1: the answer file is the model's raw text, which should hold the output grid.

The text goes through the official reader, is saved as a submission with one attempt, and
is scored by the official scorer.
"""

import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from adapter import VENDOR, need, run, use

use(VENDOR / "arc-agi-benchmarking" / "src")
from arc_agi_benchmarking.schemas import Attempt
from arc_agi_benchmarking.scoring.scoring import ARCScorer
from arc_agi_benchmarking.utils import save_submission

EVALUATION = VENDOR / "arc-agi" / "data" / "evaluation"
# The first five tasks of the public evaluation set. Each has one test grid.
TASKS = {n: n for n in ("00576224", "009d5c81", "00dbd492", "03560426", "05a7bcf2")}


def metadata(task, answer):
    """The record kept with each attempt. The scorer adds up its costs and times."""
    now = datetime.now(timezone.utc)
    tokens = {
        "reasoning_tokens": 0,
        "accepted_prediction_tokens": 0,
        "rejected_prediction_tokens": 0,
    }
    return {
        "model": "none",
        "provider": "none",
        "start_timestamp": now,
        "end_timestamp": now,
        "choices": [{"index": 0, "message": {"role": "assistant", "content": answer}}],
        "kwargs": {},
        "usage": {
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0,
            "completion_tokens_details": tokens,
        },
        "cost": {"prompt_cost": 0, "completion_cost": 0, "total_cost": 0},
        "task_id": task,
        "pair_index": 0,
    }


def grade(task, answer):
    try:
        attempt = Attempt(answer=answer, metadata=metadata(task, answer)).model_dump(mode="json")
    except Exception as e:
        # main.py does the same: an attempt it cannot read is saved as null and scores nothing.
        print(e, file=sys.stderr)
        attempt = None
    with tempfile.TemporaryDirectory() as folder:
        save_submission(folder, task, [{"attempt_1": attempt}])
        scorer = ARCScorer(need(EVALUATION), folder)
        result = scorer.score_task_from_file(task, Path(folder) / f"{task}.json")
    return result.score == 1.0


if __name__ == "__main__":
    run(TASKS, grade)
