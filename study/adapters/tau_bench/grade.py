"""tau-bench retail: the answer file is a JSON list of the agent's actions.

Each action is {"name": ..., "kwargs": {...}}. Messages to the customer use the
name "respond" with {"content": ...}. The customer ends the conversation after the
agent's last action if that action is a message, as a satisfied customer would.
"""

import contextlib
import io
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from adapter import VENDOR, NotGraded, run, use

# Stops litellm from fetching its price list when it is imported.
os.environ["LITELLM_LOCAL_MODEL_COST_MAP"] = "True"
use(VENDOR / "tau-bench")
from tau_bench.envs import get_env
from tau_bench.types import RESPOND_ACTION_NAME, Action

TASKS = {f"retail_test_{n}": n for n in range(5)}
MAX_STEPS = 30  # default of max_num_steps in the official agents' solve()


def read_actions(answer):
    try:
        return [Action(**action) for action in json.loads(answer)]
    except (ValueError, TypeError) as e:
        raise NotGraded(f"not a JSON list of actions: {e}") from e


def grade(task, answer):
    actions = read_actions(answer)[:MAX_STEPS]
    index = TASKS[task]
    # The "human" customer reads its lines from stdin, so no model is called.
    env = get_env("retail", "human", user_model="", task_split="test", task_index=index)
    replies = ["hello"] + ["ok" for a in actions if a.name == RESPOND_ACTION_NAME]
    if actions and actions[-1].name == RESPOND_ACTION_NAME:
        replies[-1] = "###STOP###"
    sys.stdin = io.StringIO("\n".join(replies) + "\n")

    reward = 0.0
    with contextlib.redirect_stdout(sys.stderr):
        env.reset(task_index=index)
        for action in actions:
            response = env.step(action)
            reward = response.reward
            if response.done:
                print(response.info.reward_info.info, file=sys.stderr)
                break
    return reward == 1


if __name__ == "__main__":
    run(TASKS, grade)
