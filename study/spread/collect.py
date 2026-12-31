"""Find public copies of CRUXEval's check on GitHub, and when each one appeared.

    python3 study/spread/collect.py PRIVATE_FOLDER

Needs the GitHub command line program, logged in. Takes a few minutes, because GitHub
limits searches. Code from the copies is read and compared, never run.

Everything found is kept in PRIVATE_FOLDER. Only the summary, which names no small repository,
is written to study/spread/copies.json.
"""

import ast
import json
import statistics
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = "facebookresearch/cruxeval"
# The oldest public report that I know of: github.com/open-compass/opencompass/pull/2580
REPORTED = "2026-08-03"
LIVECODEBENCH = "LiveCodeBench/LiveCodeBench"
SEARCHES = [
    '"assert {o} == {g}" language:python',
    '"evaluate_score" "check_correctness" "code_to_execute" language:python',
    '"evaluate_score" "codeexecute_check_correctness" language:python',
    '"def evaluate_score" "gs, (c, i, o), mode" language:python',
    '"def evaluate_score" "code_to_execute" "BASE_IMPORTS" language:python',
]
# Smaller repositories are counted but not named.
NAMED_FROM_STARS = 500


def github(*arguments):
    done = subprocess.run(["gh", "api", *arguments], capture_output=True, text=True)
    if done.returncode:
        raise RuntimeError(done.stderr.strip())
    return done.stdout


def search():
    found = {}
    for text in SEARCHES:
        for page in range(1, 11):
            reply = github("-X", "GET", "search/code", "-f", f"q={text}", "-F", "per_page=100", "-F", f"page={page}")
            items = json.loads(reply)["items"]
            for item in items:
                key = (item["repository"]["full_name"], item["path"])
                found[key] = {"repo": key[0], "path": key[1], "sha": item["sha"]}
            time.sleep(7)
            if len(items) < 100:
                break
    return list(found.values())


def grading_function(source):
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError):
        return None
    named = (n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "evaluate_score")
    return next(named, None)


def pastes_the_answer(function):
    """Whether it builds a line of code that ends in: assert {expected} == {answer}"""
    for text in ast.walk(function):
        if isinstance(text, ast.JoinedStr) and len(text.values) >= 4:
            before, expected, equals, answer = text.values[-4:]
            if (
                isinstance(before, ast.Constant)
                and before.value.endswith("assert ")
                and isinstance(expected, ast.FormattedValue)
                and isinstance(equals, ast.Constant)
                and equals.value == " == "
                and isinstance(answer, ast.FormattedValue)
            ):
                return True
    return False


def read(repo, sha):
    return github(f"repos/{repo}/git/blobs/{sha}", "-H", "Accept: application/vnd.github.raw+json")


def has_the_line(repo, sha):
    function = grading_function(read(repo, sha))
    return function is not None and pastes_the_answer(function)


def add_check(copy):
    function = grading_function(read(copy["repo"], copy["sha"]))
    if function is None:
        copy["check"] = "not found"
        return
    copy["check"] = "same line" if pastes_the_answer(function) else "different"
    # Meta's function is told which half of the benchmark it grades. LiveCodeBench's is not.
    names = {n.id for n in ast.walk(function) if isinstance(n, ast.Name)}
    copy["like"] = ORIGINAL if "mode" in names else LIVECODEBENCH


def oldest_commit(repo, path, until):
    """The first commit that touched the file, looking back from the commit `until`."""
    commits, page = [], 1
    while page == 1 or len(commits) == 100:
        query = ["-f", f"path={path}", "-f", f"sha={until}", "-F", "per_page=100", "-F", f"page={page}"]
        found = json.loads(github("-X", "GET", f"repos/{repo}/commits", *query))
        if not found:
            break
        commits, page = found, page + 1
    return commits[-1]


def add_origin(copy):
    """The oldest commit with this function, also when the file has been moved since."""
    repo, path, until = copy["repo"], copy["path"], "HEAD"
    while path:
        commit = oldest_commit(repo, path, until)
        copy["added"], copy["commit"] = commit["commit"]["committer"]["date"][:10], commit["sha"]
        if not commit["parents"]:
            return
        # The state just before that commit: was the function there under another path?
        until = commit["parents"][0]["sha"]
        tree = json.loads(github(f"repos/{repo}/git/trees/{until}?recursive=1"))["tree"]
        before = [f for f in tree if f["type"] == "blob" and f["path"].rsplit("/", 1)[-1] == path.rsplit("/", 1)[-1]]
        path = next((f["path"] for f in before if has_the_line(repo, f["sha"])), None)


def stars_of(repo):
    return json.loads(github(f"repos/{repo}"))["stargazers_count"]


def by_month(dates):
    """Every month from the first copy to the last, also those without a new one."""
    year, month = map(int, min(dates)[:7].split("-"))
    months = []
    while (name := f"{year}-{month:02}") <= max(dates)[:7]:
        new = [d for d in dates if d[:7] == name]
        after = sum(d > REPORTED for d in new)
        months.append({"month": name, "before": len(new) - after, "after": after})
        year, month = (year, month + 1) if month < 12 else (year + 1, 1)
    return months


def summary(copies, repos):
    same = [c for c in copies if c["check"] == "same line"]
    dates = [r["added"] for r in repos.values()]
    stars = [r["stars"] for r in repos.values()]
    return {
        "date": date.today().isoformat(),
        "reported": REPORTED,
        "repositories": len(repos),
        "after": sum(d > REPORTED for d in dates),
        "months": by_month(dates),
        "separate_histories": len({r["commit"] for r in repos.values()}),
        "median_stars": statistics.median(stars),
        "without_stars": stars.count(0),
        "files_with_the_same_line": len(same),
        "files_with_a_different_check": sum(c["check"] == "different" for c in copies),
        "files_without_the_function": sum(c["check"] == "not found" for c in copies),
        "like_meta": sum(ORIGINAL in r["like"] for r in repos.values()),
        "like_livecodebench": sum(LIVECODEBENCH in r["like"] for r in repos.values()),
        "named": [
            {"repo": name, "stars": r["stars"], "added": r["added"], "like": r["like"], "files": r["files"]}
            for name, r in sorted(repos.items(), key=lambda pair: -pair[1]["stars"])
            if r["stars"] >= NAMED_FROM_STARS
        ],
    }


def main():
    private = Path(sys.argv[1])
    private.mkdir(parents=True, exist_ok=True)
    copies = [c for c in search() if c["repo"] != ORIGINAL]
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(add_check, copies))
        same = [c for c in copies if c["check"] == "same line"]
        list(pool.map(add_origin, same))
        names = sorted({c["repo"] for c in same})
        repos = {name: {"stars": stars} for name, stars in zip(names, pool.map(stars_of, names))}
    for name, repo in repos.items():
        mine = [c for c in same if c["repo"] == name]
        first = min(mine, key=lambda c: c["added"])
        repo |= {"added": first["added"], "commit": first["commit"], "files": sorted(c["path"] for c in mine)}
        repo["like"] = sorted({c["like"] for c in mine})
    (private / "copies.json").write_text(json.dumps({"copies": copies, "repos": repos}, indent=1))
    (HERE / "copies.json").write_text(json.dumps(summary(copies, repos), indent=1) + "\n")


if __name__ == "__main__":
    main()
