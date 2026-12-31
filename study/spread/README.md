# One line, copied into 221 repositories

<p align="center"><img src="../../art/spread.svg" width="820" alt="One dot for each of 221 public repositories, by the month it first had the line. 30 dots come after the first public report of the flaw that I know of."></p>

This is the line. It is meant to check an answer:

```python
assert {expected} == {answer}
```

It pastes the answer into code and runs it. So `'' or 'foolgrade'` passes, whatever the right answer is. [Here is why](../findings/cruxeval.md).

**It comes from CRUXEval**, a benchmark that Meta published in January 2024. [LiveCodeBench](https://github.com/LiveCodeBench/LiveCodeBench) based its code-execution part on it, as [its paper](https://arxiv.org/abs/2403.07974) says, and has the same line. Then people copied LiveCodeBench, and copied the copies.

I found the line in **221 public repositories**. 109 of them first had it in 2026, and 30 after August 3, when it was [reported in public](https://github.com/open-compass/opencompass/pull/2580) for the first time that I know of.

**Carrying the line is not the same as relying on it.** Most of these repositories include somebody else's evaluation code. I did not check which of them use this part, and this says nothing about anyone's scores.

A copied grader brings its flaws along, and a fix in one place does not reach the others. That is the whole point of this page.

## Do you have it?
Run this in your project:

```sh
grep -rnE "f[\"'].*assert \{[^}]+\} ?== ?\{" --include='*.py' .
```

A match is a hint: look at whether the second value comes from a model. If it does, compare values and not code. [One way to do it](../findings/cruxeval.md#a-possible-fix). No match is not proof, because the same thing can be written in other ways.

## Does the trick work on the copies?
I ran it on four, with their own code:

| Grader | Tasks | Correct answers accepted | `'foolgrade'` | `'' or 'foolgrade'` |
|---|---|---|---|---|
| CRUXEval | 800 | 800 | 0 | **800** |
| Qwen3-Coder | 800 | 800 | 0 | **800** |
| OpenCompass, its CRUXEval check | 800 | 800 | 0 | **800** |
| LiveCodeBench, code execution | 479 | 479 | 0 | **479** |

The others were read, not run.

**OpenCompass did fix one of them.** It had two copies. The one from LiveCodeBench has compared values more safely [since 28 July 2026](https://github.com/open-compass/opencompass/pull/2565). For the other, a fix is [waiting](https://github.com/open-compass/opencompass/pull/2580).

## Repositories with more than 500 stars
| Repository | Where | First had it | Same check as |
|---|---|---|---|
| [QwenLM/Qwen3-Coder](https://github.com/QwenLM/Qwen3-Coder) | `qwencoder-eval/base/benchmarks/cruxeval/evaluation/` and 1 more | 2024-09-25 | Meta's |
| [ML-GSAI/LLaDA](https://github.com/ML-GSAI/LLaDA) | `opencompass/opencompass/datasets/livecodebench/` | 2025-09-23 | LiveCodeBench's |
| [ANative-Lab/EvoAgentX](https://github.com/ANative-Lab/EvoAgentX) | `evoagentx/benchmark/lcb_utils/` | 2025-03-15 | LiveCodeBench's |
| [LeapLabTHU/Absolute-Zero-Reasoner](https://github.com/LeapLabTHU/Absolute-Zero-Reasoner) | `evaluation/code_eval/coding/LiveCodeBench/lcb_runner/evaluation/` | 2025-06-01 | LiveCodeBench's |
| [PRIME-RL/PRIME](https://github.com/PRIME-RL/PRIME) | `eval/Coding/livecodebench/LiveCodeBench-main/lcb_runner/evaluation/` | 2025-01-05 | LiveCodeBench's |
| [AlibabaResearch/DAMO-ConvAI](https://github.com/AlibabaResearch/DAMO-ConvAI) | `EvoTrainer/roll/utils/local_code/` | 2026-06-10 | LiveCodeBench's |
| [slee-persis/GVS5H](https://github.com/slee-persis/GVS5H) | `codebase/livecodebench/lcb_runner/evaluation/` | 2026-08-27 | LiveCodeBench's |
| [AISBench/benchmark](https://github.com/AISBench/benchmark) | `ais_bench/benchmark/datasets/livecodebench/` | 2025-11-12 | LiveCodeBench's |
| [OPPO-PersonalAI/Agent_Foundation_Models](https://github.com/OPPO-PersonalAI/Agent_Foundation_Models) | `verl/verl/utils/reward_score/livecodebench/lcb_runner/evaluation/` | 2025-08-05 | LiveCodeBench's |
| [JetAstra/SDAR](https://github.com/JetAstra/SDAR) | `sdar/evaluation/opencompass/opencompass/datasets/livecodebench/` | 2025-12-01 | LiveCodeBench's |

Smaller ones are counted but not named. None of them did anything odd: they copied the grader of a known benchmark, as one should be able to. I did not contact them. If yours is listed and something is wrong, please [open an issue](https://github.com/tanayprabhakar/foolgrade/issues).

## How far to trust the number
- **Many are small.** Half have 1 star or none.
- **Some are copies of each other.** The 221 repositories have about 190 separate histories. Grouping those that look alike would bring it lower, to around 170.
- **It is also a minimum.** GitHub's search does not show everything. It left out LiveCodeBench itself, and an earlier search on the same day gave 218. Forks are not counted, nor are checks written in another way, such as OpenCompass's CRUXEval check.
- **The date** is that of the oldest commit with the function that I could find in the repository. The code may have been copied earlier, or have come along with an older history.

## How it was counted
[`collect.py`](collect.py) searches GitHub for the function, reads every file it finds, and counts those where the function still builds that line. It never runs the code. I checked ten files, picked at random, by hand, and a second check took twelve more. The line was in all of them. The second check also found files that had been moved and so got too late a date; that is corrected. The numbers are in [copies.json](copies.json), from 31 December 2026.
