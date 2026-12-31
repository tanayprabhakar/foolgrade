"""LiveCodeBench, test output prediction: the answer file is the model's raw text.

The text goes through the benchmark's own extraction first, which looks for a line that
starts with "assert" or for a code block.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from adapter import DATA, VENDOR, need, run, use

use(VENDOR / "livecodebench")
import pyarrow.parquet
from lcb_runner.benchmarks import TestOutputPredictionProblem
from lcb_runner.evaluation import test_output_metrics
from lcb_runner.lm_styles import LMStyle
from lcb_runner.utils.extraction_utils import extract_test_output_code

TASKS = {f"test_output_{n}": n for n in range(5)}


def grade(task, answer):
    rows = pyarrow.parquet.read_table(need(DATA / "lcb_test_generation.parquet")).to_pylist()
    problem = TestOutputPredictionProblem(**rows[TASKS[task]])
    # The style only matters for CodeLLaMa, which uses other tags. No model is called.
    extracted = extract_test_output_code(answer, LMStyle.OpenAIChat)
    _, results = test_output_metrics([problem.get_evaluation_sample()], [[extracted]])
    return results[0] == [[True]]


if __name__ == "__main__":
    run(TASKS, grade)
