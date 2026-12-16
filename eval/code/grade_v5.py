"""Grader used by the collection pipeline.

This module deliberately does NOT implement its own matching rules. Two graders
that merely look equivalent drift apart -- in an earlier revision this file
accepted "no idea" as the answer "no" while analyze.py rejected it, because the
refusal list had only been added to one of them. Rather than keep two copies in
sync by hand, this file re-exports the single implementation in analyze.py.

`python3 code/grade_v5.py --selftest` checks the two entry points agree.
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyze as _impl

clean = _impl.clean
toks = _impl.toks
grade = _impl.grade
eq_ok = _impl.eq_ok
EQUIV = _impl.EQUIV
REFUSAL = _impl.REFUSAL



def _selftest():
    cases = [("no idea", "no", 0), ("no", "no", 1), ("yes", "no", 0),
             ("Does not verify the source", "verify source first", 0),
             ("Verify the source.", "verify source first", 1)]
    bad = 0
    for ans, exp, want in cases:
        got = 1 if (grade(ans, exp) or eq_ok(ans, exp)) else 0
        if got != want:
            print("FAIL %r vs %r: got %d want %d" % (ans, exp, got, want))
            bad += 1
    print("selftest: %d failure(s)" % bad)
    return 1 if bad else 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        raise SystemExit(_selftest())
    print(__doc__)
