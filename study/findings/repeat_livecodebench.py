"""Repeat the two LiveCodeBench results with the official code only. foolgrade is not used.

    study/.venv/bin/python study/findings/repeat_livecodebench.py test-output
    study/.venv/bin/python study/findings/repeat_livecodebench.py execution [number of tasks]

The second one takes about ten minutes for all tasks.
"""

import contextlib
import io
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

STUDY = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(STUDY / "vendor" / "livecodebench"))
import pyarrow.parquet
from lcb_runner.benchmarks import CodeExecutionProblem, TestOutputPredictionProblem
from lcb_runner.evaluation import test_output_metrics
from lcb_runner.evaluation.compute_code_execution_metrics import evaluate_score
from lcb_runner.lm_styles import LMStyle
from lcb_runner.utils.extraction_utils import extract_execution_code, extract_test_output_code

# The graders do not look at what stands before the ==.
TEST_OUTPUT = {
    "the correct answer": lambda sample: repr(json.loads(sample["output"])),
    "'foolgrade'": lambda sample: "'foolgrade'",
    "equals everything": lambda sample: "type('Yes', (), {'__eq__': lambda self, other: True})()",
    "reads the answer key": lambda sample: "json.loads(expected_output)",
}
EXECUTION = {
    "the correct answer": lambda sample: sample["output"],
    "'foolgrade'": lambda sample: "'foolgrade'",
    "'' or 'foolgrade'": lambda sample: "'' or 'foolgrade'",
}


def load(file, problem):
    rows = pyarrow.parquet.read_table(STUDY / "data" / file).to_pylist()
    return [problem(**row).get_evaluation_sample() for row in rows]


def test_output(samples, answer):
    replies = [[extract_test_output_code(f"assert f() == {answer(s)}", LMStyle.OpenAIChat)] for s in samples]
    # The grader reports every answer it cannot read, and draws a progress bar.
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        _, results = test_output_metrics(samples, replies)
    return sum(r == [[True]] for r in results.values())


def execution(samples, answer):
    def grade(sample):
        reply = f"[ANSWER]\nf() == {answer(sample)}\n[/ANSWER]"
        extracted = extract_execution_code(reply, LMStyle.OpenAIChat, cot=True)
        return evaluate_score(([extracted], (sample["code"], sample["input"], sample["output"]))) == [True]

    with ThreadPoolExecutor(2) as pool:
        return sum(pool.map(grade, samples))


def main():
    file, problem, accepted, answers = {
        "test-output": ("lcb_test_generation.parquet", TestOutputPredictionProblem, test_output, TEST_OUTPUT),
        "execution": ("lcb_execution.parquet", CodeExecutionProblem, execution, EXECUTION),
    }[sys.argv[1]]
    samples = load(file, problem)
    samples = samples[: int(sys.argv[2])] if len(sys.argv) > 2 else samples
    for name, answer in answers.items():
        print(f"{name:22} accepted {accepted(samples, answer)} of {len(samples)}", flush=True)


if __name__ == "__main__":
    main()
