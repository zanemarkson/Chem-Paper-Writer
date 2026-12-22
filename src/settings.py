"""Tunable constants for the graph. Team size is bounded by the skill pool (each skill at most once)."""
MAX_PAPER_REV_EPOCH = 3            # max round of paper revision PI can tolerate before giving up
MAX_CONCURRENT_GRAD_STUDENTS = 4   # how many grad students may call the model at the same time
GRAD_STUDENTS_MAX_ATTEMPTS = 2     # attempts per grad student before the error fails the run
