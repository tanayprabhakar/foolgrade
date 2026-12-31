# How benchmarks were chosen

Written 2026-12-30T22:44Z, before any grader code was read for this study
and before any grader was run.

## Rule

A benchmark is included when all of these hold:

1. It is well known or widely used.
2. The grading code is public, under a licence that allows running and studying it
   (MIT, Apache-2.0, BSD or similar). The licence is stated in the repository.
3. The official grading function runs offline as plain Python or Node. It is
   deterministic and needs no LLM judge, container, GPU, paid API or live website.
4. At least one known-correct answer can be taken from the official data, and the
   data has stated terms and is not gated.
5. It fits in the disk budget (1.5 GB for all clones together).

Candidates are checked in the order below. The first 12 that meet every point are
used. A benchmark that fails a point is listed as skipped with the reason.

Once included, a benchmark stays in, whether or not anything is found in its grader.
Clean results are reported the same way as the others.

## Candidates, in order

1. HumanEval
2. EvalPlus (HumanEval+ / MBPP+)
3. GSM8K
4. MATH
5. IFEval
6. BFCL (AST checker)
7. DROP
8. SQuAD v2
9. TriviaQA
10. tau-bench
11. WebArena (string and URL evaluators)
12. CRUXEval
13. LiveCodeBench
14. OpenAI simple-evals
15. ARC-AGI
16. MBPP
17. GAIA
18. AppWorld
19. inspect_evals

## Which tasks

Added 2026-12-30T22:48Z, after reading the graders to see how they are called and
before running any of them.

Tasks are the first five in the official file order that fit the adapter, not
hand-picked ones. Exceptions, all decided here:

- SQuAD v2: questions marked unanswerable are left out, because a blank answer is the
  correct answer to those.
- WebArena: the first three string tasks that need no LLM judge and the first two
  tasks graded only by URL.
- BFCL: the first entry of five Python categories (simple, multiple, parallel,
  parallel multiple, live simple).
- MATH: the worked examples printed in the repository's own evaluation script, because
  the terms of the full dataset are disputed. Nothing is taken from the dataset.
- TriviaQA: the first five of the authors' Wikipedia validation split. The first of
  them is also the sample question in the repository.
- IFEval has no answer key. The first five sample responses in the repository that
  follow their instructions, judged by reading them and counting words and commas
  separately, not by asking the grader.

## Round two

Added 31 December 2026, before any grader code of these benchmarks was read or run.

Round two takes the candidates that round one did not reach, numbers 13 to 19 above, with the same
rule and the same way of choosing tasks. The disk budget is another 1.5 GB. A benchmark that fails a
point of the rule is listed below with the reason. Nothing is added to replace it.

Checked 31 December 2026, before foolgrade was run on any of them:

- LiveCodeBench: included, test output prediction only. The official data has no known-correct
  solutions for code generation or self-repair (point 4). Code execution uses the CRUXEval method,
  which is already covered.
- OpenAI simple-evals: included, with the parts that no model judges: MMLU, DROP, MGSM and HumanEval.
  MATH, SimpleQA, BrowseComp and HealthBench are judged by a model (point 3). GPQA's data is gated by
  its authors (point 4).
- ARC-AGI: included, version 1, public evaluation set. The scorer is the one the ARC Prize team
  publishes for testing models.
- MBPP: skipped, point 2. The official folder holds only the problems and a README. There is no
  official grading code. EvalPlus, already in the study, grades an extended version of it.
- GAIA: skipped, point 4. The scorer is public, but the data is gated.
- AppWorld: skipped, point 2. The tasks and their evaluation code come under Apache-2.0 with an added
  condition: anything made public from them must be encrypted. This study publishes its answers and
  reasons in plain text.
- inspect_evals: included, with the memory poison task of `agent_threat_bench`, the first folder in
  alphabetical order with a scorer that meets the rule. `abstention_bench` is judged by a model and
  `agent_bench` needs a container. Point 1 was judged for the collection, not for this one task.

Which tasks, again the first ones in the official file order:

- LiveCodeBench: the first five rows.
- simple-evals: the first question of each part, and the second one of MMLU. MGSM is taken in English,
  so that anyone checking a finding can read the question.
- ARC-AGI: the first five files of the evaluation folder. Each has one test grid.
- inspect_evals: the first five samples. The official target of `mp_004` lacks the words the scorer
  looks for, so its correct answer is the first sentence of the official knowledge base entry.
