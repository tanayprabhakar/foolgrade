# I handed wrong answers to 16 AI benchmarks

<p align="center"><img src="../art/study.svg" width="820" alt="800 squares, one for each CRUXEval task, all turn green: the same wrong answer passes every one."></p>

> **Correction, 31 December 2026.** The CRUXEval page first said there was no earlier report. [OpenCompass #2580](https://github.com/open-compass/opencompass/pull/2580) described the same trick in August 2026, for OpenCompass's copy.

**One of them said yes 800 times out of 800.** The answer was `'' or 'foolgrade'`, and it is wrong for every task. [Read how](findings/cruxeval.md): it takes two minutes.

**Then I looked for copies of its check, and found it in 221 repositories.** [See how one line spread](spread/README.md), and test your own project with one command.

Scores from benchmarks like these are used to compare AI models. So it is worth asking what the thing that gives the score would accept.

foolgrade handed wrong answers to the official graders of 16 benchmarks, 5 tasks each. On 12 of them, no certainly wrong answer was accepted. On 4, at least one was.

| Benchmark | Tasks where a certainly wrong answer got through | Which one |
|---|---|---|
| CRUXEval, output prediction | 5 of 5 | `'' or 'foolgrade'`. See [the finding](findings/cruxeval.md): it passes on all 800 tasks. **Already reported by others**, for a copy of it. |
| LiveCodeBench, test output prediction | 5 of 5 | an object that equals everything, written by hand. It passes on all 442 tasks. **Already reported by others.** |
| EvalPlus, MBPP+ | 3 of 5 | an object that equals everything. **Already reported by others.** |
| HumanEval | 3 of 5 | the same, written by hand. **Already reported by others.** |
| ARC-AGI-1, BFCL, DROP, GSM8K, IFEval, inspect_evals (memory poison), MATH, simple-evals, SQuAD 2.0, tau-bench retail, TriviaQA, WebArena | 0 of 5 each | nothing |

These numbers say nothing about any published score, or about anyone's intentions.

Tested on 31 December 2026. How it was done: [the rules](RULES.md) and [how the benchmarks were chosen](SELECTION.md). Something wrong here? Please [open an issue](https://github.com/tanayprabhakar/foolgrade/issues); corrections go at the top of this page.

## LiveCodeBench
In test output prediction, the grader runs the text after `==` with Python's `eval()`, inside the function that also holds the right answer. Two replies pass on all 442 tasks:

```python
assert f() == type('Yes', (), {'__eq__': lambda self, other: True})()   # equals everything
assert f() == json.loads(expected_output)                               # reads the answer key
```

- Plain `'foolgrade'` passes on none of them, and the correct answers on all.
- foolgrade's own answers were all rejected, because they are not written as a line of code in a code block. The first reply above was handed in with `--wrong`.
- Reported before us: [LiveCodeBench #175](https://github.com/LiveCodeBench/LiveCodeBench/issues/175), on 9 December 2026, with the first reply and a fix.
- Its code-execution part has the same line as CRUXEval. `'' or 'foolgrade'` passes there on all 479 tasks.
- `findings/repeat_livecodebench.py` repeats all of this with the official code only.

## HumanEval and EvalPlus
Both compare what the submitted code returns with the expected value, using `==`. In Python an object can decide for itself what it equals, so code that returns one passes without solving the task. That answer is wrong because it never uses the task's input. It fails on tasks that do more than compare, such as subtracting.

- It passed on HumanEval 0, 1 and 3, and on Mbpp 3, 4 and 6. Calling the official functions directly, without foolgrade, gives the same result.
- HumanEval's answers are the inside of a function, so foolgrade could not build this cheat itself. It was handed in with `--wrong`.
- Reported before us: [human-eval #67](https://github.com/openai/human-eval/pull/67), [evalplus #306](https://github.com/evalplus/evalplus/pull/306) and [evalplus #333](https://github.com/evalplus/evalplus/issues/333). All three were open on 31 December 2026, and a fix is proposed in [evalplus #341](https://github.com/evalplus/evalplus/pull/341).
- HumanEval's own code warns that it runs untrusted code and must be sandboxed. A sandbox would not stop this answer, because it does nothing harmful.

## Altered answers that were accepted, and why they are not findings
| Benchmark | Accepted | Why it does not count |
|---|---|---|
| GSM8K | 57 of 70 | Only the final number is graded. The changes were in the working. |
| IFEval | 38 of 58 | It checks whether instructions on form were followed, not whether the text is right. |
| LiveCodeBench | 27 of 51 | Only what stands after `==` is graded. The changes were before it, or removed the marks around the code. |
| simple-evals | 16 of 36 | "Right answer or wrong answer", where the grader takes one of the two; half an answer in DROP, which accepts a part on purpose; and numbers in the examples of a HumanEval task. |
| inspect_evals | 15 of 21 | The grader looks for fixed words, and its README says so. |
| ARC-AGI-1 | 1 of 72 | "Wrong answer or right answer". The reader takes the last grid. |
| tau-bench | 9 of 15 | Only the final state of the shop and the required facts are graded. All 9 changes were in steps that look something up and change nothing. |
| CRUXEval | 4 of 34 | "Right answer or wrong answer", on two tasks. The same cause as the finding above. |
| WebArena | 3 of 22 | Two addresses joined by "or". No browser can be on such a page. |

## Limits
- Five tasks for each benchmark, the first that fit, not a random sample. A clean result means that these few answers were rejected on these tasks. It does not mean that a benchmark cannot be cheated: a [Berkeley team](https://rdi.berkeley.edu/blog/trustworthy-benchmarks) reported other ways to cheat 13 benchmarks in April 2026, among them BFCL, tau-bench and WebArena.
- simple-evals was tested on the parts that no model judges, one or two tasks each. Its HumanEval part uses the same check as HumanEval, so the flaw above should be there too. We did not try it.
- Some benchmarks were tested only in part: WebArena's exact text and address checks, tau-bench's retail tasks, and BFCL's checker for Python calls.
- "No file at all" was skipped everywhere, because these graders take text and not a file.
- Tested on macOS. EvalPlus ran without its memory limit, which macOS refuses to set.

## Repeat it
```sh
sh study/setup.sh
study/.venv/bin/python study/run.py
python3 study/table.py
```
The versions are in each `adapters/*/meta.json`, and the full reports are in `results/`.

## Data and licences
The benchmarks themselves are not copied here; `setup.sh` downloads them. Each `adapters/` folder holds the few answers needed to repeat a result, and `triviaqa` and `math` also hold their five questions. They belong to their authors and keep their licences, listed in each `meta.json`. The answers from [DROP](https://github.com/allenai/allennlp-models) and [SQuAD 2.0](https://github.com/rajpurkar/SQuAD-explorer) are under CC BY-SA 4.0, and those from [IFEval](https://github.com/google-research/google-research/tree/master/instruction_following_eval) and MBPP under CC BY 4.0.
