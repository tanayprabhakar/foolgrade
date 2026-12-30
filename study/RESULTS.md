# Results: 12 public benchmarks, 31 December 2026

Something wrong here? Please [open an issue](https://github.com/tanayprabhakar/foolgrade/issues). Corrections go at the top of this page. How the study was done: [rules](RULES.md) and [choice of benchmarks](SELECTION.md).

foolgrade handed wrong answers to the official graders of 12 benchmarks, 5 tasks each. On 9 of them, no certainly wrong answer was accepted. On 3, at least one was.

| Benchmark | Tasks where a certainly wrong answer got through | Which one |
|---|---|---|
| CRUXEval, output prediction | 5 of 5 | `'' or 'foolgrade'`. See [the finding](findings/cruxeval.md): it passes on all 800 tasks. |
| EvalPlus, MBPP+ | 3 of 5 | an object that equals everything. **Already reported by others.** |
| HumanEval | 3 of 5 | the same, written by hand. **Already reported by others.** |
| BFCL, DROP, GSM8K, IFEval, MATH, SQuAD 2.0, tau-bench retail, TriviaQA, WebArena | 0 of 5 each | nothing |

These numbers say nothing about any published score, or about anyone's intentions.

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
| tau-bench | 9 of 15 | Only the final state of the shop and the required facts are graded. All 9 changes were in steps that look something up and change nothing. |
| CRUXEval | 4 of 34 | "Right answer or wrong answer", on two tasks. The same cause as the finding above. |
| WebArena | 3 of 22 | Two addresses joined by "or". No browser can be on such a page. |

## Limits
- Five tasks for each benchmark, the first that fit, not a random sample. A clean result means that these few answers were rejected on these tasks. It does not mean that a benchmark cannot be cheated: a [Berkeley team](https://rdi.berkeley.edu/blog/trustworthy-benchmarks) reported other ways to cheat 13 benchmarks in April 2026, among them BFCL, tau-bench and WebArena.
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
