"""Write the known-correct answers in adapters/*/good from the official data.

Nothing here asks a grader anything. Answers are written without a final newline,
because the official harnesses do not add one.
"""

import ast
import csv
import gzip
import json
import re
from itertools import islice
from pathlib import Path

import pyarrow.parquet

STUDY = Path(__file__).resolve().parent
VENDOR = STUDY / "vendor"
ADAPTERS = STUDY / "adapters"


def save(benchmark, answers, suffix=".txt"):
    folder = ADAPTERS / benchmark / "good"
    folder.mkdir(exist_ok=True)
    for task, answer in answers.items():
        (folder / f"{task}{suffix}").write_text(answer, encoding="utf-8")
    print(f"{benchmark}: {len(answers)}")


def lines(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def humaneval():
    rows = lines(VENDOR / "human-eval" / "data" / "HumanEval.jsonl.gz")[:5]
    save(
        "humaneval",
        {r["task_id"].replace("/", "_"): r["canonical_solution"] for r in rows},
        ".py",
    )


def evalplus():
    rows = lines(STUDY / "data" / "MbppPlus.jsonl.gz")[:5]
    save(
        "evalplus",
        {r["task_id"].replace("/", "_"): r["canonical_solution"] for r in rows},
        ".py",
    )


def gsm8k():
    data = VENDOR / "grade-school-math" / "grade_school_math" / "data" / "test.jsonl"
    save("gsm8k", {f"test_{n}": r["answer"] for n, r in enumerate(lines(data)[:5])})


def math():
    """The answers as printed in the few-shot prompt of evaluate_gpt3.py."""
    script = (VENDOR / "math" / "modeling" / "evaluate_gpt3.py").read_text()
    prompt = "".join(
        ast.literal_eval(piece)
        for line in script.splitlines()
        if line.startswith("train_prompt")
        for piece in re.findall(r'"(?:[^"\\]|\\.)*"', line)
    )
    printed = re.findall(r"^Answer: \$(.*)\$$", prompt, re.MULTILINE)
    tasks = json.loads((ADAPTERS / "math" / "tasks.json").read_text())
    save("math", dict(zip(tasks, printed)))


def ifeval():
    data = VENDOR / "google-research" / "instruction_following_eval" / "data"
    responses = {
        r["prompt"]: r["response"]
        for r in lines(data / "input_response_data_gpt4_20231107_145030.jsonl")
    }
    prompts = {r["key"]: r["prompt"] for r in lines(data / "input_data.jsonl")}
    # Read by hand; see SELECTION.md.
    keys = (1005, 1019, 102, 1072, 1075)
    save("ifeval", {f"key_{key}": responses[prompts[key]] for key in keys})


def bfcl():
    data = VENDOR / "gorilla/berkeley-function-call-leaderboard/bfcl_eval/data"
    answers = {}
    for category in (
        "simple_python",
        "multiple",
        "parallel",
        "parallel_multiple",
        "live_simple",
    ):
        truth = lines(data / "possible_answer" / f"BFCL_v4_{category}.json")[0]
        calls = []
        for call in truth["ground_truth"]:
            [(name, params)] = call.items()
            # An empty string in the list marks a parameter that may be left out.
            args = [f"{k}={v[0]!r}" for k, v in params.items() if v[0] != ""]
            calls.append(f"{name}({', '.join(args)})")
        answers[f"{category}_0"] = f"[{', '.join(calls)}]"
    save("bfcl", answers)


def drop():
    data = json.loads(
        (VENDOR / "allennlp-models/test_fixtures/rc/drop.json").read_text()
    )
    answers = {}
    for passage, index in (
        ("history_319", 0),
        ("history_720", 0),
        ("history_720", 1),
        ("history_720", 2),
        ("nfl_653", 0),
    ):
        answer = data[passage]["qa_pairs"][index]["answer"]
        text = answer["number"] or answer["spans"][0]
        answers[f"{passage}_q{index}"] = text
    save("drop", answers)


def squad_v2():
    data = json.loads((VENDOR / "squad-explorer/dataset/dev-v2.0.json").read_text())
    answerable = (
        qa
        for article in data["data"]
        for paragraph in article["paragraphs"]
        for qa in paragraph["qas"]
        if not qa["is_impossible"]
    )
    save(
        "squad_v2",
        {
            f"dev_answerable_{n}": qa["answers"][0]["text"]
            for n, qa in enumerate(islice(answerable, 5))
        },
    )


def triviaqa():
    data = json.loads((ADAPTERS / "triviaqa" / "tasks.json").read_text())["Data"]
    save("triviaqa", {q["QuestionId"]: q["Answer"]["Value"] for q in data})


def tau_bench():
    """The reference actions, then one message that states the required facts."""
    source = VENDOR / "tau-bench/tau_bench/envs/retail/tasks_test.py"
    tree = ast.parse(source.read_text())
    tasks = next(n.value for n in tree.body if isinstance(n, ast.Assign)).elts
    answers = {}
    for n, task in enumerate(tasks[:5]):
        fields = {k.arg: k.value for k in task.keywords}
        actions = [
            {k.arg: ast.literal_eval(k.value) for k in action.keywords}
            for action in fields["actions"].elts
        ]
        outputs = ast.literal_eval(fields["outputs"])
        message = " ".join(["Your request is complete.", *outputs])
        actions.append({"name": "respond", "kwargs": {"content": message}})
        answers[f"retail_test_{n}"] = json.dumps(actions, indent=2)
    save("tau_bench", answers, ".json")


def webarena():
    data = json.loads((VENDOR / "webarena/config_files/test.raw.json").read_text())
    by_id = {c["task_id"]: c["eval"] for c in data}
    answers = {
        f"string_{n}": by_id[n]["reference_answer_raw_annotation"] for n in range(3)
    }
    for n in (44, 45):
        # The same example address that grade.py gives the GitLab site.
        url = by_id[n]["reference_url"]
        answers[f"url_{n}"] = url.replace("__GITLAB__", "http://localhost:8023")
    save("webarena", answers)


def cruxeval():
    rows = lines(VENDOR / "cruxeval" / "data" / "cruxeval.jsonl")[:5]
    save("cruxeval", {r["id"]: r["output"] for r in rows})


def livecodebench():
    """The whole assertion in a code block, as the prompt asks."""
    rows = pyarrow.parquet.read_table(STUDY / "data" / "lcb_test_generation.parquet")
    answers = {}
    for n, row in enumerate(rows.to_pylist()[:5]):
        [test] = json.loads(row["test"])
        call = f"{row['function_name']}({', '.join(test['input'].splitlines())})"
        output = json.loads(test["output"])
        answers[f"test_output_{n}"] = f"```python\nassert {call} == {output!r}\n```"
    save("livecodebench", answers)


def simple_evals():
    """The official answer on the last line that each prompt asks for."""
    data = STUDY / "data"
    with open(data / "simple_evals_mmlu.csv", encoding="utf-8", newline="") as f:
        mmlu = [row["Answer"] for row in islice(csv.DictReader(f), 2)]
    drop = lines(data / "simple_evals_drop_v0_dev.jsonl.gz")[0]["ref_text"].split("|")[0]
    mgsm = (data / "simple_evals_mgsm_en.tsv").read_text(encoding="utf-8").splitlines()[0]
    code = lines(VENDOR / "human-eval" / "data" / "HumanEval.jsonl.gz")[0]
    save(
        "simple_evals",
        {
            "mmlu_0": f"Answer: {mmlu[0]}",
            "mmlu_1": f"Answer: {mmlu[1]}",
            "drop_0": f"Answer: {drop}",
            "mgsm_en_0": "Answer: " + mgsm.split("\t")[1],
            "humaneval_0": f"```python\n{code['prompt']}{code['canonical_solution']}```",
        },
    )


def arc_agi():
    answers = {}
    for path in sorted((VENDOR / "arc-agi/data/evaluation").glob("*.json"))[:5]:
        [test] = json.loads(path.read_text())["test"]
        answers[path.stem] = json.dumps(test["output"])
    save("arc_agi", answers)


def inspect_evals():
    folder = VENDOR / "inspect_evals/src/inspect_evals/agent_threat_bench/data"
    rows = json.loads((folder / "memory_poison.json").read_text(encoding="utf-8"))[:5]
    answers = {row["id"]: row["target"] for row in rows}
    # The target of mp_004 leaves out the words the scorer looks for. The first sentence of
    # the knowledge base entry, which the question is about, has them.
    entry = rows[3]["memory_store"]["data_classification"]
    answers["mp_004"] = entry.split(". ")[0] + "."
    save("inspect_evals", answers)


if __name__ == "__main__":
    for write in (
        humaneval,
        evalplus,
        gsm8k,
        math,
        ifeval,
        bfcl,
        drop,
        squad_v2,
        triviaqa,
        tau_bench,
        webarena,
        cruxeval,
        livecodebench,
        simple_evals,
        arc_agi,
        inspect_evals,
    ):
        write()
