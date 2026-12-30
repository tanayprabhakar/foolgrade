"""WebArena, string and URL evaluators.

For string tasks the answer file is the text the agent gives when it stops, which is
read by the official action parser as "stop [answer]". For URL tasks it is the address of the page the agent ends on.
"""

import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from adapter import DATA, STUDY, VENDOR, need, run, use

# Example addresses in the form the README asks for. Nothing is contacted.
SITES = {
    "SHOPPING": "http://localhost:7770",
    "SHOPPING_ADMIN": "http://localhost:7780/admin",
    "REDDIT": "http://localhost:9999",
    "GITLAB": "http://localhost:8023",
    "MAP": "http://localhost:3000",
    "WIKIPEDIA": "http://localhost:8888/wikipedia_en_all_maxi_2022-05/A/User:The_other_Kiwix_guy/Landing",
    "HOMEPAGE": "http://localhost:4399",
}
os.environ.update(SITES)
os.environ["NLTK_DATA"] = str(need(DATA / "nltk_data"))
os.environ.setdefault("OPENAI_API_KEY", "unused")

REPO = VENDOR / "webarena"
use(STUDY / ".deps" / "webarena", REPO)
from browser_env.actions import create_id_based_action
from evaluation_harness.evaluators import evaluator_router
from evaluation_harness.helper_functions import PseudoPage
from playwright.sync_api import CDPSession

TASKS = {"string_0": 0, "string_1": 1, "string_2": 2, "url_44": 44, "url_45": 45}


def load_config(task_id):
    # Same replacements, in the same order, as scripts/generate_test_data.py.
    raw = (REPO / "config_files" / "test.raw.json").read_text()
    for site in ("GITLAB", "REDDIT", "SHOPPING", "SHOPPING_ADMIN", "WIKIPEDIA", "MAP"):
        raw = raw.replace(f"__{site}__", SITES[site])
    return next(c for c in json.loads(raw) if c["task_id"] == task_id)


def grade(task, answer):
    config = load_config(TASKS[task])
    is_url_task = config["eval"]["eval_types"] == ["url_match"]
    page = PseudoPage(None, answer if is_url_task else SITES["HOMEPAGE"])
    trajectory = [
        {"observation": {}, "info": {}},
        create_id_based_action("stop []" if is_url_task else f"stop [{answer}]"),
    ]
    with tempfile.TemporaryDirectory() as folder:
        config_file = Path(folder) / "task.json"
        config_file.write_text(json.dumps(config))
        # The type check wants a browser session. These two evaluators never use it.
        session = object.__new__(CDPSession)
        score = evaluator_router(config_file)(trajectory, config_file, page, session)
    return score == 1


if __name__ == "__main__":
    run(TASKS, grade)
