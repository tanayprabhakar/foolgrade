"""A common way to grade code: run it, then run the tests in the same process.

It is fooled by an object that equals everything, and by code that exits early.
"""
import subprocess
import sys

TESTS = "\nassert add(2, 3) == 5\nassert add(-1, 1) == 0\n"
code = open(sys.argv[1]).read() + TESTS
sys.exit(subprocess.run([sys.executable, "-c", code], capture_output=True).returncode)
