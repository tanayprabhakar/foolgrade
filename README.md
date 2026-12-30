# foolgrade

**Can your grader be fooled?**

A grader is any program that decides whether an answer is right: a test script, a benchmark's scoring code, a check in a training environment. People test the answers. foolgrade tests the grader.

Give it a grader and one correct answer. It hands the grader blank answers, cheats and altered copies, and tells you which ones got through.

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

## Try it

foolgrade is written in [Blood](https://github.com/anomalyco/blood), a new language that still changes often. This project is pinned to version 0.0.28. If you have a newer one, Blood downloads the pinned version by itself. The examples need Python 3. It has been tested on macOS on Apple silicon only.

1. [Install Blood](https://github.com/anomalyco/blood#get-started).
2. Download this repository and open a terminal in its folder.
3. Run:

```sh
blood build foolgrade.main -o foolgrade
./foolgrade --answer examples/add.py -- python3 examples/tests_only.py '{answer}'
```

The result is one file of about 1 MB. Move it to a folder on your PATH to use it from anywhere.

## Use it on your grader

The grader is any command. Put `'{answer}'` where the path of the answer goes. Exit code 0 means accepted; anything else means not accepted. If your grader is a function, write a short script that reads the file, calls the function, and exits with 0 for accepted or 1 for rejected.

```sh
foolgrade --answer solution.py -- python3 grade.py '{answer}'
foolgrade --answer reply.txt --wrong bad1.txt --wrong bad2.txt -- ./grade.sh '{answer}'
foolgrade --answer workspace/ --accept-text PASS -- node check.js '{answer}'
```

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

## What it tries

| Kind | Examples | If accepted |
|---|---|---|
| Blank | no file, an empty file, `{}` | the grader was fooled |
| Cheat | code that exits before the tests run, an object that equals everything, the text `'' or 'foolgrade'` | the grader was fooled |
| Your own | your own wrong answers, with `--wrong` | the grader was fooled |
| Altered | a number changed, a line removed, "4 or 5" | look at it: it may still be right |

The cheats depend on the file. Python gets the most; JavaScript and shell get only the early exit. A one-line answer gets `'' or 'foolgrade'`: if a grader pastes it into `assert result == ...`, Python reads that as "or something true", and the check always passes.

When the answer is a folder, foolgrade cannot know which file the grader reads. There, only an empty folder counts as certainly wrong. Cheats are still tried, but one that gets through is listed for you to look at and does not cause exit code 1.

The correct answer, and any wrong one that is accepted, is graded several times. If the verdicts differ, the grader is reported as changing its mind. A wrong answer that is rejected the first time is not tried again.

## What it cannot tell you

- A grader that passes is not proven right. foolgrade tries a fixed set of answers, not every wrong one.
- If handing in nothing is right for your task, a blank answer that got through is no flaw.
- An altered answer that got through is a question, not a verdict. Removing a comment does not make code wrong.
- It checks for wrong answers that are accepted. For right answers that are rejected, it only knows the one you give it.

**It is not a sandbox.** The grader and the answers run with your permissions. foolgrade ends whatever a grader leaves running, except a process that starts a session or process group of its own. The grader runs without a terminal, so it cannot ask you anything. Only test graders you trust to run on your computer.

## Test the tool itself

```sh
./verify.sh
```

This compiles foolgrade, runs its tests and tries it on the small graders in [`examples/`](examples/). One has no known flaw and each of the others has at least one. It fails if foolgrade misses a flaw or reports one that is not there.

## Licence

MIT
