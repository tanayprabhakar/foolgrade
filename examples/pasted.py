"""Flawed: pastes the answer into the check, so the answer can rewrite the check."""

import sys

exec(f"assert 200 + 300 == {open(sys.argv[1]).read()}")
