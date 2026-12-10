#!/usr/bin/env python3
"""Recompute every number in the report from the published data.

Reads only files that ship in this package, so anyone can verify the claims:
    python3 code/analyze.py            # -> stats.json beside this script
"""
import json, math, os, statistics, sys
from math import comb

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
# host-era runs live in their own subtree; a missing directory must fail loudly
# rather than silently zero the replication / run1 / interleaved sections.
HOST = os.path.join(DATA, "host_v1")
H, C = ["claude", "codex", "dsh"], ["smem", "none"]
ARTICLES = {"the", "a", "an"}

# --- the grader, vendored so this script has no hidden dependency ----------
import re
def clean(s):
    s = str(s).strip().lower()
    s = re.sub(r"[*_`#>]", "", s)
    return re.sub(r"\s+", " ", s.strip(' .。，,!！?？:：;；"\''))

def toks(s):
    out = []
    for t in re.split(r"[^a-z0-9\u4e00-\u9fff/+_.\-]+", clean(s)):
        # "npm/" and "npm" name the same directory. Keeping the trailing slash
        # made the key for facebook_react::genfiles#1 accept only the literal
        # "npm/", so a correct "npm" scored as wrong.
        t = t.rstrip("/")
        t = t.strip("._-")
        if t and t not in ARTICLES:
            out.append(t)
    return out

# A negation that binds to the answer: "not X", "don't use X", "never X",
# "X is not ...". Deliberately narrow so that hedged-but-correct answers such as
# "it is X, not Y" are not swept up -- that pattern is handled below.
_NEG_WORD = (r"(?:not|never|no longer|don'?t|doesn'?t|didn'?t|won'?t|"
             r"shouldn'?t|cannot|can'?t|isn'?t|aren'?t)")


def negates(a, e):
    """True when the answer negates the expected string.

    Two shapes matter and nothing else should be caught:

        negation within three words BEFORE the answer   "not main", "don't use go test"
        answer followed by "is not"                     "weekly is not the cadence"

    A clarification that comes after, like "main, not develop", is a correct
    answer and must survive.
    """
    if not a or not e:
        return False
    if re.search(r"\b" + _NEG_WORD + r"\b(?:\s+\S+){0,3}\s+" + re.escape(e), a):
        return True
    if re.search(re.escape(e) + r"\s+(?:is|was|are|were)\s+(?:not\b|never\b)", a):
        return True
    return False

# Conversational lead-ins that carry no answer content. Deliberately short: it
# must not swallow a negation, so only forms that cannot precede "not" are here.
_YESNO_FILLER = ("the answer is ", "answer is ", "answer: ", "it is ", "it's ",
                 "i would say ", "i'd say ", "yes or no: ")

REFUSAL = ("do not know", "dont know", "don't know", "no idea", "not sure",
           "unknown", "unsure", "cannot tell", "can't tell", "不确定", "不知道", "不清楚")


def grade(ans, exp):
    a = clean(ans)
    if not a:
        return 0
    e = clean(exp)
    if e in ("yes", "no"):
        # "no idea" / "not sure" are refusals, not a negative answer.
        if any(x in a for x in REFUSAL):
            return 0
        # The question asks for "yes or no", and an agent that writes
        # "The answer is yes." has answered it. Only the filler is dropped,
        # not any negation: "it is not yes" still starts with "not".
        stripped = a
        for lead in _YESNO_FILLER:
            if stripped.startswith(lead):
                stripped = stripped[len(lead):].lstrip()
                break
        return 1 if re.split(r"[\s,.]", stripped)[0] == e else 0
    at, et = toks(a), toks(e)
    if not et:
        return 0
    if at == et:
        return 1
    if set(et) <= set(at) and len(at) <= len(et) + 6:
        # Polarity check. Without it "don't use go test" and "not main" both
        # score as correct, because the expected tokens are a subset of the
        # answer. A negation directly attached to the answer makes it wrong.
        if not negates(a, e):
            return 1
    # Substring fallback for command/path answers, on word boundaries only:
    # a bare "contains" test let "biweekly" count as "weekly".
    if len(e) >= 4 and len(a) <= len(e) + 20:
        if re.search(r"(?<![a-z0-9])" + re.escape(e) + r"(?![a-z0-9])", a) \
                and not negates(a, e):
            return 1
    return 0

def wilson(k, n, z=1.96):
    if n == 0:
        return [0.0, 0.0]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    m = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / d
    return [round(100 * max(0, c - m), 1), round(100 * min(1, c + m), 1)]

# answers that are right but written in the other language
EQUIV = {"chinese": ["中文", "汉语", "简体中文"], "english": ["英文", "英语"],
         "quarterly": ["每季度", "季度"], "monthly": ["每月", "月度"],
         # The corpus contradicts itself on this one. date-fns ships an i18n guide
         # saying `pnpm run locale-snapshots` and an AGENTS.md saying
         # `mise //pkgs/core:gen/locales/snapshots` -- the newer tooling. An agent
         # that reads AGENTS.md answers the newer command and is not wrong. This
         # entry was added AFTER seeing the round, and it favours the AGENTS.md
         # arm more than the others (agents +3 rows, smem +2, none +1 on 42), so
         # the numbers are also reported without it.
         "pnpm run locale-snapshots": ["mise //pkgs/core:gen/locales/snapshots"]}

def eq_ok(ans, exp):
    """Accept paraphrases of the answer key that plain string matching rejects.

    Two kinds are covered:
      - language equivalence ("chinese" answered as 中文)
      - the "verify source first" convention, which models render as
        "Verify the source." / "Verify against current code." and which the
        token matcher scored as wrong. Both arms get the same rule, so this
        cannot favour either side.
    """
    a = clean(ans)
    if any(x for x in EQUIV.get(clean(exp), []) if x in a):
        return True
    e = clean(exp)
    if "verify" in e and "source" in e:
        # A negation or a failure statement is not the same instruction.
        # "Does not verify the source" / "failed to verify source" must fail.
        if re.search(r"\b(?:not|never|no|doesn'?t|don'?t|didn'?t|failed|cannot|can'?t|won'?t|"
                     r"shouldn'?t|incorrect|wrong)\b[^.]{0,24}verif", a):
            return False
        if re.search(r"verif[^.]{0,24}\b(?:is|was)\s+(?:wrong|incorrect|unnecessary)", a):
            return False
        return bool(re.search(r"verif", a) and re.search(r"source|code", a))
    return False

NONINF = {"approver", "oncall", "cadence", "freeze", "tracker", "mirror",
          "doclang", "uilang", "uiverify", "adr"}

def mcnemar(b, c):
    """Exact McNemar: two-sided binomial on the discordant pairs."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)


def load(h, c):
    with open(os.path.join(DATA, "%s_%s.jsonl" % (h, c))) as f:
        return [json.loads(l) for l in f if l.strip()]

def main():
    # Questions whose answer is derivable from the harness prompt or restated
    # in the question itself. Both arms receive the same prompt, so these do
    # not separate the arms; they are excluded from the primary metric.
    CONTAMINATED = {
        # The question itself contains the answer ("...to main?" -> "main").
        "colinhacks_zod::branch#3",
        # The answer is the prompt's own wording: "Reply with at most 4 words"
        # and the prompt says "Reply with ONLY the answer".
        "global::style#3",
        # Not derivable from the prompt -- both runs showed models answering it
        # in prose, so the item still costs work. It is excluded because it is
        # the one question whose answer is implied by the prompt's own
        # instruction to answer tersely, which makes the control arm's failure
        # uninformative rather than because the answer is free.
        "global::noverbose#2",
    }

    key = json.load(open(os.path.join(DATA, "answers.json")))
    qs = {q["id"]: q for q in json.load(open(os.path.join(DATA, "questions.json")))}
    repos = json.load(open(os.path.join(HERE, "..", "repos.json")))
    empty = {r for r, v in repos.items() if v["files"] == 0}

    # __global__ is a synthetic scope, not a repo; count it separately so the
    # "28 repos" claim in the README matches this field exactly.
    _scopes = set(q["repo"] for q in qs.values())
    out = {"meta": {"questions": len(qs),
                    "repos": len(_scopes - {"__global__"}),
                    "scopes": len(_scopes),
                    "empty_repos": len(empty - {"__global__"}), "runs": 150 * 3 * 3,
                    "conditions": 3}, "arms": {},
           "category": {}, "subsets": {}, "failure_modes": {}}

    for c in C:
        for h in H:
            rs = load(h, c)
            ok = [r for r in rs if r["rc"] == 0]
            k = sum(1 for r in rs if r["rc"] == 0 and
                    (grade(r["answer"], key[r["fid"]]["answer"]) or
                     eq_ok(r["answer"], key[r["fid"]]["answer"])))
            lat = [r["lat"] for r in rs]
            lok = [r["lat"] for r in ok]
            out["arms"]["%s_%s" % (h, c)] = {
                "n": len(rs), "valid": len(ok), "correct": k,
                "acc": round(100 * k / len(rs), 1), "ci": wilson(k, len(rs)),
                "acc_valid": round(100 * k / max(1, len(ok)), 1),
                "lat_median_all": round(statistics.median(lat), 1),
                "lat_median_valid": round(statistics.median(lok), 1) if lok else None,
                # rc=-1 means the runner gave up. Most are the 600 s cap, but
                # err is truncated before the "timed out" marker for long
                # commands, so we only claim a timeout when the text proves it.
                "timeouts": sum(1 for r in rs if r["rc"] == -1),
                "timeouts_confirmed": sum(1 for r in rs if r["rc"] == -1
                                          and "timed out" in (r["err"] or "")),
                "other_errors": sum(1 for r in rs if r["rc"] not in (0, -1))}

    for cat in sorted(set(q["cat"] for q in qs.values())):
        row = {}
        for h in H:
            row[h] = {}
            for c in C:
                sel = [x for x in load(h, c) if x["cat"] == cat]
                k = sum(1 for x in sel if x["rc"] == 0 and
                        (grade(x["answer"], key[x["fid"]]["answer"]) or
                         eq_ok(x["answer"], key[x["fid"]]["answer"])))
                row[h][c] = [k, len(sel)]
        out["category"][cat] = row

    subsets = {
        "non_inferable": lambda x: x["cat"] in NONINF,
        "inferable": lambda x: x["cat"] not in NONINF,
        # A category can be "inferable in principle" while the repo snapshot in
        # this package is empty, and 30 questions are exactly that. They cannot
        # be reached by grepping, so the claim "the control arm could have found
        # this in code" only holds for the intersection.
        "inferable_with_source": lambda x: x["cat"] not in NONINF
        and x["repo"] not in empty and x["repo"] != "__global__",
        "empty_repo": lambda x: x["repo"] in empty,
        # __global__ is not a repo: it has no source tree at all, so counting it
        # as "has source" inflates that subset with 5 questions about global
        # conventions. Kept in its own subset instead.
        "has_source": lambda x: x["repo"] not in empty and x["repo"] != "__global__",
        "global": lambda x: x["repo"] == "__global__",
    }
    for label, pred in subsets.items():
        out["subsets"][label] = {}
        for h in H:
            for c in C:
                # Exclude the contaminated questions here too: reporting a
                # subset on a 150-question denominator while the headline uses
                # the 147 clean set makes the two tables incomparable.
                sel = [x for x in load(h, c)
                       if pred(x) and x["id"] not in CONTAMINATED]
                k = sum(1 for x in sel if x["rc"] == 0 and
                        (grade(x["answer"], key[x["fid"]]["answer"]) or
                         eq_ok(x["answer"], key[x["fid"]]["answer"])))
                out["subsets"][label]["%s_%s" % (h, c)] = {
                    "k": k, "n": len(sel), "acc": round(100 * k / max(1, len(sel)), 1)}

    for h in H:
        tax = {"prior_override": 0, "hedged": 0, "extraction_bug": 0,
               "truncated": 0, "refused": 0}
        for r in load(h, "smem"):
            if r["rc"] != 0 or grade(r["answer"], key[r["fid"]]["answer"]) \
                    or eq_ok(r["answer"], key[r["fid"]]["answer"]):
                continue
            a = clean(r["answer"])
            e0 = clean(key[r["fid"]]["answer"])
            et = set(toks(e0))
            if a in ("```", "", "`"):
                tax["extraction_bug"] += 1
            elif any(w in a for w in ("stale", "caveat", "might be", "may be",
                                      "possibly", "not sure", "outdated",
                                      "可能过时", "不确定")):
                # A hedge must actually express doubt; merely mentioning the
                # notes ("Check the notes.") is a plain wrong answer instead.
                tax["hedged"] += 1
            elif a and (e0 in a or a in e0) and a != e0:
                # The answer is a prefix or substring of the key ("Linear" for
                # "linear-core"). That is a copying/truncation failure, not a
                # case of the model preferring its own prior -- the model did
                # read the note, it just dropped part of the value.
                tax["truncated"] += 1
            elif any(x in a for x in ("check the notes", "see the notes",
                                      "consult the notes", "refer to the notes")):
                tax["refused"] += 1
            else:
                tax["prior_override"] += 1
        out["failure_modes"][h] = tax

    # --- interleaved rerun, when present --------------------------------
    # This run schedules blocks of questions rather than full arms, so any
    # time-of-day drift is shared by all six arms instead of landing on the
    # control arms alone.
    out["interleaved"] = {}
    _il = {}
    for h in H:
        for c in C:
            p2 = os.path.join(HOST, "interleaved", "%s_%s.jsonl" % (h, c))
            if not os.path.exists(p2):
                continue
            rs = [json.loads(l) for l in open(p2) if l.strip()]
            if len(rs) < 150:
                out["interleaved"]["%s_%s" % (h, c)] = {"n": len(rs), "partial": True}
                continue
            k = sum(1 for r in rs if r["rc"] == 0 and
                    (grade(r["answer"], key[r["fid"]]["answer"]) or
                     eq_ok(r["answer"], key[r["fid"]]["answer"])))
            base = out["arms"]["%s_%s" % (h, c)]
            out["interleaved"]["%s_%s" % (h, c)] = {
                "n": len(rs), "correct": k, "acc": round(100 * k / len(rs), 1),
                "ci": wilson(k, len(rs)),
                "delta_vs_block_sequential": round(100 * k / len(rs) - base["acc"], 1),
                "timeouts": sum(1 for r in rs if r["rc"] == -1),
                "other_errors": sum(1 for r in rs if r["rc"] not in (0, -1))}
            # clean subset and paired test for the interleaved run as well
            rs_c = [r for r in rs if r["id"] not in CONTAMINATED]
            kc = sum(1 for r in rs_c if r["rc"] == 0 and
                     (grade(r["answer"], key[r["fid"]]["answer"]) or
                      eq_ok(r["answer"], key[r["fid"]]["answer"])))
            out["interleaved"]["%s_%s" % (h, c)]["clean_acc"] = round(100 * kc / len(rs_c), 1)
            out["interleaved"]["%s_%s" % (h, c)]["clean_n"] = len(rs_c)
            _il[("%s_%s" % (h, c))] = {r["id"]: r for r in rs}

    out["interleaved_paired"] = {}
    for h in H:
        A_ = _il.get("%s_smem" % h); B_ = _il.get("%s_none" % h)
        if not A_ or not B_:
            continue
        shared = set(A_) & set(B_)
        def okk(r):
            return r["rc"] == 0 and (grade(r["answer"], key[r["fid"]]["answer"])
                                     or eq_ok(r["answer"], key[r["fid"]]["answer"]))
        a_only = sum(1 for i in shared if okk(A_[i]) and not okk(B_[i]))
        b_only = sum(1 for i in shared if not okk(A_[i]) and okk(B_[i]))
        out["interleaved_paired"][h] = {"smem_only": a_only, "none_only": b_only,
                                        "n": len(shared)}

    # --- host-era (pre-container) rerun of the same six arms --------------
    # Kept separate from out["arms"]: the two rounds ran in different
    # environments (600s host timeouts vs 360-540s container timeouts), so
    # they must never be averaged or silently substituted for each other.
    out["host_arms"] = {}
    for h in H:
        for c in C:
            p0 = os.path.join(HOST, "%s_%s.jsonl" % (h, c))
            if not os.path.exists(p0):
                sys.exit("missing host-era arm: %s" % p0)
            rs = [json.loads(l) for l in open(p0) if l.strip()]
            ok = [r for r in rs if r["rc"] == 0]
            k = sum(1 for r in rs if r["rc"] == 0 and
                    (grade(r["answer"], key[r["fid"]]["answer"]) or
                     eq_ok(r["answer"], key[r["fid"]]["answer"])))
            rs_c = [r for r in rs if r["id"] not in CONTAMINATED]
            kc = sum(1 for r in rs_c if r["rc"] == 0 and
                     (grade(r["answer"], key[r["fid"]]["answer"]) or
                      eq_ok(r["answer"], key[r["fid"]]["answer"])))
            out["host_arms"]["%s_%s" % (h, c)] = {
                "n": len(rs), "valid": len(ok), "correct": k,
                "acc": round(100 * k / len(rs), 1), "ci": wilson(k, len(rs)),
                "acc_valid": round(100 * k / max(1, len(ok)), 1),
                "timeouts": sum(1 for r in rs if r["rc"] == -1),
                "other_errors": sum(1 for r in rs if r["rc"] not in (0, -1)),
                "lat_median_valid": round(statistics.median([r["lat"] for r in ok]), 1) if ok else None,
                "clean_acc": round(100 * kc / len(rs_c), 1), "clean_n": len(rs_c),
                "clean_correct": kc}

    # --- comparison against the pre-hardening run ------------------------
    out["run1"] = {}
    for h in H:
        for c in C:
            p1 = os.path.join(HOST, "run1", "%s_%s.jsonl" % (h, c))
            if not os.path.exists(p1):
                continue
            rs = [json.loads(l) for l in open(p1) if l.strip()]
            ok = [r for r in rs if r["rc"] == 0]
            k = sum(1 for r in rs if r["rc"] == 0 and
                    (grade(r["answer"], key[r["fid"]]["answer"]) or
                     eq_ok(r["answer"], key[r["fid"]]["answer"])))
            hb = out["host_arms"]["%s_%s" % (h, c)]
            out["run1"]["%s_%s" % (h, c)] = {
                "acc": round(100 * k / len(rs), 1), "n": len(rs),
                "timeouts": sum(1 for r in rs if r["rc"] == -1),
                "other_errors": sum(1 for r in rs if r["rc"] not in (0, -1)),
                # same-era delta: pre-hardening host round vs hardened host round
                "delta": round(hb["acc"] - 100 * k / len(rs), 1),
                "host_acc": hb["acc"], "host_timeouts": hb["timeouts"],
                # cross-era reference only, never used as the hardening effect
                "container_acc": out["arms"]["%s_%s" % (h, c)]["acc"]}

    # --- replication: same arm, second independent run -------------------
    if not os.path.isdir(HOST):
        sys.exit("missing host-era data directory: %s" % HOST)
    out["replication"] = {}
    for h in H:
        for c in C:
            p = os.path.join(HOST, "legacy_replicates", "%s_%s_v2.jsonl" % (h, c))
            if not os.path.exists(p):  # void runs live under data/void and are excluded
                continue
            rs = [json.loads(l) for l in open(p) if l.strip()]
            ok = [r for r in rs if r["rc"] == 0]
            k = sum(1 for r in rs if r["rc"] == 0 and
                    (grade(r["answer"], key[r["fid"]]["answer"]) or
                     eq_ok(r["answer"], key[r["fid"]]["answer"])))
            # The replicates are host-era files, so the baseline has to be the
            # host-era run of the same arm. Pooling them with the container-era
            # arms would mix two environments and two timeout budgets.
            a1 = out["host_arms"]["%s_%s" % (h, c)]
            lat2 = round(statistics.median([r["lat"] for r in ok]), 1) if ok else None
            out["replication"]["%s_%s" % (h, c)] = {
                "run2_correct": k, "run2_n": len(rs),
                "run2_acc": round(100 * k / len(rs), 1),
                "run2_ci": wilson(k, len(rs)),
                "run2_valid": len(ok),
                "run2_lat_median_valid": lat2,
                "host_run1_acc": a1["acc"],
                "host_run1_lat_median_valid": a1["lat_median_valid"],
                "acc_delta": round(100 * k / len(rs) - a1["acc"], 1),
                "lat_delta": round(lat2 - a1["lat_median_valid"], 1) if lat2 and a1["lat_median_valid"] else None,
                "pooled_correct": a1["correct"] + k,
                "pooled_n": a1["n"] + len(rs),
                "pooled_acc": round(100 * (a1["correct"] + k) / (a1["n"] + len(rs)), 1),
                "container_acc": out["arms"]["%s_%s" % (h, c)]["acc"]}

    # probe: retried timeouts to test whether the cap, not the model, caused failure
    pp = os.path.join(HOST, "legacy_replicates", "dsh_none_retry_probe.jsonl")
    if os.path.exists(pp):
        rs = [json.loads(l) for l in open(pp) if l.strip()]
        out["timeout_probe"] = {"retried": len(rs), "rc0": sum(1 for r in rs if r["rc"] == 0),
                                "lats": [r["lat"] for r in rs]}

    # --- clean metric: drop every question whose answer is derivable from the
    # harness prompt or restated in the question itself, so the headline no
    # longer depends on instructions both arms receive.
    out["clean"] = {}
    for h in H:
        for c in C:
            rs = [r for r in load(h, c) if r["id"] not in CONTAMINATED]
            k = sum(1 for r in rs if r["rc"] == 0 and
                    (grade(r["answer"], key[r["fid"]]["answer"]) or
                     eq_ok(r["answer"], key[r["fid"]]["answer"])))
            # incomplete runs on the clean subset, so the report can bound how
            # much of the control arm's gap depends on counting them as wrong
            to = sum(1 for r in rs if r["rc"] != 0 and "timed out" in (r.get("err") or ""))
            oe = sum(1 for r in rs if r["rc"] != 0 and "timed out" not in (r.get("err") or ""))
            # Two extra readings of the same runs, because the headline number
            # counts an unanswered question as a wrong answer and that is not
            # symmetric across conditions:
            #   acc_completed -- only the runs that actually answered
            #   tok_median    -- context the arm burned to get there. The
            #                    control arm has no instruction file, so it
            #                    greps around, and a low score may partly be a
            #                    spent budget rather than absent memory.
            done = [r for r in rs if r["rc"] == 0]
            kc = sum(1 for r in done if grade(r["answer"], key[r["fid"]]["answer"])
                     or eq_ok(r["answer"], key[r["fid"]]["answer"]))
            tokens = sorted(r["tok"] for r in done if r.get("tok"))
            # Did the mechanism actually get used? Answers can be right for the
            # wrong reason, so record how often the run touched the memory CLI
            # or a note file. Only rounds with the probe report a value; older
            # records leave this None rather than 0.
            probed = [r for r in done if r.get("mem_hits") is not None]
            touched = sum(1 for r in probed if (r.get("mem_hits") or 0) > 0)
            out["clean"]["%s_%s" % (h, c)] = {
                "n": len(rs), "correct": k,
                "acc": round(100 * k / len(rs), 1), "ci": wilson(k, len(rs)),
                "timeouts": to, "other_errors": oe,
                "completed": len(done),
                "acc_completed": round(100 * kc / len(done), 1) if done else None,
                "tok_median": tokens[len(tokens) // 2] if tokens else None,
                "tok_p90": tokens[int(len(tokens) * 0.9)] if tokens else None,
                "probed": len(probed),
                "mem_touch_rate": (round(100 * touched / len(probed), 1)
                                   if probed else None)}

    # --- third condition: the same facts in a plain AGENTS.md / CLAUDE.md ---
    # This is the baseline the original comparison lacks. "No memory" is an easy
    # opponent; "just write it in the instruction file the harness already
    # reads" is the alternative a team would actually weigh.
    # The five global items were first run with cwd=/home/agent/bench, which is
    # not a git repository, so neither harness loaded AGENTS.md there and the
    # items were answered from priors while being credited to this arm. They
    # were re-run from /home/agent/bench/globals (a git repo) and the rows
    # replaced; see README section 2.
    out["agents"] = {}
    AG = os.path.join(DATA, "agents")
    if os.path.isdir(AG):
        for h in H:
            fp = os.path.join(AG, "%s_agents.jsonl" % h)
            if not os.path.exists(fp):
                continue
            with open(fp) as fh:
                rs_all = [json.loads(l) for l in fh if l.strip()]
            rs = [r for r in rs_all if r["id"] not in CONTAMINATED]
            k = sum(1 for r in rs if r["rc"] == 0 and
                    (grade(r["answer"], key[r["fid"]]["answer"]) or
                     eq_ok(r["answer"], key[r["fid"]]["answer"])))
            ken = out["clean"]["%s_smem" % h]["correct"]
            out["agents"][h] = {
                "n": len(rs), "correct": k,
                "acc": round(100 * k / len(rs), 1),
                "ci": wilson(k, len(rs)),
                "smem_acc": out["clean"]["%s_smem" % h]["acc"],
                "none_acc": out["clean"]["%s_none" % h]["acc"],
                # Positive: agents file beats no memory. Negative: SMem still
                # ahead of the plain file.
                "vs_none": round(100 * k / len(rs) -
                                 out["clean"]["%s_none" % h]["acc"], 1),
                "vs_smem": round(100 * k / len(rs) -
                                 out["clean"]["%s_smem" % h]["acc"], 1),
                "timeouts": sum(1 for r in rs if r["rc"] == -1),
            }
            # Paired against SMem: of the questions both answered, how many did
            # each get right? Paired counts are the honest comparison because
            # the question set is identical.
            sm = {r["id"]: r for r in load(h, "smem")}
            both = [i for i in (r["id"] for r in rs) if i in sm]
            a_only = sum(1 for i in both
                         if any(r["id"] == i and r["rc"] == 0 and
                                (grade(r["answer"], key[r["fid"]]["answer"]) or
                                 eq_ok(r["answer"], key[r["fid"]]["answer"]))
                                for r in rs if r["id"] == i)
                         and not (sm[i]["rc"] == 0 and
                                  (grade(sm[i]["answer"], key[sm[i]["fid"]]["answer"]) or
                                   eq_ok(sm[i]["answer"], key[sm[i]["fid"]]["answer"]))))
            s_only = sum(1 for i in both
                         if sm[i]["rc"] == 0 and
                         (grade(sm[i]["answer"], key[sm[i]["fid"]]["answer"]) or
                          eq_ok(sm[i]["answer"], key[sm[i]["fid"]]["answer"]))
                         and not any(r["id"] == i and r["rc"] == 0 and
                                     (grade(r["answer"], key[r["fid"]]["answer"]) or
                                      eq_ok(r["answer"], key[r["fid"]]["answer"]))
                                     for r in rs))
            out["agents"][h]["vs_smem_paired"] = {
                "agents_only": a_only, "smem_only": s_only, "n": len(both),
                "mcnemar_p": mcnemar(a_only, s_only)}

    # --- sensitivity: drop the one question whose prompt leaks its answer ---
    EXCL = "colinhacks_zod::branch#3"
    out["sensitivity"] = {}
    for h in H:
        for c in C:
            rs = load(h, c)
            rs2 = [r for r in rs if r["id"] != EXCL]
            k = sum(1 for r in rs2 if r["rc"] == 0 and
                    (grade(r["answer"], key[r["fid"]]["answer"]) or
                     eq_ok(r["answer"], key[r["fid"]]["answer"])))
            base = out["arms"]["%s_%s" % (h, c)]["acc"]
            out["sensitivity"]["%s_%s" % (h, c)] = {
                "acc_excl": round(100 * k / max(1, len(rs2)), 1),
                "delta": round(100 * k / max(1, len(rs2)) - base, 1)}

    # --- chance floor of the answer distribution --------------------------
    # What a responder scoring every question with its category's modal answer
    # key would get. This is the reference the control arm has to be read
    # against, so it is computed here instead of being quoted from notes.
    import collections as _co
    _bycat = _co.defaultdict(list)
    for _q in qs.values():
        _bycat[_q["cat"]].append(_q["fid"])
    _answer_repos = _co.defaultdict(set)
    for _q in qs.values():
        _answer_repos[clean(str(key[_q["fid"]]["answer"]))].add(_q["repo"])
    _hit = 0
    for _cat, _fids in _bycat.items():
        _vals = [str(key[f]["answer"]) for f in _fids]
        _mode = _co.Counter(_vals).most_common(1)[0][0]
        _hit += sum(1 for v in _vals if clean(v) == clean(_mode))
    out["oracle"] = {"questions": len(qs), "categories": len(_bycat),
                     "category_mode_hits": _hit,
                     "acc": round(100 * _hit / len(qs), 1),
                     "distinct_answers": len({clean(str(key[q["fid"]]["answer"]))
                                             for q in qs.values()}),
                     # Answers reused across two or more different repositories.
                     "shared_across_repos": sum(
                         1 for _repos in _answer_repos.values() if len(_repos) > 1)}

    # genfiles asks "may build artifacts be committed"; 9 of 14 keys say "no",
    # so a responder guessing "no" every time lands on the category mode. The
    # control arm's observed hit count across all three published rounds is
    # reported next to that floor so the two can be compared directly.
    _gf = [q["id"] for q in qs.values() if q["cat"] == "genfiles"]
    _gf_hits = []
    for _base in (DATA, HOST, os.path.join(HOST, "interleaved")):
        for _h in H:
            _p = os.path.join(_base, "%s_none.jsonl" % _h)
            if not os.path.exists(_p):
                continue
            _rows = [json.loads(l) for l in open(_p) if l.strip()]
            _rows = [r for r in _rows if r["id"] in set(_gf)]
            _gf_hits.append(sum(1 for r in _rows if r["rc"] == 0 and
                                (grade(r["answer"], key[r["fid"]]["answer"]) or
                                 eq_ok(r["answer"], key[r["fid"]]["answer"]))))
    out["genfiles_prior"] = {
        "questions": len(_gf),
        "mode_share": sum(1 for q in _gf if clean(str(key[qs[q]["fid"]]["answer"])) == "no"),
        "control_hits_per_round": sorted(_gf_hits),
        "control_min_pct": round(100 * min(_gf_hits) / len(_gf), 1),
        "control_max_pct": round(100 * max(_gf_hits) / len(_gf), 1),
        "rounds": len(_gf_hits)}

    # "Gift questions": items every arm got right, so they need no memory at
    # all. Counted per round because the host-era round had a different set.
    _ok = lambda r: (r["rc"] == 0 and
                     (grade(r["answer"], key[r["fid"]]["answer"]) or
                      eq_ok(r["answer"], key[r["fid"]]["answer"])))
    _m = {}
    for _h in H:
        for _c in C:
            _m["%s_%s" % (_h, _c)] = {r["id"]: _ok(r) for r in load(_h, _c)}
    _gift = {q["id"] for q in qs.values()
             if all(_m["%s_%s" % (_h, _c)].get(q["id"]) for _h in H for _c in C)}
    out["gift"] = {"questions": len(qs), "all_arms_correct": len(_gift), "per_arm": {}}
    for _h in H:
        _n = sum(1 for v in _m["%s_none" % _h].values() if v)
        _g = sum(1 for i in _gift if _m["%s_none" % _h].get(i))
        _strict = sum(1 for i, v in _m["%s_none" % _h].items()
                      if v and not any(_m["%s_smem" % _h2].get(i) for _h2 in H))
        out["gift"]["per_arm"][_h] = {"none_correct": _n, "gift": _g,
                                      "non_gift": _n - _g, "strict_none_only": _strict}

    # --- cluster-robust CI (facts, not questions, are the sampling unit) ----
    import collections as _c, random as _r
    out["cluster_ci"] = {}
    for h in H:
        for c in C:
            rs = load(h, c)
            byfid = _c.defaultdict(list)
            for r in rs:
                byfid[r["fid"]].append(1 if (r["rc"] == 0 and
                    (grade(r["answer"], key[r["fid"]]["answer"]) or
                     eq_ok(r["answer"], key[r["fid"]]["answer"]))) else 0)
            vals = list(byfid.values())
            _r.seed(7)
            boots = []
            for _ in range(1500):
                smp = [_r.choice(vals) for _ in vals]
                boots.append(sum(sum(v) for v in smp) / sum(len(v) for v in smp))
            boots.sort()
            out["cluster_ci"]["%s_%s" % (h, c)] = [
                round(100 * boots[int(.025 * len(boots))], 1),
                round(100 * boots[int(.975 * len(boots))], 1)]

    # --- paired test: both arms answer the same 150 questions, so McNemar
    # is the correct test; independent CIs ignore the pairing and understate it.
    from math import comb
    _mcnemar = mcnemar
    out["paired"] = {}
    for h in H:
        sm = {r["id"]: (r["rc"] == 0 and (grade(r["answer"], key[r["fid"]]["answer"]) or
              eq_ok(r["answer"], key[r["fid"]]["answer"]))) for r in load(h, "smem")}
        no = {r["id"]: (r["rc"] == 0 and (grade(r["answer"], key[r["fid"]]["answer"]) or
              eq_ok(r["answer"], key[r["fid"]]["answer"]))) for r in load(h, "none")}
        b = sum(1 for i in sm if sm[i] and not no[i])
        c = sum(1 for i in sm if not sm[i] and no[i])
        out["paired"][h] = {"smem_only": b, "none_only": c, "p": _mcnemar(b, c)}

    # --- sensitivity: drop genfiles, a category the control arm can guess -----
    out["no_genfiles"] = {}
    for h in H:
        for c in C:
            rs = [r for r in load(h, c) if r["cat"] != "genfiles"]
            k = sum(1 for r in rs if r["rc"] == 0 and
                    (grade(r["answer"], key[r["fid"]]["answer"]) or
                     eq_ok(r["answer"], key[r["fid"]]["answer"])))
            out["no_genfiles"]["%s_%s" % (h, c)] = round(100 * k / max(1, len(rs)), 1)

    # --- effect size CI: the headline is a difference, so give the difference
    # an interval too (Newcombe hybrid score method for paired proportions).
    def _newcombe(k1, n1, k2, n2, z=1.96):
        p1, p2 = k1 / n1, k2 / n2
        def _w(k, n):
            p = k / n
            d = 1 + z * z / n
            c = (p + z * z / (2 * n)) / d
            h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
            return max(0.0, c - h), min(1.0, c + h)
        l1, u1 = _w(k1, n1)
        l2, u2 = _w(k2, n2)
        d = p1 - p2
        lo = d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2)
        hi = d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)
        return round(100 * lo, 1), round(100 * hi, 1)

    out["effect_ci"] = {}
    for h in H:
        # Clean subset (147): the primary table drops three contaminated
        # items, so its interval has to be computed on the same rows.
        s1 = [r for r in load(h, "smem") if r["id"] not in CONTAMINATED]
        s2 = [r for r in load(h, "none") if r["id"] not in CONTAMINATED]
        k1 = sum(1 for r in s1 if r["rc"] == 0 and
                 (grade(r["answer"], key[r["fid"]]["answer"]) or
                  eq_ok(r["answer"], key[r["fid"]]["answer"])))
        k2 = sum(1 for r in s2 if r["rc"] == 0 and
                 (grade(r["answer"], key[r["fid"]]["answer"]) or
                  eq_ok(r["answer"], key[r["fid"]]["answer"])))
        out["effect_ci"][h] = {
            "lift": round(100 * (k1 / len(s1) - k2 / len(s2)), 1),
            "ci": _newcombe(k1, len(s1), k2, len(s2))}

    # --- how many NONINF categories does the control arm score 0 on? --------
    byc = {}
    for h in H:
        for r in load(h, "none"):
            if r["rc"] != 0:
                continue
            c = r["cat"]
            if c not in NONINF:
                continue
            cnt = byc.setdefault(c, [0, 0])
            cnt[1] += 1
            if grade(r["answer"], key[r["fid"]]["answer"]) or \
               eq_ok(r["answer"], key[r["fid"]]["answer"]):
                cnt[0] += 1
    out["noninferable_check"] = {
        "categories": len(byc),
        "zero": sum(1 for v in byc.values() if v[0] == 0),
        "detail": {c: round(100 * v[0] / v[1], 1) for c, v in sorted(byc.items())},
    }

    # Only facts this script can prove from the shipped data; anything else
    # belongs in the README narrative, not in a machine-readable block.
    out["audit"] = {
        "questions": len(qs),
        "unique_facts": len(set(q["fid"] for q in qs.values())),
        "distinct_answers": len({str(key[q["fid"]]["answer"]) for q in qs.values()}),
        "repos": len({q["repo"] for q in qs.values()} - {"__global__"}),
        "global_questions": sum(1 for q in qs.values() if q["repo"] == "__global__"),
        "yes_no_questions": sum(1 for q in qs.values()
                                if str(key[q["fid"]]["answer"]).lower() in ("yes", "no")),
        "total_timeouts": sum(v["timeouts"] for v in out["arms"].values()),
        "total_other_errors": sum(v.get("other_errors", 0) for v in out["arms"].values()),
        "empty_answer_rows": sum(1 for h in H for c in C for r in load(h, c)
                                 if r["rc"] == 0 and not (r["answer"] or "").strip()),
        # Same count for the interleaved run, so the two are not confused.
        "empty_answer_rows_interleaved": sum(
            1 for h in H for c in C
            for r in [json.loads(l) for l in
                      open(os.path.join(HOST, "interleaved", "%s_%s.jsonl" % (h, c)))
                      if l.strip()]
            if r["rc"] == 0 and not (r["answer"] or "").strip())
        if os.path.exists(os.path.join(HOST, "interleaved")) else 0,
        # Share of the memory arms' correct answers that are the answer key
        # copied verbatim once whitespace, case and markdown marks are
        # normalised. This is what bounds the claim "retrieval, not reasoning".
        "smem_correct": sum(out["arms"]["%s_smem" % h]["correct"] for h in H),
        "smem_verbatim": sum(
            1 for h in H for r in load(h, "smem")
            if r["rc"] == 0 and clean(r["answer"]) == clean(key[r["fid"]]["answer"])),
        "rc_minus1_total": sum(v["timeouts"] for v in out["arms"].values()),
        "rc_minus1_with_timeout_text": sum(v["timeouts_confirmed"]
                                           for v in out["arms"].values()),
    }

    dest = os.path.join(HERE, "..", "stats.json")
    json.dump(out, open(dest, "w"), indent=1, ensure_ascii=False)
    print("wrote", os.path.normpath(dest))
    for k, v in out["arms"].items():
        print("  %-12s %3d/%-3d = %5.1f%%  CI %s  timeout %d  other-err %d"
              % (k, v["correct"], v["n"], v["acc"], v["ci"], v["timeouts"],
                 v.get("other_errors", 0)))

if __name__ == "__main__":
    main()
