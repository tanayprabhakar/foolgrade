"""simple-evals, the parts graded without a model: the answer file is the model's raw text.

Each evaluation is run whole on one question. A stand-in for the model hands in the file.
"""

import gzip
import importlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from adapter import DATA, VENDOR, need, run, use

TASKS = {
    "mmlu_0": ("mmlu", 0),
    "mmlu_1": ("mmlu", 1),
    "drop_0": ("drop", 0),
    "mgsm_en_0": ("mgsm", 0),
    "humaneval_0": ("humaneval", 0),
}


def official(module):
    # The README runs the repository as a package from its parent folder.
    return importlib.import_module(f"simple-evals.{module}")


# The evaluations download their data when they are created. mmlu, drop and mgsm set the
# same fields here from the copies that setup.sh saved.


def mmlu(row):
    import pandas

    data = pandas.read_csv(need(DATA / "simple_evals_mmlu.csv"))
    evaluation = object.__new__(official("mmlu_eval").MMLUEval)
    evaluation.examples = [data.iloc[row].to_dict()]
    return evaluation


def drop(row):
    evaluation = object.__new__(official("drop_eval").DropEval)
    with gzip.open(need(DATA / "simple_evals_drop_v0_dev.jsonl.gz"), "rt", encoding="utf-8") as f:
        evaluation.test_samples = [json.loads(f.readlines()[row])]
    # Worked examples for the prompt, which nobody reads here.
    evaluation.train_samples = []
    evaluation._train_samples_per_prompt = 0
    evaluation.seed = 42
    return evaluation


def mgsm(row):
    evaluation = object.__new__(official("mgsm_eval").MGSMEval)
    lines = need(DATA / "simple_evals_mgsm_en.tsv").read_text(encoding="utf-8").splitlines()
    inputs, targets = lines[row].split("\t")
    evaluation.examples = [{"inputs": inputs, "targets": targets, "lang": "en"}]
    return evaluation


def humaneval(row):
    evaluation = official("humaneval_eval").HumanEval(num_examples=None)
    evaluation.examples = [evaluation.examples[row]]
    return evaluation


def grade(task, answer):
    # Loaded here and not at the top, because HumanEval's worker process loads this file
    # again inside its time limit.
    use(VENDOR / "human-eval")
    sys.path.append(str(need(VENDOR / "simple-evals").parent))
    types = official("types")

    class Model(types.SamplerBase):
        def _pack_message(self, role, content):
            return {"role": role, "content": content}

        def __call__(self, message_list):
            return types.SamplerResponse(answer, message_list, {})

    part, row = TASKS[task]
    result = globals()[part](row)(Model())
    print(f"score: {result.score}", file=sys.stderr)
    return result.score == 1.0


if __name__ == "__main__":
    run(TASKS, grade)
