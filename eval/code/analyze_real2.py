#!/usr/bin/env python3
"""Recompute the real-documentation round from raw runs.

The numbers in data/real2/stats.json used to be assembled by hand, which made the
weakest round of the evaluation the only one whose figures could not be reproduced.
This script derives every published figure from data/real2/{questions,answers}.json
plus the six rep directories, and rewrites stats.json.

    python3 code/analyze_real2.py

Grading is the same deterministic string matcher used by the main table
(analyze.grade + analyze.eq_ok), so no LLM judge is involved.
"""

import argparse
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from analyze import grade, eq_ok, wilson, mcnemar  # noqa: E402

ROOT = os.path.dirname(HERE)


def _harness_version():
    """Read the pinned Claude Code version out of the Dockerfile.

    The prose used to say 2.1.332 while the image that produced these runs pins
    2.1.331; a hardcoded label cannot notice that. Reading the ARG keeps the
    metadata and the recipe in step, and check_docs_numbers.py pins the same
    string in the docs.
    """
    path = os.path.join(ROOT, "docker", "Dockerfile")
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("ARG CLAUDE_VERSION="):
                    return line.split("=", 1)[1].strip()
    except OSError:
        pass
    return "unknown"


HARNESS_VERSION = _harness_version()
DATA = os.path.join(ROOT, "data", "real2")
# Overridden by --data so the same statistics can be computed for the
# large-corpus round, which shares this layout but not this directory.

ARMS = ["claude_smem", "claude_agents", "claude_none"]
CONDS = ("smem", "agents", "none", "grep")
HARNESSES = ("claude", "dsh", "codex")
SHORT = {"%s_%s" % (h, c): ("%s/%s" % (h, c) if h != "claude" else c)
         for h in HARNESSES for c in CONDS}

# Items left out of the primary metric, with the reason stated plainly.
# `deps#1` used to be here too: its key was "pnpm install" while the question said
# "reply with only the name", so a correct "pnpm" scored zero. The key is now fixed
# and the item counts.
EXCLUDED = {
    "hashicorp_terraform::release#1":
        "strict string matching rejects the verbose form. The question asks for the "
        "assignment only (version.dev=no); every run answered with the full linker "
        "path (github.com/hashicorp/terraform/version.dev=no or -X '...'), which "
        "contains the answer but not as a standalone token.",
}


def correct(row, key):
    if str(row.get("rc")) != "0":
        return False
    ans = row.get("answer") or ""
    return bool(grade(ans, key) or eq_ok(ans, key))


def arms_present(data):
    """Every arm that actually has data, in a stable order.

    Rounds differ in which harness ran (claude only, then dsh, later maybe
    codex) and which conditions were included (grep is optional). Hardcoding the
    list meant a dsh-only round silently produced zero arms and divided by zero.
    """
    found = set()
    for pat in ("rep*/*.jsonl", "rep*/*/*.jsonl"):
        for path in glob.glob(os.path.join(data, pat)):
            name = os.path.basename(path)
            if name.endswith(".jsonl"):
                found.add(name[:-6])
    order = ["%s_%s" % (h, c) for h in HARNESSES for c in CONDS]
    picked = [a for a in order if a in found]
    return picked or list(ARMS)


def main():
    global DATA
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=DATA,
                    help="round directory holding questions.json, answers.json "
                         "and rep1..repN")
    a = ap.parse_args()
    DATA = a.data

    qs = json.load(open(os.path.join(DATA, "questions.json")))
    keys = json.load(open(os.path.join(DATA, "answers.json")))
    usable = [q for q in qs if q["id"] not in EXCLUDED]
    reps = sorted(glob.glob(os.path.join(DATA, "rep*")))
    n = len(usable)

    if not reps:
        sys.exit("no rep directories under data/real2/")

    # results[arm][rep_index][qid] = bool
    arms = arms_present(DATA)
    results = {a: [] for a in arms}
    done = {a: [] for a in arms}
    incomplete = {a: 0 for a in arms}
    raw_rows = []
    for rp in reps:
        for arm in arms:
            # Two layouts: the original round wrote repN/<arm>.jsonl; the
            # container runner writes repN/<arm>/<arm>.jsonl because it wipes
            # every other file in its output directory (an arm must not be able
            # to read the previous arm's answers).
            path = os.path.join(rp, arm + ".jsonl")
            if not os.path.exists(path):
                path = os.path.join(rp, arm, arm + ".jsonl")
            rows = {}
            if not os.path.exists(path):
                incomplete[arm] += n
                results[arm].append({q["id"]: False for q in usable})
                continue
            for line in open(path):
                r = json.loads(line)
                r["_arm"] = arm
                rows[r["id"]] = r
            # Infrastructure failures are not wrong answers. If a retry of the
            # same item completed, use that row: the first failure measured the
            # network, not the memory design. Retries are produced with the same
            # rule for every arm (code/retry_failed.sh), so this does not favour
            # whichever arm happens to run longest.
            # The retry script names directories by rep number ("1"), the
            # rounds name them "rep1"; accept either so the merge cannot
            # silently do nothing because of a path spelling.
            base = os.path.basename(rp)
            parent = os.path.dirname(rp)
            retry = None
            for name in (base, base.replace("rep", "")):
                cand = os.path.join(parent, "retry_out", name, arm + ".jsonl")
                if os.path.exists(cand):
                    retry = cand
                    break
            if retry:
                for line in open(retry):
                    r = json.loads(line)
                    prev = rows.get(r["id"])
                    if prev is None or (str(prev.get("rc")) != "0"
                                        and str(r.get("rc")) == "0"):
                        r["_arm"] = arm
                        rows[r["id"]] = r
                        r["_retried"] = True
            raw_rows.extend(rows.values())
            per_item = {}
            per_done = {}
            for q in usable:
                r = rows.get(q["id"])
                if r is None:
                    incomplete[arm] += 1
                    per_item[q["id"]] = False
                    per_done[q["id"]] = False
                    continue
                per_item[q["id"]] = correct(r, keys[q["id"]]["answer"])
                per_done[q["id"]] = str(r.get("rc")) == "0"
            results[arm].append(per_item)
            done[arm].append(per_done)

    # Strict: a run that died is a wrong answer.
    acc = {}
    for arm in arms:
        acc[arm] = [round(100.0 * sum(d.values()) / n, 1) for d in results[arm]]

    # Clean: denominator counts only runs the harness completed. A gateway that
    # drops a request says nothing about the memory design, and on this gateway
    # failures track run length rather than condition, so leaving them in would
    # quietly penalise whichever arm runs longest.
    clean = {}
    failed = {}
    for arm in arms:
        per_rep = []
        nfail = 0
        for d, dn in zip(results[arm], done[arm]):
            ok = [qid for qid in dn if dn[qid]]
            per_rep.append(100.0 * sum(d[q] for q in ok) / len(ok) if ok else 0.0)
            nfail += len(dn) - len(ok)
        clean[arm] = [round(x, 1) for x in per_rep]
        failed[arm] = nfail
    clean_mean = {arm: round(sum(clean[arm]) / len(clean[arm]), 1) for arm in arms}
    mean = {arm: round(sum(acc[arm]) / len(acc[arm]), 1) for arm in arms}
    span = {arm: round(max(acc[arm]) - min(acc[arm]), 1) for arm in arms}

    # pooled Wilson interval over reps x items (items are paired, so this is a
    # descriptive interval, not an independent-sample one; the paired test below
    # is the inferential claim)
    ci = {}
    for arm in arms:
        k = sum(sum(d.values()) for d in results[arm])
        ci[arm] = wilson(k, n * len(reps))

    pairs = []
    for h in HARNESSES:
        have = [c for c in CONDS if "%s_%s" % (h, c) in arms]
        for a, b in (("smem", "none"), ("agents", "none"), ("smem", "agents"),
                     ("grep", "none"), ("smem", "grep"), ("agents", "grep")):
            if a in have and b in have:
                # Claude keeps the bare pair names the report generator and
                # the docs already refer to; other harnesses are prefixed.
                label = ("%s_vs_%s" % (a, b) if h == "claude"
                         else "%s_%s_vs_%s" % (h, a, b))
                pairs.append((label, "%s_%s" % (h, a), "%s_%s" % (h, b)))
    paired = {name: [] for name, _, _ in pairs}
    for i in range(len(reps)):
        for name, a, b in pairs:
            only_a = only_b = 0
            for q in usable:
                qid = q["id"]
                x = results[a][i][qid]
                y = results[b][i][qid]
                if x and not y:
                    only_a += 1
                elif y and not x:
                    only_b += 1
            paired[name].append([only_a, only_b, mcnemar(only_a, only_b)])

    # pooled per-item judgment: an item counts as answered correctly when at least
    # 4 of the 6 rounds got it right. Rounds are not independent observations, so
    # this is the claim used for the real-document round, and the paired test on it
    # is reported alongside the per-round ones.
    majority = {}
    for arm in arms:
        majority[arm] = {}
        for q in usable:
            qid = q["id"]
            majority[arm][qid] = sum(results[arm][i][qid] for i in range(len(reps))) >= (
                len(reps) // 2 + 1)
    paired_majority = {}
    for name, a, b in pairs:
        only_a = only_b = 0
        for q in usable:
            qid = q["id"]
            x, y = majority[a][qid], majority[b][qid]
            if x and not y:
                only_a += 1
            elif y and not x:
                only_b += 1
        paired_majority[name] = [only_a, only_b, mcnemar(only_a, only_b)]
    majority_acc = {arm: round(100.0 * sum(majority[arm].values()) / n, 1) for arm in arms}

    # how many items flip at least once across the six rounds, per arm
    flips = {}
    for arm in arms:
        cnt = 0
        for q in usable:
            qid = q["id"]
            vals = {results[arm][i][qid] for i in range(len(reps))}
            if len(vals) > 1:
                cnt += 1
        flips[arm] = cnt

    stable = {"stable_correct": {}, "stable_wrong": {}, "flipped": {}}
    for arm in arms:
        sc = sw = fl = 0
        for q in usable:
            qid = q["id"]
            vals = [results[arm][i][qid] for i in range(len(reps))]
            if all(vals):
                sc += 1
            elif not any(vals):
                sw += 1
            else:
                fl += 1
        stable["stable_correct"][arm] = sc
        stable["stable_wrong"][arm] = sw
        stable["flipped"][arm] = fl

    resources = {}
    for arm in arms:
        rows = [r for r in raw_rows if r.get("_arm") == arm]
        toks = sorted(r["tok"] for r in rows if r.get("tok"))
        probed = [r for r in rows if r.get("mem_hits") is not None]
        touched = sum(1 for r in probed if (r.get("mem_hits") or 0) > 0)
        tools = sorted(r["tools"] for r in probed if r.get("tools") is not None)
        resources[arm] = {
            "n": len(rows),
            "tok_median": toks[len(toks) // 2] if toks else None,
            "tok_p90": toks[int(len(toks) * 0.9)] if toks else None,
            "tok_max": toks[-1] if toks else None,
            "probed": len(probed),
            "mem_touch_rate": round(100 * touched / len(probed), 1) if probed else None,
            "tools_median": tools[len(tools) // 2] if tools else None,
        }

    out = {
        "meta": {
            "questions": len(qs),
            "usable": n,
            "excluded": sorted(EXCLUDED),
            "excluded_reason": EXCLUDED,
            "repos": len({q["repo"] for q in qs}),
            "runs_per_arm": len(reps),
            "arms": ARMS,
            "model": "deepseek-v4.1-flash",
            "harness": "claude-code %s" % HARNESS_VERSION,
            "grading": "deterministic string match (analyze.grade + eq_ok), no LLM judge",
            "note": "regenerate with python3 code/analyze_real2.py",
        },
        "acc": acc,
        "mean": mean,
        # Denominator excludes runs the harness never completed (gateway
        # transport errors, timeouts). Reported next to the strict number so a
        # reader can see how much of the gap is infrastructure.
        "mean_completed": clean_mean,
        "failed_runs": failed,
        "span_pp": span,
        "wilson_pooled": ci,
        "paired_per_round": paired,
        "paired_majority": paired_majority,
        "majority_acc": majority_acc,
        "flips": flips,
        "item_level_6rounds": stable,
        "incomplete": incomplete,
        "resources": resources,
    }
    # What each arm spent, and whether the mechanism was visibly used. Both
    # matter for reading the accuracy: the control arm has no instruction file
    # and explores instead, so a low score can mean "spent the budget" rather
    # than "had no memory"; and an arm can answer correctly without ever
    # touching the notes, which is right for the wrong reason.
    path = os.path.join(DATA, "stats.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"wrote {path}")
    print(f"usable {n}/{len(qs)}  reps {len(reps)}")
    for arm in arms:
        print(f"  {SHORT[arm]:7s} mean {mean[arm]:5.1f}  "
              f"span {span[arm]:4.1f}  wilson {ci[arm]}  "
              f"clean {clean_mean[arm]:5.1f}  failed {failed[arm]}")


if __name__ == "__main__":
    main()
