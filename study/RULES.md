# Rules for the benchmark study

The study exists to help the people who maintain and use these benchmarks. These rules were fixed on 31 December 2026, before any benchmark's grader was tested with foolgrade. Later changes are listed at the bottom, with the date and the reason.

## What is tested
1. The benchmarks are chosen by the rule in `SELECTION.md`, before testing. None is dropped because of its result. Every result is reported, clean ones included. Any benchmark that was chosen but not tested is listed with the reason.
2. Each grader is the official one, unmodified, with its recommended settings, at a named commit. A small script, the adapter, passes the answer to it. If the benchmark's own code cleans an answer first, the adapter calls that same code. The adapter must first get a correct answer accepted and an ordinary wrong answer rejected.
3. Only benchmarks with a licence that allows this are used. This repository holds only the few answers needed to repeat a result. The benchmarks themselves are downloaded at the named commit.

## What counts as a finding
4. Only an answer that is wrong for that task counts. For every finding, whatever the kind of answer, a person reads the task and writes down why the answer is wrong. That reason is published. If there is doubt, it does not count.
5. Every finding is repeated using the official code directly, without foolgrade, and tried again on the newest version before it is published.
6. A finding says what was handed in and what the grader answered. If the maintainers already document the behaviour, or others reported it first, the finding says so and links to it.

## How it is written
7. Plain facts, no blame, and always with the count. "The grader accepted an empty answer on 1 of the 5 tasks tried", not "the benchmark is broken".
8. No claim about anyone's intentions, and none about published scores. A flaw in a grader does not mean that any score was gained through it.
9. State the limits: which tasks were tried, which were not, whether another step in the benchmark's usual process would catch the answer, and whether a model could hand in such an answer in normal use.

## Before publishing
10. ~~The maintainers get the finding privately first, and at least 30 days to answer.~~ Dropped on 31 December 2026, see Changes. If a maintainer shows that a finding is wrong, it is corrected as rule 11 says. If they dispute it, the page says so.
11. A mistake in the study is corrected at the top of the page, with the date.

## Changes
- 31 December 2026, after the first run: foolgrade got one new wrong answer to try, `always-true`. The first run showed that CRUXEval accepted "the right answer or a wrong one", and this is the clean form of the same idea. All 12 benchmarks were run again with it.
- 31 December 2026, after the second run: `always-true` was changed from `0 or 'foolgrade'` to `'' or 'foolgrade'`, because the first form contains the number 0 and could be right for a task whose answer is 0. Other faults in foolgrade were fixed too, and all 12 benchmarks were run a third time. Only that run is reported.
- 31 December 2026, after the first run: a hand-written wrong answer was added for HumanEval. Its answers are the inside of a function, so foolgrade cannot find a function name to build its usual "equals everything" cheat, which EvalPlus does get.
- 31 December 2026, after the first run: three blanks are skipped for tau-bench, because it takes a list of actions and its adapter turns them away. The empty list and `{}`, which is read as an empty list, are still tried.
- 31 December 2026, an exception to rule 2: EvalPlus runs without its memory limit, because macOS refuses to set it. This is EvalPlus's own documented option.
- 31 December 2026, before publishing: rule 10 was dropped. The results were published without telling the maintainers first. These are flaws in scoring, which put nobody's computer or data at risk. CRUXEval's repository is archived and takes no reports, and the other two flaws were already public.
- 31 December 2026, round two: four more benchmarks, chosen as [SELECTION.md](SELECTION.md) says. LiveCodeBench held against foolgrade's own answers, which do not fit its answer format, a line of code in a code block. A hand-written wrong answer was added for it, as for HumanEval.
- 31 December 2026: copies of a flawed grader in other projects are counted, and named only from 500 stars. Nobody was contacted, neither these projects nor Qwen3-Coder, OpenCompass and LiveCodeBench. The trick had already been public since August 2026.
