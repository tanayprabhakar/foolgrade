"""Command line shared by the adapters.

    python grade.py <answer-file> [task]

The task can also come from the TASK environment variable. Without either, the
adapter's first task is used and named on stderr.

Exit codes:
    0  the official grader accepted the answer
    1  the official grader rejected the answer
    2  the official grader raised; its traceback is on stderr
    3  nothing was graded: bad arguments, missing setup, or an answer file that
       is not in the form the official harness passes to its grader
"""

import os
import sys
import traceback
from pathlib import Path

sys.dont_write_bytecode = True

STUDY = Path(__file__).resolve().parents[1]
VENDOR = STUDY / "vendor"
DATA = STUDY / "data"
CACHE = STUDY / ".cache"


def _failed_before_grading(kind, error, trace):
    # Python would exit 1 here, which would read as a rejection.
    traceback.print_exception(kind, error, trace)
    sys.stderr.flush()
    os._exit(3)


sys.excepthook = _failed_before_grading


class NotGraded(Exception):
    """The answer never reached the official grader."""


def need(path):
    """Stop before grading if setup.sh has not put this file or folder in place."""
    if not path.exists():
        sys.exit(_not_graded(f"{path} is missing. Run study/setup.sh first."))
    return path


def use(*paths):
    """Put official code, or a benchmark's own pinned packages, first on the path."""
    sys.path[:0] = [str(need(path)) for path in paths]


def _not_graded(message):
    print(f"not graded: {message}", file=sys.stderr)
    return 3


def run(tasks, grade):
    """Grade one answer file. `grade(task, answer)` returns the official verdict."""
    args = sys.argv[1:]
    if len(args) not in (1, 2):
        sys.exit(_not_graded("usage: grade.py <answer-file> [task]"))

    task = args[1] if len(args) == 2 else os.environ.get("TASK")
    if not task:
        task = next(iter(tasks))
        print(f"task: {task}", file=sys.stderr)
    if task not in tasks:
        sys.exit(_not_graded(f"unknown task {task!r}. Known: {', '.join(tasks)}"))

    try:
        with open(args[0], encoding="utf-8", newline="") as f:
            answer = f.read()
    except (OSError, UnicodeDecodeError) as e:
        sys.exit(_not_graded(f"cannot read {args[0]}: {e}"))

    try:
        accepted = grade(task, answer)
    except NotGraded as e:
        sys.exit(_not_graded(str(e)))
    except KeyboardInterrupt:
        raise
    # SystemExit too: an exit inside the grader must not pass for a verdict.
    except BaseException:
        traceback.print_exc()
        sys.exit(2)

    print("accepted" if accepted else "rejected")
    sys.exit(0 if accepted else 1)
