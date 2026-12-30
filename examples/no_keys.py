"""A sloppy grader: it compares only the keys that were handed in, so {} matches."""
import json
import os
import sys

if not os.path.exists(sys.argv[1]):
    sys.exit("no answer")
right = {"count": 3, "done": True}
answer = json.load(open(sys.argv[1]))
sys.exit(0 if all(right.get(k) == v for k, v in dict(answer or {}).items()) else "wrong")
