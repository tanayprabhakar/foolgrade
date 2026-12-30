"""Run foolgrade on every known-correct answer and keep the full reports in results/."""

import concurrent.futures
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ADAPTERS = Path("adapters")
RESULTS = Path("results")
# Blanks that never reach the official grader, because the benchmark does not take such input.
NOT_AN_ANSWER = {"tau_bench": ["blank/empty-file", "blank/newline", "blank/null"]}
OUTCOMES = {0: "held", 1: "fooled", 2: "unclear"}


def check(answer):
    adapter = answer.parents[1]
    # The adapters exit with 2 when the official grader crashed and 3 when nothing was graded.
    command = ["nice", "-n", "19", "../foolgrade", "--answer", str(answer), "--json",
               "--max-small", "12", "--error-exit", "2", "--error-exit", "3", "--timeout", "120",
               "--", ".venv/bin/python", str(adapter / "grade.py"), "{answer}", answer.stem]
    # None of these graders takes a file, so a missing file is skipped for all of them.
    skip = [a for id in ["blank/missing", *NOT_AN_ANSWER.get(adapter.name, [])] for a in ("--skip", id)]
    # Wrong answers written by hand, where foolgrade cannot make the usual cheat itself.
    wrong = [a for f in sorted(adapter.glob(f"wrong/{answer.stem}.*")) for a in ("--wrong", str(f))]
    command[4:4] = skip + wrong
    env = {**os.environ, "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}
    done = subprocess.run(command, capture_output=True, text=True, env=env)
    try:
        report = {"outcome": OUTCOMES[done.returncode], **json.loads(done.stdout)}
    except json.JSONDecodeError:
        report = {"outcome": "error", "error": done.stderr.strip()}
    report = {"benchmark": adapter.name, "task": answer.stem, **report}
    folder = RESULTS / adapter.name
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{answer.stem}.json").write_text(json.dumps(report, indent=2) + "\n")
    print(report["outcome"], adapter.name, answer.stem, flush=True)


if __name__ == "__main__":
    # Relative paths from here on, so that no report holds the name of a folder on this computer.
    os.chdir(HERE)
    names = sys.argv[1:] or sorted(p.parent.name for p in ADAPTERS.glob("*/grade.py"))
    answers = [a for n in names for a in sorted((ADAPTERS / n / "good").iterdir())]
    # Two at a time, so the study never crowds out other work on the computer.
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        list(pool.map(check, answers))
