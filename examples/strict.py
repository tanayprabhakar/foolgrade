"""A careful grader: the file must hold exactly the number 500."""
import sys

try:
    answer = open(sys.argv[1]).read().strip()
except FileNotFoundError:
    sys.exit("no answer")
sys.exit(0 if answer == "500" else "wrong")
