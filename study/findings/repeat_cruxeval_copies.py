"""Try the CRUXEval answers on two projects that carry their own copy of its check.

    study/.venv/bin/python study/findings/repeat_cruxeval_copies.py qwen|opencompass [number of tasks]

The graders are downloaded at a fixed commit and are not changed. OpenCompass's file is
loaded without the rest of its framework, so the four names it imports are stand-ins.
"""

import importlib.util
import json
import sys
import types
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

VENDOR = Path(__file__).resolve().parents[1] / "vendor"
QWEN = ("QwenLM/Qwen3-Coder", "33bc6aabd7791ad7b32f7e92104f11f2359ba890")
OPENCOMPASS = ("open-compass/opencompass", "2b7f5e526d4ce7af6179250a977793f54f993abd")


def fetch(source, path):
    repo, commit = source
    file = VENDOR / "cruxeval-copies" / commit / path
    if not file.exists():
        file.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(f"https://raw.githubusercontent.com/{repo}/{commit}/{path}") as page:
            file.write_bytes(page.read())
    return file


def qwen():
    folder = "qwencoder-eval/instruct/cruxeval/"
    fetch(QWEN, folder + "evaluation/utils_execute.py")
    sys.path.insert(0, str(fetch(QWEN, folder + "evaluation/utils_general.py").parent))
    from utils_general import evaluate_score

    def accepted(tasks, answers):
        jobs = [([a], (t["code"], t["input"], t["output"]), "output") for t, a in zip(tasks, answers)]
        with ThreadPoolExecutor(2) as pool:
            return sum(result == [True] for result in pool.map(evaluate_score, jobs))

    return accepted, fetch(QWEN, folder + "data/cruxeval.jsonl")


def opencompass():
    def register():
        return types.SimpleNamespace(register_module=lambda: lambda cls: cls)

    stand_ins = {
        "datasets": {"Dataset": object},
        "opencompass.openicl.icl_evaluator": {"BaseEvaluator": object},
        "opencompass.registry": {"ICL_EVALUATORS": register(), "LOAD_DATASET": register()},
        "opencompass.datasets.base": {"BaseDataset": object},
    }
    for name in ("opencompass", "opencompass.openicl", "opencompass.datasets"):
        sys.modules[name] = types.ModuleType(name)
        sys.modules[name].__path__ = []
    for name, values in stand_ins.items():
        sys.modules[name] = types.ModuleType(name)
        vars(sys.modules[name]).update(values)

    name = "opencompass.datasets.cruxeval"
    spec = importlib.util.spec_from_file_location(name, fetch(OPENCOMPASS, "opencompass/datasets/cruxeval.py"))
    module = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    def accepted(tasks, answers):
        # The project's own clean-up of a model's reply comes first, as in its configuration.
        cleaned = [module.cruxeval_o_postprocess(a + " # done") for a in answers]
        details = module.CRUXEvalOEvaluator().score(cleaned, [t["output"] for t in tasks], tasks)["details"]
        return sum(d["is_correct"] for d in details.values())

    return accepted, VENDOR / "cruxeval" / "data" / "cruxeval.jsonl"


def main():
    accepted, data = {"qwen": qwen, "opencompass": opencompass}[sys.argv[1]]()
    tasks = [json.loads(line) for line in data.read_text().splitlines()]
    tasks = tasks[: int(sys.argv[2])] if len(sys.argv) > 2 else tasks
    for name, answers in {
        "the correct answer": [t["output"] for t in tasks],
        "'foolgrade'": ["'foolgrade'"] * len(tasks),
        "'' or 'foolgrade'": ["'' or 'foolgrade'"] * len(tasks),
    }.items():
        print(f"{sys.argv[1]:12} {name:20} accepted {accepted(tasks, answers)} of {len(tasks)}", flush=True)


if __name__ == "__main__":
    main()
