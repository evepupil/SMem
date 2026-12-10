# Round 2 — Reproducibility & Practical Value Review

Reviewer: independent replication reviewer. Package: `smem-eval/` (README, `code/`, `corpus/`, `data/`).
Method: read every file named in the brief, then re-ran the full analysis in a clean scratch copy
(`/tmp/reprocheck/pkg`) with the system Python 3 (3.14.7, and again under 3.11.12) using only the
standard library. No file in the original package was modified except this report.

---

## Review snapshot (important)

The package was **being edited while I reviewed it**. My first scratch copy was taken at 09:33;
`code/analyze.py`, `grade_v5.py`, `run_v5.py`, `ingest_run.sh`, `code/guard/iso-run.v2.sh`,
`data/MANIFEST.sha256` and `README.md` all changed between 09:43 and 10:36 (mtimes). Everything below
was **re-verified against the live tree at ~10:36** (second scratch copy `/tmp/reprocheck2/pkg`):

* `python3 code/analyze.py` still prints exactly `92.7 / 99.3 / 98.0` vs `8.7 / 11.3 / 9.3`,
  and `stats.json` / `report.html` still regenerate **byte-identically**
  (`54e5265b…0efa1f15` / `d028d295…2b2b18bd`).
* `shasum -a 256 -c data/MANIFEST.sha256` passed 46/46 at 10:45 and `corpus/MANIFEST.sha256`
  passed 427/427 (see the 10:50 drift below).
  (At 10:24 the data manifest was temporarily stale for 5 code files; it was regenerated at 10:32.
  This is a warning, not a defect: run `ingest_run.sh`-style manifest regeneration after every edit.)
* At ~10:45 I took a third copy (`/tmp/reprocheck3/pkg`) after `analyze.py` grew again
  (22,970 bytes): still exit 0, same six lines, same two SHA-256 hashes.
* At ~10:50 a fourth copy (`/tmp/reprocheck4/pkg`) with `analyze.py` at 23,428 bytes: still exit 0,
  identical six lines, `report.html` byte-identical (`d028d295…`), but `stats.json` moved to
  `353f8bbf…` — I diffed the two JSON files and the **only** change is one added audit field
  (`audit.empty_answer_rows_interleaved`). No reported number moved. So "regenerates byte-identically"
  holds for a fixed revision, not across revisions — worth saying explicitly in the README, because
  the manifest checksum currently makes a reviewer think their run diverged.
* **Manifest/analysis drift, caught live:** between 10:43 and 10:52
  `shasum -c data/MANIFEST.sha256` reported `code/analyze.py: FAILED`, because `analyze.py` was
  edited after the manifest was regenerated. Anyone running README §8's verification command in that
  window saw a failure. It is clean again at 10:52 (46/46 OK, `stats.json` 14,547 bytes).
  My 10:50 regeneration hash `353f8bbf…ec1e63` now matches the shipped `stats.json` **exactly**, so
  the analyzer and the shipped aggregate are in sync at the time of writing. Recommendation: make the
  manifest the last step of any edit, ideally in `ingest_run.sh`, so reviewers never see this.
* Everything below is therefore a statement about the tree **as of 10:52**. The blocking items 1–5
  reproduce unchanged; item 6's prose defects are the state at that timestamp (two were fixed
  mid-review, five remained).

One live change matters for what follows: **`code/grade_v5.py` was rewritten (4,489 → 1,387 bytes) to
re-export `code/analyze.py` instead of implementing a second grader.** That removes the drift risk, but
it also means the package no longer contains two independent implementations — see G6 and item 7.

---

## Verdict

**The statistics are genuinely reproducible; the experiment is not.** Every headline number
recomputes exactly from the shipped jsonl (identical `stats.json`/`report.html` for a given revision,
identical six-line summary on every revision I tested, 09:33 → 10:50), but a third party cannot run
a single memory-arm cell: the artifact under test (`smem`), the 28 repo snapshots, `cfg/`,
`run_v6.py` and the audit evidence are absent and unobtainable from the package.

| Layer | Score | One-line justification |
|---|---|---|
| **Statistical reproducibility** | **90 / 100** | `stats.json` and `report.html` regenerate byte-identically from the shipped jsonl; but the 150/1020 sample, the §4.1 audit table / 372 sealed transcripts, and the §6.2 "common-sense" split cannot be recomputed, and three README p-values disagree with the shipped analyzer. |
| **Data reproducibility** | **76 / 100** | All 6 arms × 150 rows, the interleaved rerun, run1, legacy replicates, void runs, `questions.json`, `answers.json`, and 428 corpus files (427 checksummed) ship and both MANIFESTs verify; but the repo snapshots, harness configs and audit transcripts are missing. |
| **Execution reproducibility** | **28 / 100** | Scripts are present and readable, but the runner cannot execute: `smem` binary missing, no repo commit SHAs, `cfg/` missing, `run_v6.py` (the script that produced the interleaved data) missing, and the documented CLI invocation errors out. |

Not "not reproducible" — reproducible as a *statistical artifact*, not as an *experiment*.

---

## Blocking items

1. **The independent variable's engine is not shipped.** The benchmark tests `smem`, and no
   `smem` binary, source, version, or install URL appears anywhere in the package.
   `corpus/README.md` instructs the reader to load the corpus with `smem index`, which fails
   immediately. This alone makes the execution layer unreproducible.
2. **`run_v6.py` does not exist.** `interleave_chain.sh` launches `$BENCH/run_v6.py` — the
   script that produced `data/interleaved/`, i.e. half the headline evidence (the interleaved
   rerun). Only `run_v5.py` ships.
3. **The only documented runner invocation is invalid.**
   `python3 code/run_v5.py --cell claude_smem --ids questions.txt` (README line 388, now 389) exits 2:
   the real CLI is `--h {claude,codex,dsh} --cond {smem,none} [--ids-file] [--out]`.
   There is no `--cell`, no `--ids`, and `questions.txt` does not exist.
4. **Repo snapshots are unrecoverable.** `repos.json` gives a GitHub URL and a 16-hex file-tree
   digest but **no commit SHA**, so even `git clone` cannot reproduce the evaluated tree; the
   digest cannot be resolved to a revision.
5. **Harness configs are missing.** `phase_sub.sh` / `phase3.sh` copy
   `cfg/claude_{smem,none}.json`, `cfg/codex_{smem,none}.toml`, `cfg/claude-code-config/`, and
   `.dsh/profiles` — none of which ship. Those files decide model wiring, sandbox and MCP
   behaviour, so the arms' *conditions* are unspecified.

6. **The shipped prose still contradicts the shipped data in five places** (as of 10:45; two of my
   earlier findings were fixed *while* I was writing this — "34→36 shared answers" and the corpus
   count, though only in `corpus/README.md`, not in `README.md`):
   - README §2 McNemar p-values `9.4e-38 / 3.7e-40 / 7.3e-40` ≠ shipped `stats.json`
     `2.35e-38 / 1.24e-38 / 1.84e-40` ≠ `report.html`'s `2.4e-38 / 1.2e-38 / 1.8e-40` (G10).
   - `corpus/README.md`'s worked example says "Carol Diaz"; the shipped note and `answers.json` say
     **"David Kim"** (G7a).
   - File count: `README.md` line 349 still says 426; `corpus/README.md` now correctly says 428 (G7b).
   - `corpus/README.md` still claims "一题一条事实" (one fact per note); the corpus has 341 notes but
     only 128 queried facts — 213 notes are never asked (G7c).
   - README §2 "72→56" is 65 timeouts + 7 vendor errors, not 72 timeouts (G11); §4.1's
     "两套判分实现" row describes two implementations where the live tree imports one (G18).

**PR suitability: not as-is — request changes.** Items 1–5 are reproducibility blockers (cheap to
fix: publish `smem`, `run_v6.py`, `cfg/`, commit SHAs, and fix one CLI line). Item 6 is a set of
factual errors in the prose that a reviewer will hit within ten minutes of running the documented
command, and they undermine an otherwise unusually honest package. None of them changes the
scientific conclusion; all of them change whether a reader trusts it.

---

## Reproducibility gaps

### G1 — `smem` binary absent and unreferenced — **Critical**
- **Evidence:** `command -v smem` → not found; the literal instructions in `corpus/README.md`
  lines 69–76 fail with `bash: smem: command not found`. `grep -rn 'github.com'` over
  `README.md`, `corpus/README.md`, `code/guard/README.md` returns nothing. `code/guard/wrap.sh.txt`
  execs `/home/memstore/smem-bin`, a path that exists only on the eval machine.
- **Impact:** no memory arm can be built or run; the corpus cannot be indexed into a store.
- **Fix:** publish the `smem` release/source, its version, and a `smem --version`-pinned install
  step; or state explicitly that the memory engine is proprietary and the execution layer is
  therefore permanently out of scope (and say so in §8, not only in §7).

### G2 — `run_v6.py` missing while the interleaved data depends on it — **Critical**
- **Evidence:** `code/interleave_chain.sh` line 94: `timeout 7200 python3 "$BENCH/run_v6.py" --h "$h" ...`.
  No `run_v6.py` in `code/`; `README.md` §8 lists only `run_v5.py`. `data/interleaved/` (6 × 150 rows)
  is presented in README §2 as the drift-controlled replication.
- **Fix:** ship `run_v6.py` (or add it to the archive), or state that `run_v5.py` is the same code
  renamed, with a diff.

### G3 — Documented runner CLI does not exist — **High**
- **Evidence:** `README.md` line 388 (389 as of 10:50) documents `--cell claude_smem --ids questions.txt`; running it
  gives `run_v5.py: error: the following arguments are required: --h, --cond` (exit 2). `--help`
  shows `--h`, `--cond`, `--n`, `--idx`, `--out`, `--ids-file`, `--timeout`.
- **Impact:** the one concrete "how to rerun" command a reader will paste fails. This is the most
  visible execution-layer break because it is *inside the reproduction section*.
- **Fix:** change the example to
  `python3 code/run_v5.py --h claude --cond smem --ids-file questions.txt --out /tmp/out.jsonl`
  and ship or generate `questions.txt` (newline-separated `id`s from `questions.json`).

### G4 — No repo commit SHAs — **High**
- **Evidence:** `repos.json` entries look like
  `{"files": 2070, "bytes": 11282025, "digest": "ea529236d71b650a", "url": "https://github.com/date-fns/date-fns.git"}`.
  `digest` is 16 hex chars (a content-hash prefix), not a git SHA. No `ref`/`commit`/`sha` field.
- **Impact:** 9 of 28 repos have real source; for those the evaluated tree cannot be rebuilt.
- **Fix:** add `commit` (40-hex SHA) and `ref` per repo; also state how the 19 "empty snapshots"
  were produced (empty dirs? `git init` with no files? `files: 0` suggests empty dirs).

### G5 — Harness configs (`cfg/`) absent — **High**
- **Evidence:** `code/phase_sub.sh` lines 74–79 copy `cfg/claude_${c}.json`,
  `cfg/codex_${c}.toml`, `cfg/claude-code-config/`, `.dsh/profiles`; `run_v5.py` line 12 sets
  `CFG=BASE+'/cfg'` and line 9 defaults `SMEM_EVAL_PATCH` to a dsh `cordis.patch.yml`.
  None of these files ship.
- **Impact:** model endpoint mapping, sandbox flags, MCP servers, and per-arm credential wiring are
  unknowable; "same model, two conditions" is asserted but not auditable.
- **Fix:** ship redacted configs (endpoint host blanked, keys removed) plus a diff of
  `claude_smem.json` vs `claude_none.json` proving the arms differ only in the memory path.

### G6 — Audit layer is asserted, not shipped — **High**
- **Evidence:** README §4.1 claims 2,835-line grader comparison, 103 injected negatives, 600 template
  probes, and **372 sealed transcripts with matching sha256**. No transcript, audit log, proxy log,
  or `chain_interleaved.log` ships (`find . -name '*audit*' -o -name '*.log'` → nothing).
  README §8 nevertheless rates the audit layer "可复核" (re-verifiable) because the *scripts* ship.
- **Impact:** the package's strongest claim — "we can prove there was no leakage" — is exactly the
  claim a reader cannot check. Scripts prove *what could be run*, not *what was run*.
- **Fix:** either ship the 372 sha256 manifest (hashes + sizes only; no transcript bodies needed) and
  the leakscan outputs per phase, or downgrade §8's audit row to "方法已公开，执行证据未公开".

### G7 — Corpus documentation does not match the shipped corpus — **Medium**
Three separate defects in the file whose only purpose is auditability:
- **Worked example is wrong.** `corpus/README.md` lines 53–65 say the lodash note contains
  "Carol Diaz" and that the answer key is `Carol Diaz`. The shipped note says
  **"David Kim"**, and `answers.json['lodash_lodash::approver']` is `David Kim`; Carol Diaz belongs
  to `ai_nanoid` and `vercel_next.js`. The single example a reader will check is false.
- **File count is inconsistent.** `corpus/README.md` now says 428 (correct: `370 .md` +
  29 `.smem.lock` + 26 `.git` internals + config + README + MANIFEST, i.e. 341 notes + 29 indexes;
  `corpus/MANIFEST.sha256` lists 427), but `README.md` line 349 still says **426**.
- **"One note per question / no distractors" is wrong.** Corpus has **12 notes per repo** (341 notes)
  while only **128** fids are ever queried (~4.4 per repo); **213 shipped notes are never asked**.
  So there *are* ~7 distractor notes per repo, and the "O(1), no distractors" self-criticism
  understates the task. (It cuts in the benchmark's favour, but the doc is still inaccurate.)
- **Fix:** fix the example to `David Kim`, recount files, and rewrite the "no distractors" sentence
  to "12 candidate notes per repo, one matching the question topic".

### G8 — Unreproducible "common-sense" analysis (§6.2) — **Medium**
- **Evidence:** README §6.2 claims "answer key = common sense → control 35/38 all correct;
  answer key ≠ common sense → 0/55 all wrong". No file annotates which answers are "common sense":
  `grep -rln '常识|common.sense|prior' data/*.json repos.json` → nothing. 38 + 55 = 93 ≠ 150, so
  even the denominator is unexplained.
- **Impact:** this is the README's central argument that the 9% baseline measures "prior conflict",
  and it is the one number a skeptical reader most wants to check.
- **Fix:** ship a `data/prior_labels.json` (`fid -> {key, common_sense: bool, rationale}`) and a
  small script that prints the 35/38 and 0/55 crosstab.

### G9 — Sampling is not reproducible — **Medium**
- **Evidence:** README §1 says 150 questions were stratified-sampled from a 1,020-question bank;
  §7 item 10 admits "抽样无随机种子". The 1,020 bank and the sampling script are not shipped.
- **Impact:** the exact question set is frozen and scores reproduce, but the *sampling distribution*
  (and hence any inference from 150 to the bank) is unverifiable; a different seed could plausibly
  yield a different control baseline.
- **Fix:** ship the 1,020-item bank + `sample.py --seed`, or delete the "1020 题库分层抽样" claim and
  say "a hand-curated 150-question set".

### G10 — README p-values disagree with the shipped data — **Medium**
- **Evidence:** README §2 paired table prints McNemar p = `9.4e-38 / 3.7e-40 / 7.3e-40`. The shipped
  `stats.json` (computed by the shipped `analyze.py`) has `2.35e-38 / 1.24e-38 / 1.84e-40`, and
  `report.html` prints `2.4e-38 / 1.2e-38 / 1.8e-40`. I re-derived the exact binomial values by hand
  (`2·Σ_{i≤min(b,c)} C(n,i)/2^n`): they match `stats.json`, not the README.
- **Impact:** a reader who runs the documented command gets different p-values than the README — the
  fastest way to lose trust in an otherwise clean package. The direction of the finding is unchanged.
- **Fix:** regenerate the README table from `stats.json`; add a CI check that greps README numbers
  against `stats.json` (you already have `gen_report.py` reading `stats.json`; make README do the same).

### G11 — Timeout counts mislabelled in §2 — **Low**
- **Evidence:** README line 64 says control timeouts went `23→54、0→29、72→56`. The 72 is the count of
  **all non-zero rc**, not timeouts: `stats.json` gives `dsh_none.timeouts = 65` plus
  `other_errors = 7` (vendor `rc=1`) = 72. `compare_runs.py` counts `rc != 0` and prints "72".
- **Fix:** write "65 timeouts + 7 vendor errors → 56 timeouts", or relabel the column "未完成".

### G12 — Small numeric drift in "shared answers" — **Low**
- **Evidence:** README §4.4 item 4 and §7 item 5 said 56 distinct answer values, "34 shared across
  repos". Recomputed from shipped data: 56 distinct (✓), **36** shared across ≥2 repos (✗).
  **Fixed during this review** (README now says 36 at lines 257 and 334) — recorded here because it
  shows the prose is edited by hand and drifts from `stats.json`; a generated README table would
  prevent the class of error.
- **Fix (still recommended):** emit the §2/§4.4 numeric tables from `stats.json` rather than by hand.

### G13 — MANIFEST doesn't cover the artifacts that carry the claims — **Low**
- **Evidence:** `data/MANIFEST.sha256` has 46 entries; it was extended mid-review to cover
  `code/guard/README.md`, but it still omits `gen_report.py`, `stats.json`, `report.html` and
  `README.md`. So the shipped `report.html` has no checksum tying it to `stats.json`/`gen_report.py`.
- **Impact:** low, because I regenerated both and got identical SHA-256 — but that was my check, not
  the package's guarantee.
- **Fix:** add `gen_report.py`, `stats.json`, `report.html` to the manifest (as `ingest_run.sh`
  almost does), and document the manifest's exact scope.

### G14 — §8 listing omits files a reader needs — **Low**
- **Evidence:** §8's tree omits `gen_report.py` (the only way to rebuild `report.html`),
  `data/interleaved/`, `review/`, and the `__pycache__` actually present. Conversely
  `data/void/README.md` and `code/guard/README.md` exist but are unlisted.
- **Fix:** list every top-level artifact; drop `code/__pycache__` from the distribution.

### G15 — Python / OS requirements unstated — **Low**
- **Evidence:** `analyze.py` and `compare_runs.py` need `math.comb` (Python ≥ 3.8). The package ships
  `code/__pycache__/*.cpython-314.pyc`, implying 3.14, but README §9 documents no Python version.
  I ran it on 3.14.7 and 3.11.12 — identical output — so the real floor is 3.8, not stated.
- **Fix:** add "Python ≥ 3.8, stdlib only (verified 3.11 and 3.14)" to §9.

### G16 — Corpus ships a `.git` directory — **Low**
- **Evidence:** `corpus/global/.git/` (26 files) is included and checksummed by `corpus/MANIFEST.sha256`.
  It is an uncommitted index (`git log` → "does not have any commits yet"), so it leaks nothing, but
  it is packaging noise inside the independent variable and inflates the "file count".
- **Fix:** drop `corpus/global/.git/` (and `.smem.lock` stubs) from the distribution, or document them
  as intentional store metadata.

---

### G17 — `report.html`'s reproduction section points at a script that cannot run — **Medium**
- **Evidence:** the shipped `report.html` "复现" block lists
  `run_v5.py / grade_v5.py / phase3.sh / mkstats.py（统计生成）`. `mkstats.py` hardcodes
  `$HOME/bench/grade_v5.py`, `/root/bench-secret/ANSWERS_SECRET.json`,
  `/home/agent/bench/questions.json`, `/home/agent/bench/thin` and writes to
  `$HOME/smem-eval-data/stats.json`; it is not the script that produced the shipped
  `stats.json` (that was `analyze.py`). The list omits `analyze.py` and `gen_report.py` entirely,
  and `phase3.sh` is explicitly archived/un-hardened.
- **Impact:** a reader who follows the *report* (not the README) is sent to the one script in `code/`
  that is guaranteed not to run off the eval machine.
- **Fix:** regenerate `report.html` with a reproduction section that names `analyze.py` and
  `gen_report.py`, and mark `mkstats.py`/`phase3.sh` as eval-machine archive.

### G18 — §4.1's "two grader implementations agree" row is now obsolete — **Medium**
- **Evidence:** README §4.1 still reads "两套判分实现一致性 | 生产版与公开复算版逐条比对 2835 行 | 零分歧",
  but live `code/grade_v5.py` line 3 says it "deliberately does NOT implement its own matching rules"
  and line 14 does `import analyze as _impl`. There is one implementation, so the row describes a
  comparison whose subject no longer exists; the current evidence is `--selftest` over 5 hand-written
  cases.
- **Fix:** replace the row with "单一实现，`grade_v5.py` 复用 `analyze.py`；`--selftest` 5 例通过",
  and keep the historical 0/2,835 result as history, not as current evidence.

## What I verified works

All of the following were run in `/tmp/reprocheck/pkg` (a copy with `stats.json`, `report.html`,
and `code/__pycache__` deleted), not in the original package.

1. **Manifests verify on a quiescent tree.** `shasum -a 256 -c data/MANIFEST.sha256` → 46/46 OK
   (at 10:45; it fails on `code/analyze.py` again at 10:50 because the file was edited after the
   manifest was rebuilt — see the snapshot note); `corpus/MANIFEST.sha256` → 427/427 OK.
2. **`python3 code/analyze.py` → exit 0**, writes `stats.json`, prints exactly the README's headline:
   ```
   claude_smem  139/150 =  92.7%  CI [87.3, 95.9]  timeout 0  other-err 0
   codex_smem   149/150 =  99.3%  CI [96.3, 99.9]  timeout 0  other-err 0
   dsh_smem     147/150 =  98.0%  CI [94.3, 99.3]  timeout 0  other-err 0
   claude_none   13/150 =   8.7%  CI [ 5.1, 14.3]  timeout 23 other-err 0
   codex_none    17/150 =  11.3%  CI [ 7.2, 17.4]  timeout 0  other-err 0
   dsh_none      14/150 =   9.3%  CI [ 5.6, 15.1]  timeout 65 other-err 7
   ```
3. **Bit-for-bit reproduction, confirmed against the final shipped artifacts.** Regenerated
   `stats.json` and `report.html` are byte-identical to the shipped ones — at 09:33/10:36
   `54e5265b…0efa1f15` / `d028d295…2b2b18bd`; at 10:50 `353f8bbf…ec1e63` and `d028d295…`, and that
   10:50 `stats.json` hash **still matches the tree as of 10:52**. The only cross-revision delta was
   one added audit field (`audit.empty_answer_rows_interleaved`); no reported number moved.
   Regeneration is deterministic (bootstrap seed fixed to 7).
4. **`python3 gen_report.py` → exit 0**, writes a 37,037-byte `report.html` with **zero** external
   references (`grep -oE 'https?://'` → 0) — genuinely self-contained.
5. **Runs with no site-packages and on older Pythons.** `python3 -S code/analyze.py` and
   `python3 -S gen_report.py` both succeed; Python 3.11.12 produces the same six-line output (and the
   same `stats.json` hash as 3.14.7 on the same revision); `analyze.py`
   works from any CWD (it resolves `../data` from `__file__`). `gen_report.py` must be run from the
   package root (it opens the relative path `stats.json`) — README's "在包根执行" covers that.
6. **Only stdlib is used by the analysis path.** Imports in `analyze.py`/`gen_report.py` are
   `json, math, os, statistics, re, random, collections, html` — nothing to install. (PyYAML appears
   only inside `run_v5.py`'s dsh branch, i.e. execution layer only.)
7. **Grader equivalence was real and is now structural.** At my 09:33 snapshot the two *separate*
   implementations (`analyze.py` vs `grade_v5.py`) graded **all 3,735 shipped rows** with
   **0 disagreements** — a stronger check than the README's claimed 2,835 lines. In the live tree
   `grade_v5.py` re-exports `analyze.py` (one implementation), and `python3 code/grade_v5.py --selftest`
   passes 5/5. So consistency is now guaranteed by construction rather than demonstrated.
8. **Corpus is internally consistent with the key.** All 67 distinct answer values appear in the
   corpus except `yes` and `verify source first` (both are generic words, so this is expected, not a
   leak). Every project has 12 notes; every queried fid has a matching note.
9. **The "all memory-arm hits are verbatim copies" claim is *nearly* true.** Of 435 graded-correct
   memory-arm answers, 430 contain the key verbatim; the 5 exceptions are the `uiverify` paraphrase
   ("Verify the source." accepted by the shipped `eq_ok` rule). So the README's "全部是逐字副本"
   should be "435 条中 430 条逐字，5 条由等义规则接受".
10. **`compare_runs.py` works as documented** (`python3 code/compare_runs.py data/ data/interleaved/`)
    and reproduces §2's interleaved deltas: `-1.3 / +1.3 / -1.3 / +0.0 / -2.7 / +0.7`.
11. **`code/guard/leakscan.py` is functional.** Positive control: a file containing `Carol Diaz` and
    `status-deck` is caught (`answer_hits` populated, `clean: false`, exit 1); a benign file passes.
    So the scanner described in §4.3d genuinely does what it says.
12. **`report.html` is self-contained and matches `stats.json`** (paired table 2.4e-38 / 1.2e-38 / 1.8e-40,
    i.e. the analyzer's values).

---

## Practical value

### What the benchmark actually measures

It measures **"can an agent read one note and copy one string out of it"** — a closed-book,
single-hop lookup with a verbatim answer, in a store whose notes are *authored from the answer key*.

- The corpus is manufactured from the answer key (`corpus/README.md` line 41 says so outright), so
  recall is O(1): the question names the topic ("Who approves production releases?"), the note is
  named `project_release_approver.md`, and its body is the answer sentence.
- The notes are always correct, never stale, never contradicted by the repo (README §6.3, §6.4).
- Answers are deliberately anti-prior (flask uses `go test`, React uses `pytest`), so the control
  arm's 9% mostly measures *"how often do you correctly ignore your training data"* — not "how bad
  is an agent without memory". The README proves this itself: full-answer mode-guessing scores
  **43.3%** (I reproduced that exactly: sum of per-category mode counts = 65/150), far above 9%.
- It does **not** measure instruction following. The two questions that touch output format
  (`global::style#3`, `global::noverbose#2`) are precisely the two contaminated ones the README
  removes from the primary metric (n=147), because their answers are derivable from the prompt.
  After that removal, the benchmark has **zero** questions about compliance — every remaining
  question is a fact lookup.
- It does **not** measure cross-tool memory sharing, despite the package title and repo name
  ("跨工具共享同一份项目记忆"). README §7 item 9 admits this: "「跨工具共享同一份记忆」未被单独对照".
  Three harnesses are tested *separately*, each against the same notes — that is "same memory
  available to three tools", not "one memory shared/written by multiple tools".

So: **it is a plumbing/integration test for the read path, dressed as an efficacy benchmark.**
The README is unusually honest about this (headline disclaimer line 7, §6 in full, §6.4's admission
that the benchmark *rewards obeying wrong notes*). That honesty is the package's best feature — and
it is also the reason the "+85pp" cannot be used to sell anything.

### Does the README say so plainly? Mostly yes.

- Line 7: "**这不是对真实工程正确率的估计**" — unambiguous.
- §6.1–6.4: explicit about verbatim copying, anti-prior design, the untested things, and the
  "rewarding blind obedience" problem.
- §7: a limitations table that separates "effect on current data" from "fixed for next round" —
  best practice, rarely seen.

Two places where the plainness slips: (a) §8's "统计层 **完全可复现**，无需外部依赖" is true for the
statistics but sits three rows above "执行层 部分可复现", and the word "部分" is generous given that
you cannot start a single cell; (b) the corpus README's "检索是 O(1)…没有干扰项" understates the
actual store (12 notes/repo, 7 of them never queried).

### As a developer deciding whether to adopt SMem

**Conclusion: do not adopt yet — the report is evidence that SMem's read path works, not that SMem
improves engineering outcomes.**

What this package *does* establish, and does so credibly:
- An agent, given a note store and a one-line pointer to it, will consult the store and reproduce
  the note's content: of 450 memory-arm items, 435 were graded correct and **430 of those 435 contain
  the key string verbatim** (5 are `uiverify` paraphrases accepted by the equivalence rule). Reverse
  errors (control-only correct) were 0–1 in 450 pairs.
- The plumbing survives three different harnesses (Claude Code, Codex CLI, DSH) with the same model,
  and the effect survives a change of scheduling (interleaved blocks) within 2–4 pp.
- The team hunts its own leaks aggressively and publishes the failures (a real cross-arm write leak
  at §4.3c, a real proxy-induced 96%→56.7% collapse in `data/void/`). That is a good-faith signal.

What you would still need before spending money:
1. **The missing control that decides adoption: notes-as-`CLAUDE.md`/`AGENTS.md`.** README §6.3 names
   this as "最重要的缺失对照组". If dropping a `CLAUDE.md` into the repo gets you the same +85 pp,
   you do not need a memory product at all. This is a one-day experiment and it is not in the package.
2. **Retrieval under realistic conditions.** The store has 4.4 queried facts/repo and topic-named
   filenames. Test with 200+ notes/repo, synonyms, near-duplicates, and stale entries — the current
   corpus cannot show whether retrieval survives any of that.
3. **Write path and sharing.** Nothing here shows a second tool can *write* to the same store, resolve
   conflicts, or that a shared store stays coherent. That is the product's headline claim and it is
   untested (README §7 item 9).
4. **Behaviour when notes are wrong.** §6.4 says the benchmark marks "follow the wrong note" as
   correct. A production memory system must do the opposite. There is no experiment measuring
   "does the agent notice the note contradicts the code".
5. **A real task-level outcome.** All 150 items are single-fact Q&A. Nothing measures whether the
   agent completes a coding task faster/correctly with memory on.
6. **Cost/latency.** The memory arms are fast (0 timeouts, median 9–13 s) but the control arms hit the
   600 s cap 23–54 times. Any deployment will be judged on tokens and latency, which appear only as
   medians per arm, not as a per-task cost model.

Bottom line for a buyer: **"the read path is demonstrated; the value proposition is not."** Adopt
only after (1) and (2); treat the 92.7% as an upper bound achieved on a corpus written from the
answer key, not as an expected field result.

---

## Score derivation (short)

| Dimension | Score | Why not higher | Why not lower |
|---|---|---|---|
| Statistical | 90 | sample unseedable; §4.1 audit evidence (2835/103/600/372) not shipped or scripted; §6.2 common-sense split has no labels; 3 wrong p-values and 2 wrong small counts in README; §4.1 grader-consistency row now obsolete | all primary numbers recompute byte-identically; graders agreed 3,735/3,735 before the merge, and one implementation + selftest since; deterministic regeneration |
| Data | 76 | repo snapshots (no SHAs), `cfg/`, `run_v6.py`, audit transcripts, `smem` absent; corpus README example wrong; file count inconsistent between README and corpus | all raw per-item records, questions, key, corpus and both manifests ship and verify; void/legacy runs disclosed |
| Execution | 28 | cannot start a cell: no `smem`, no snapshots, no configs, wrong documented CLI, needs root + sudoers + `memstore` user + `iso-run` install with hardcoded UID 1001 | scripts are complete, readable, parameterised in part; hardening is documented; `leakscan.py` works and was verified with a positive control |
