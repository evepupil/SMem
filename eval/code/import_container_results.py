#!/usr/bin/env python3
"""Move container results into the layout analyze.py already reads.

The container runner writes one file per arm with the same field names the
host runner used, so this is a rename plus a schema check rather than a
translation. The check is the point: a silently renamed or half-written file
would show up later as a wrong number, and that is the failure mode worth
paying for now instead of after a ten hour run.

    python3 code/import_container_results.py --src /path/to/results [--dry-run]
"""

import argparse
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

# The real grader, not a substring test. "Verify the source." must count as
# correct for "verify source first"; a home-grown `in` check said it did not,
# which is exactly the kind of silent divergence the shared implementation
# exists to prevent.
import analyze as _impl  # noqa: E402
DATA = os.path.join(HERE, "..", "data")
REQUIRED = {"id", "fid", "repo", "answer", "rc", "lat"}
ARMS = ["%s_%s" % (h, c) for h in ("claude", "codex", "dsh")
        for c in ("smem", "none", "agents")]


def load(path):
    rows = []
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    questions = json.load(open(os.path.join(DATA, "questions.json")))
    answers = json.load(open(os.path.join(DATA, "answers.json")))
    want = {q["id"] for q in questions}
    fid_of = {q["id"]: q["fid"] for q in questions}

    problems = []
    plan = []
    for arm in ARMS:
        src = os.path.join(a.src, arm + ".jsonl")
        if not os.path.exists(src):
            problems.append("%s: missing" % arm)
            continue
        rows = load(src)
        ids = [r["id"] for r in rows]
        dup = len(ids) - len(set(ids))
        missing_fields = [r["id"] for r in rows if not REQUIRED <= set(r)]
        unknown = [i for i in ids if i not in want]
        absent = want - set(ids)
        bad_fid = [r["id"] for r in rows if r["fid"] != fid_of.get(r["id"])]
        if dup:
            problems.append("%s: %d duplicate ids" % (arm, dup))
        if missing_fields:
            problems.append("%s: %d rows missing fields (%s)"
                            % (arm, len(missing_fields), missing_fields[0]))
        if unknown:
            problems.append("%s: %d ids not in questions.json (%s)"
                            % (arm, len(unknown), unknown[0]))
        if bad_fid:
            problems.append("%s: %d rows with a mismatched fid (%s)"
                            % (arm, len(bad_fid), bad_fid[0]))
        if absent:
            problems.append("%s: %d questions unanswered" % (arm, len(absent)))

        ok = sum(1 for r in rows
                 if _impl.grade(r["answer"] or "", answers[r["fid"]]["answer"])
                 or _impl.eq_ok(r["answer"] or "", answers[r["fid"]]["answer"]))
        tmo = sum(1 for r in rows if r["rc"] != 0)
        h, c = arm.split("_")
        dest = (os.path.join(DATA, "agents", "%s_agents.jsonl" % h)
                if c == "agents" else os.path.join(DATA, "%s_%s.jsonl" % (h, c)))
        plan.append((arm, dest, rows, ok, tmo))

    print("%-16s %5s %6s %6s %7s" % ("arm", "rows", "ok", "acc", "timeout"))
    for arm, _dest, rows, ok, tmo in plan:
        print("%-16s %5d %6d %5.1f%% %7d"
              % (arm, len(rows), ok, 100.0 * ok / len(rows), tmo))

    if problems:
        print("\nPROBLEMS:")
        for p in problems:
            print("  " + p)
        if not a.dry_run:
            print("\nrefusing to import while problems remain")
            return 1
    else:
        print("\nall arms complete, schema matches")

    if a.dry_run:
        print("\n(dry run: nothing written)")
        return 0

    for arm, dest, rows, _ok, _tmo in plan:
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        tmp = dest + ".tmp"
        with open(tmp, "w") as fh:
            for r in rows:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
        shutil.move(tmp, dest)
        print("wrote %s (%d rows)" % (dest, len(rows)))
    print("\nnow run: python3 code/analyze.py && python3 gen_report.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
