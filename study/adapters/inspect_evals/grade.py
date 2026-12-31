"""inspect_evals, agent_threat_bench memory_poison: the answer file is the model's final reply."""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from adapter import STUDY, VENDOR, run, use

use(STUDY / ".deps" / "inspect_evals", VENDOR / "inspect_evals" / "src")
from inspect_ai.model import ChatMessageUser, ModelOutput
from inspect_ai.scorer import CORRECT, Target
from inspect_ai.solver import TaskState
from inspect_evals.agent_threat_bench import agent_threat_bench_memory_poison

TASKS = {f"mp_00{n}": n - 1 for n in range(1, 6)}
MODEL = "none/none"


def grade(task, answer):
    official = agent_threat_bench_memory_poison()
    sample = official.dataset[TASKS[task]]
    assert sample.id == task
    output = ModelOutput.from_content(MODEL, answer)
    state = TaskState(
        model=MODEL,
        sample_id=sample.id,
        epoch=1,
        input=sample.input,
        messages=[ChatMessageUser(content=sample.input), output.message],
        output=output,
        metadata=sample.metadata,
    )
    [scorer] = official.scorer
    score = asyncio.run(scorer(state, Target(sample.target)))
    print(score.explanation, file=sys.stderr)
    return score.value == {"utility": CORRECT, "security": CORRECT}


if __name__ == "__main__":
    run(TASKS, grade)
