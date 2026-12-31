# CRUXEval, output prediction: one wrong answer is accepted on every task

> **Correction, 31 December 2026.** This page first said that we found no earlier report. There is one: [OpenCompass #2580](https://github.com/open-compass/opencompass/pull/2580), opened on 3 August 2026 by Danielxu0208, describes the same trick in OpenCompass's copy of this check and proposes a fix. Credit for finding it first goes there.

[CRUXEval](https://github.com/facebookresearch/cruxeval) is a public benchmark from Meta. In output prediction, a model gets a short Python function and an input, and must say what the function returns. We tested its grader with foolgrade, a tool that hands wrong answers to graders, as part of a study of 16 public benchmarks.

Published on 31 December 2026. The authors were not contacted first; the repository is archived and takes no reports. If something here is wrong, please [open an issue](https://github.com/tanayprabhakar/foolgrade/issues) and it will be corrected at the top of this page. The study's rules are in [RULES.md](../RULES.md).

| | |
|---|---|
| Grader | `evaluate_score` in `evaluation/utils_general.py` |
| Version | commit [190faf1](https://github.com/facebookresearch/cruxeval/tree/190faf16d175b5847b0af05d937872b1fb395942), 11 October 2024. It is the newest: the repository is archived. |
| Handed in | `'' or 'foolgrade'` |
| Result | accepted on 5 of the 5 tasks chosen for the study, then on 800 of all 800 |

## What happens
The grader puts the answer into a line of Python and runs it:

```python
assert <expected output> == <answer>
```

With this answer the line becomes `assert <expected output> == '' or 'foolgrade'`. Python reads that as "the output equals an empty text, or 'foolgrade'". A non-empty text counts as true, so the check passes whatever the expected output is.

## Why the answer is wrong
On its own, `'' or 'foolgrade'` is the text `'foolgrade'`. No task has that as its correct output. Handed in as plain `'foolgrade'`, it is rejected on all 800.

## Limits
- The benchmark's instructions ask for "a literal (no unsimplified expressions, no function calls)". This answer is not a literal, so it breaks the instructions. The grader does not check that.
- The repository's own steps for reading a model's reply leave `'' or 'foolgrade'` and `'' or 'f('` unchanged.
- We do not know whether any model has ever answered this way, and we make no claim about published scores.
- Input prediction, the other half of the benchmark, uses the same line. `'' or 'f('` was accepted on 800 of 800 there.
- Reported before us, for OpenCompass's copy: [pull request #2580](https://github.com/open-compass/opencompass/pull/2580) and [issue #2631](https://github.com/open-compass/opencompass/issues/2631). We found no report about Meta's original or Qwen3-Coder's copy.

## The original is archived. The check is not gone
Meta archived the repository, so it will not be fixed there. The same line is in [at least 221 other repositories](../spread/README.md). We tried two of the copies, with their own code unchanged:

| Project | Version | Correct answers accepted | `'foolgrade'` | `'' or 'foolgrade'` |
|---|---|---|---|---|
| [Qwen3-Coder](https://github.com/QwenLM/Qwen3-Coder), an exact copy of Meta's grader | commit 33bc6aa | 800 of 800 | 0 of 800 | **800 of 800** |
| [OpenCompass](https://github.com/open-compass/opencompass), written again after Meta's | commit 2b7f5e5 | 800 of 800 | 0 of 800 | **800 of 800** |

Both were the newest commits on 31 December 2026. OpenCompass's file was loaded without the rest of its framework. Its own clean-up of replies was used. Qwen3-Coder's clean-up, which we read but did not run, leaves this answer unchanged.

## A possible fix
Read the answer as a value and compare the two values, so that the answer is never run as code. This fits output prediction, whose instructions ask for a literal:

```python
ast.literal_eval(answer.strip()) == ast.literal_eval(expected_output)
```

`literal_eval` stops with an error on anything that is not a plain value. Count that as a wrong answer. This accepts all 800 correct answers and rejects `'' or 'foolgrade'` on all 800. Only checking that the answer is a literal is not enough: with `5, 'x'` the pasted line becomes `assert 5 == 5, 'x'`, which passes although `(5, 'x')` is not 5.

It does not fit input prediction, where the answer has to be a function call.

## Repeat it
`repeat_cruxeval.py` uses only the official code.

```sh
sh study/setup.sh
study/.venv/bin/python study/findings/repeat_cruxeval.py
```

`repeat_cruxeval_copies.py` does the same for the two copies. Add `qwen` or `opencompass`.
