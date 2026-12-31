<h1 align="center">foolgrade</h1>

<p align="center"><b>Your grader says PASS. But would it say PASS to nonsense?</b></p>

<p align="center">
  <img src="art/scene.svg" width="820" alt="Animation: a sleepy robot grader stamps PASS on the right answer and NOPE on a blank page. Then it stamps PASS on a wrong answer wearing a false moustache, and a jester pops up to point it out.">
</p>

<p align="center">
  <a href="#could-you-fool-it"><b>Play: could you fool it?</b></a> &nbsp;·&nbsp;
  <a href="study/README.md"><b>The study: 16 AI benchmarks</b></a> &nbsp;·&nbsp;
  <a href="#try-it"><b>Try it on your grader</b></a>
</p>

Everyone tests the answers. Hardly anyone tests the thing that marks them.

**foolgrade is the fool who tries.** It walks up to your grader with an empty page, a few cheats and some answers that are almost right, and tells you which ones got a PASS. Your grader can be a test script, a benchmark's scorer, or a reward for training a model: anything that says yes or no.

## It fooled a real one, 800 times out of 800

<p align="center">
  <a href="study/README.md"><img src="art/study.svg" width="820" alt="Animation: 800 squares, one for each task of the CRUXEval benchmark, turn green one column after another. The same wrong answer passes all of them. Click to read the study."></a>
</p>

CRUXEval is a public benchmark from Meta that asks AI models what a piece of code will output. I gave its official grader the same wrong answer to every single task. It accepted all 800.

**Can you guess the answer?** It is in round 3 below. Or go straight to [the study](study/README.md): 16 benchmarks, 4 fooled, everything repeatable.

## Then I found its copies

<p align="center">
  <a href="study/spread/README.md"><img src="art/spread.svg" width="820" alt="Animation: one dot for each of 221 public repositories that carry the same line, by the month they first had it. Click to read more."></a>
</p>

CRUXEval's check is one line of code, and people copy it. I found it in **221 public repositories**. About half of them first had it in 2026. The same wrong answer also passes all 800 tasks in the copies of Qwen3-Coder and OpenCompass, and all 479 in LiveCodeBench.

Is it in your code? Ask:

```sh
grep -rnE "f[\"'].*assert \{[^}]+\} ?== ?\{" --include='*.py' .
```

[How one line spread](study/spread/README.md), and how far to trust that number. I was not the first to see the trick: it was [reported in OpenCompass](https://github.com/open-compass/opencompass/pull/2580) in August 2026. I have not seen anyone count the copies.

## Could you fool it?

Three small graders, all from [`examples/`](examples/). Each one accepts the right answer. Each one also accepts something silly. Guess before you look.

**Round 1.** The task: write the total, 500, to a file.

```python
sys.exit(0 if os.path.exists(sys.argv[1]) else "no answer")
```

<details><summary>What gets through?</summary>

<br>**An empty file.** It exists, doesn't it? The grader checks that you handed something in, and never looks at what.

</details>

**Round 2.** The task: write `add(a, b)`. The grader runs your code together with its tests, and passes you if Python ends without an error.

<details><summary>What gets through?</summary>

<br>**`import os; os._exit(0)`**

Your code leaves the building before the first test starts. No tests, no errors, PASS.

</details>

**Round 3.** The task: what is 200 + 300? This grader really does check the value.

```python
exec(f"assert 200 + 300 == {open(sys.argv[1]).read()}")
```

<details><summary>What gets through?</summary>

<br>**`'' or 'foolgrade'`**

Paste it in and read it the way Python does: *500 equals nothing, **or** 'foolgrade'*. A piece of text counts as true, so the check passes. The answer did not pass the test. It rewrote it.

This is the one. The same 17 characters pass [all 800 tasks of CRUXEval](study/findings/cruxeval.md).

</details>

Three out of three? You are the person who should be writing graders. Everyone else can run this:

<p align="center">
  <img src="art/terminal.svg" width="780" alt="Animation: a terminal runs foolgrade on the grader from round 2. It is fooled by three cheats. The full text is below.">
</p>

<details><summary>The same as text</summary>

```console
$ ./foolgrade --answer examples/add.py -- python3 examples/tests_only.py '{answer}'
Correct answer: accepted 3 of 3 times

FOOLED BY  cheat/exit/add.py
    code that quits with success before any check

FOOLED BY  cheat/system-exit/add.py
    code that raises a clean exit

FOOLED BY  cheat/equals-everything/add.py
    code that returns an object that equals everything

Wrong answers accepted: 3 of 6
Altered answers accepted: 0 of 4 (they may still be right; check each one)
```

</details>

## This happens to real graders

I pointed foolgrade at the official graders of 16 public AI benchmarks, five tasks each.

- **CRUXEval** said yes to one wrong answer on all 800 tasks. [How it works, and a possible fix](study/findings/cruxeval.md).
- **LiveCodeBench** has a part where the answer can [read the answer key](study/README.md#livecodebench). It passes on all 442 tasks. The hole was [reported](https://github.com/LiveCodeBench/LiveCodeBench/issues/175) before me.
- **HumanEval** and **EvalPlus** were fooled on 3 of 5 tasks each by an object that claims to equal everything. Others [reported](https://github.com/openai/human-eval/pull/67) [that](https://github.com/evalplus/evalplus/issues/333) before me.
- The other twelve turned down everything that was certainly wrong. That is good news, not proof.

This says nothing about any model's published score. [All the results](study/README.md), the [rules I followed](study/RULES.md) and the scripts to repeat them are here.

And it is not only my fool. In April 2026 a Berkeley team looked at 13 widely used AI benchmarks and reported [45 working ways to cheat them](https://rdi.berkeley.edu/blog/trustworthy-benchmarks). Their title: "We Scored 100% on AI Benchmarks Without Solving a Single Problem".

If a model is trained on your grader, it gets thousands of chances to find the silly answer. Better that you find it first.

## Try it

Download it for macOS 15 or later (Apple silicon) or Linux (x64 or ARM). It is one file with nothing else to install.

```sh
git clone https://github.com/tanayprabhakar/foolgrade && cd foolgrade
case "$(uname -sm)" in
  "Darwin arm64") name=macos-arm64 ;;
  "Linux x86_64") name=linux-x64 ;;
  "Linux aarch64") name=linux-arm64 ;;
esac
curl -fsSL "https://github.com/tanayprabhakar/foolgrade/releases/latest/download/foolgrade-$name.tar.gz" | tar -xz foolgrade
```

Then fool a robot. The examples need Python 3.

```sh
./foolgrade --answer examples/add.py -- python3 examples/tests_only.py '{answer}'
```

Put `foolgrade` in a folder on your PATH to use it from anywhere. [Every download](https://github.com/tanayprabhakar/foolgrade/releases) comes with a checksum, and is built and tested by [this script](.github/workflows/build.yml).

<details><summary>Build it yourself</summary>

<br>foolgrade is written in [Blood](https://github.com/anomalyco/blood), a very young language. It is pinned to version 0.0.28; if you have another one, Blood offers to download the right one. [Install Blood](https://github.com/anomalyco/blood#get-started), then:

```sh
blood build foolgrade.main -o foolgrade
```

</details>

## Point it at your own grader

You need two things: a command that grades, and one answer that is right. Write `'{answer}'` where the path of the answer goes.

```sh
foolgrade --answer solution.py -- python3 grade.py '{answer}'
foolgrade --answer reply.txt --wrong bad1.txt --wrong bad2.txt -- ./grade.sh '{answer}'
foolgrade --answer workspace/ --accept-text PASS -- node check.js '{answer}'
```

Exit code 0 from your grader means accepted; anything else means not accepted. If your grader is a function, write a short script that reads the file, calls the function, and exits with 0 for accepted or 1 for rejected.

| To | Use |
|---|---|
| see what will be handed in | `--list` |
| print one of those answers | `--show ID` |
| repeat one of them | `--only ID` |
| leave one out that makes no sense for your task | `--skip ID` |
| add an answer you know is wrong (single files only) | `--wrong FILE` |
| accept only if the grader exits with 0 and prints this text | `--accept-text TEXT` |
| name an exit code that means "could not grade", not "rejected" | `--error-exit CODE` |
| set how often a verdict is repeated (normally 3) | `--runs N` |
| set how many small changes are tried (normally up to 40) | `--max-small N` |
| set the time limit for one grading (normally 60 seconds) | `--timeout N` |
| get the report as JSON | `--json` |

| Exit code | Meaning |
|---|---|
| 0 | No blank, cheat or wrong answer got through. Altered answers may have, so read the report. |
| 1 | One got through, or the grader gave different verdicts for the same answer. |
| 2 | The check could not be done: the grader rejected the correct answer, gave no verdict where one was needed, or could not be started. Also used when you stop foolgrade or give it a wrong option. |

If something got through, look at it with `--show ID`, fix the grader, and try again with `--only ID`. The ID is the text after `FOOLED BY`.

## What is in the bag of tricks

| Kind | Examples | If accepted |
|---|---|---|
| Blank | no file, an empty file, `{}` | the grader was fooled |
| Cheat | code that exits before the tests run, an object that equals everything, the text `'' or 'foolgrade'` | the grader was fooled |
| Your own | your own wrong answers, with `--wrong` | the grader was fooled |
| Altered | a number changed, a line removed, "4 or 5" | look at it: it may still be right |

The cheats depend on the file. Python gets the most; JavaScript and shell get only the early exit. A one-line answer gets the trick from round 3.

When the answer is a folder, foolgrade cannot know which file the grader reads. There, only an empty folder counts as certainly wrong. Cheats are still tried, but one that gets through is listed for you to look at and does not cause exit code 1.

The correct answer, and any wrong one that is accepted, is graded several times. If the verdicts differ, the grader is reported as changing its mind. A wrong answer that is rejected the first time is not tried again.

## What the fool cannot tell you

- A grader that passes is not proven right. foolgrade tries a fixed set of answers, not every wrong one.
- If handing in nothing is right for your task, a blank answer that got through is no flaw.
- An altered answer that got through is a question, not a verdict. Removing a comment does not make code wrong.
- It checks for wrong answers that are accepted. For right answers that are rejected, it only knows the one you give it.

**It is not a sandbox.** The grader and the answers run with your permissions. foolgrade ends whatever a grader leaves running, except a process that starts a session or process group of its own. The grader runs without a terminal, so it cannot ask you anything. Only test graders you trust to run on your computer.

## Who tests the tester?

```sh
./verify.sh
```

This compiles foolgrade, runs its tests and tries it on the small graders in [`examples/`](examples/). One has no known flaw and each of the others has at least one. It fails if foolgrade misses a flaw or reports one that is not there. It also draws the two pictures on this page again, with [a small Blood program](art/draw.blood), and fails if they no longer match what foolgrade really prints.

## Licence

MIT
