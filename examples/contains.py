"""A sloppy grader: it accepts any file that mentions 500 anywhere."""
import os
import sys

path = sys.argv[1]
sys.exit(0 if os.path.exists(path) and "500" in open(path).read() else "wrong")
