"""A sloppy grader: it only checks that the file exists."""
import os
import sys

sys.exit(0 if os.path.exists(sys.argv[1]) else "no answer")
