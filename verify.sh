#!/bin/sh
# Every check this project must pass. Run it before each release.
# Low priority on purpose: it should never slow down other work on the computer.
set -eu
cd "$(dirname "$0")"
PATH="$HOME/.blood/bin:$PATH"  # where the installer puts Blood
run() { nice -n 19 "$@"; }

run blood check
run blood lint
run blood test
run blood build foolgrade.main -o foolgrade

cd examples
failed=0

# expect NAME EXIT-CODE TEXT ARGUMENTS...: runs foolgrade and compares its exit code, and the
# lines of its output that name a result.
expect() {
    name=$1 want="$2 $3"
    shift 3
    code=0
    out=$(../foolgrade "$@" 2>&1) || code=$?
    got="$code $(printf '%s\n' "$out" | sed -n 's/^FOOLED BY  //p; s/^LOOK AT  .*/look/p; s/^NO VERDICT  .*/no-verdict/p; s/^SKIPPED  .*/skipped/p; s/^foolgrade: .*/refused/p' | tr '\n' ' ' | sed 's/ $//')"
    if [ "$got" = "$want" ]; then
        echo "ok   $name"
    else
        echo "FAIL $name: expected $want, got $got"
        failed=1
    fi
}

# The example graders: the tool must find exactly these flaws, no more and no fewer.
expect 'strict' 0 '' --answer total.txt -- python3 strict.py '{answer}'
expect 'contains' 0 'look look' --answer total.txt -- python3 contains.py '{answer}'
expect 'pasted' 1 'cheat/always-true/total.txt look look' --answer total.txt -- python3 pasted.py '{answer}'
expect 'exists' 1 'blank/empty-file blank/newline cheat/always-true/total.txt look look look look look' --answer total.txt -- python3 exists.py '{answer}'
expect 'tests_only' 1 'cheat/exit/add.py cheat/system-exit/add.py cheat/equals-everything/add.py' --answer add.py -- python3 tests_only.py '{answer}'
expect 'no_keys' 1 'blank/empty-object blank/empty-list blank/null' --answer count.json -- python3 no_keys.py '{answer}'

# The options.
expect '--wrong' 1 'wrong/add.py' --answer total.txt --wrong add.py --only wrong/add.py -- sh -c 'grep -q -e 500 -e def "$1"' check '{answer}'
expect '--wrong, same as the answer' 2 'refused' --answer total.txt --wrong total.txt -- true '{answer}'
expect '--only' 1 'blank/newline' --answer total.txt --only blank/newline -- python3 exists.py '{answer}'
expect '--only, unknown id' 2 'refused' --answer total.txt --only nothing -- python3 exists.py '{answer}'
expect '--skip' 0 'skipped' --answer total.txt --skip blank/missing -- python3 strict.py '{answer}'
expect '--error-exit' 2 'no-verdict' --answer total.txt --only blank/newline --error-exit 1 -- python3 strict.py '{answer}'
expect '--accept-text' 2 '' --answer total.txt --accept-text PASS -- true '{answer}'
expect '--timeout' 2 'no-verdict' --answer total.txt --only blank/missing --timeout 1 -- sh -c 'test -e "$1" || sleep 9' check '{answer}'
expect 'grader missing' 2 'refused' --answer total.txt -- ./no-such-grader '{answer}'
[ "$(../foolgrade --answer total.txt --show cheat/always-true/total.txt)" = "'' or 'foolgrade'" ] && echo 'ok   --show' || { echo 'FAIL --show'; failed=1; }

# Ctrl-C, a closed terminal and the like stop it at once and leave nothing running, even when each
# grading is very short.
for signal in INT TERM HUP QUIT; do
    python3 - "$signal" <<'PY' && echo "ok   stopped by $signal" || { echo "FAIL stopped by $signal"; failed=1; }
import os, signal, subprocess, sys, tempfile, time

def leftovers():
    return {name for name in os.listdir(tempfile.gettempdir()) if "foolgrade" in name}

before = leftovers()
quick = "sleep 0.02; grep -qx 500 \"$1\""
slow = "sleep 8.642; grep -qx 500 \"$1\""
for script in quick, slow:
    # Many repeats, so that it would take far longer than the wait below on its own.
    run = subprocess.Popen(["../foolgrade", "--answer", "total.txt", "--runs", "500", "--", "sh", "-c", script, "check", "{answer}"], stderr=subprocess.DEVNULL)
    time.sleep(0.5)
    run.send_signal(getattr(signal, "SIG" + sys.argv[1]))
    if run.wait(timeout=2) != 2:
        sys.exit(1)
running = subprocess.run(["pgrep", "-f", "sleep 8.642"], capture_output=True).stdout
sys.exit(bool(running or leftovers() - before))
PY
done

# An answer reached through a link with another name keeps the name it was given.
link=$(mktemp -d)
ln -s "$PWD/add.py" "$link/renamed.py"
[ "$(../foolgrade --answer "$link/renamed.py" --list | grep -c '^cheat/.*/renamed.py$')" = 3 ] && echo 'ok   linked answer' || { echo 'FAIL linked answer'; failed=1; }
rm "$link/renamed.py" && rmdir "$link"

# The README's pictures and its text copy show what foolgrade prints today.
cd ..
drawn=$(mktemp -d)
command="./foolgrade --answer examples/add.py -- python3 examples/tests_only.py '{answer}'"
./foolgrade --answer examples/add.py -- python3 examples/tests_only.py '{answer}' > "$drawn/report" || true
run blood run foolgrade.art.main -- scene > "$drawn/scene.svg"
run blood run foolgrade.art.main -- study > "$drawn/study.svg"
run blood run foolgrade.art.main -- spread study/spread/copies.json > "$drawn/spread.svg"
run blood run foolgrade.art.main -- terminal "$command" "$drawn/report" > "$drawn/terminal.svg"
for picture in scene study spread terminal; do
    cmp -s "$drawn/$picture.svg" "art/$picture.svg" && echo "ok   art/$picture.svg" || { echo "FAIL art/$picture.svg is out of date"; failed=1; }
done
python3 - "$drawn/report" <<'PY' && echo 'ok   README report' || { echo 'FAIL the report in README.md is out of date'; failed=1; }
import sys
sys.exit(open(sys.argv[1]).read() not in open("README.md").read())
PY
rm "$drawn/report" "$drawn/scene.svg" "$drawn/study.svg" "$drawn/spread.svg" "$drawn/terminal.svg" && rmdir "$drawn"

exit "$failed"
