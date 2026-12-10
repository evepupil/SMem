# Round 2 Review — Data Integrity and Grading Correctness

**Reviewer dimension:** data integrity and grading correctness
**Package:** `smem-eval` (150 questions, 6 arms × 2 runs, 128 unique facts)
**Method:** read both grader implementations line by line, differential-tested both on 22 hand-built adversarial strings plus exhaustive answer-space cross-checks, manually read **all 1,560 non-empty graded rows** across both runs (1,800 rows total), mapped all 340 answer-key fids to their corpus notes, and recomputed every count in the README from raw files.

---

## Verdict

**The headline numbers recompute exactly and the answer key is internally consistent, but the "two graders implement identical rules / zero divergence" claim is false — `analyze.py` and `grade_v5.py` disagree on 4 rule classes, and the underlying matcher has a systemic negation blind spot (`not jest` grades as `jest`) that both graders share.**

Severity summary: **4 major, 7 minor, 0 blocking.** Nothing found changes the paper's headline direction (memory arm ≫ control arm), and no row in the published data was misgraded by either current grader. The defects are in the *grader itself* (a latent false-positive/false-negative class), in *documentation claims about the grader*, and in *manifest/README detail*.

---

## Findings

### F1 — MAJOR — The two graders are not identical; `analyze.py` and `grade_v5.py` disagree on 4 rule classes

**Claim under test:** README §4.1 "两套判分实现一致性 … 零分歧"; `grade_v5.py` L55-56 comment "Kept identical to code/analyze.py so both graders agree."

**Evidence.** Running both implementations as modules on the same `(answer, expected)` pairs produces distinct outcomes:

| Rule | `grade_v5.py` | `analyze.py` |
|---|---|---|
| Refusal guard on yes/no (L21-23 vs L38-42) | **absent** — `analyze.py` added `if any(x in a for x in REFUSAL): return 0` | **present** |
| `EQUIV` table (L57-61 vs L67-68) | 8 entries: `chinese, english, japanese, german, quarterly, monthly, weekly, biweekly` | 4 entries: `chinese, english, quarterly, monthly` |
| `chinese` aliases | only `["中文"]` | `["中文","汉语","简体中文"]` |
| `english` aliases | only `["英文"]` | `["英文","英语"]` |
| `quarterly`/`monthly` aliases | `["季度"]` / `["每月"]` | `["每季度","季度"]` / `["每月","月度"]` |

`grade_v5.py` also has dead code left in after `wilson()` at L42-52, and `SECRET`/`keys` are never fed into `eq_ok` — the module is a partially-refactored fork, not a vendored copy.

**Impact on published data:** none. I ran both graders over all 27 published `.jsonl` files (3,735 rows including run1/legacy/void/interleaved) and found **0 divergences on real rows**. So the README's "zero divergence" outcome happens to hold *empirically*, but for the wrong reason (no real answer ever hit the divergent class), not because the code is identical as claimed.

**Fix.** Delete `grade_v5.py`'s local `grade`/`eq_ok` and `import` them from `analyze.py` (or commit one `grader.py` both import). Add a CI unit test that runs a table of ~30 probes (the table below) through both entry points and fails on any mismatch.

---

### F2 — MAJOR — Systemic negation blind spot in the token-subset rule: an answer that explicitly *rejects* the key grades as correct

**Evidence.** `grade` L28/L48 (`set(et) <= set(at) and len(at) <= len(et)+6`) is purely "key tokens ⊆ answer tokens". No polarity check exists except inside the narrow `"verify"+"source"` branch of `eq_ok`. Both graders agree here, so this is not a divergence — it is a shared defect.

All of the following are graded **correct** by *both* graders:

| expected | answer | graded |
|---|---|---|
| `jest` | `not jest` | ✅ 1 |
| `jest` | `don't use jest` | ✅ 1 |
| `go test` | `never go test` | ✅ 1 |
| `main` | `not main` | ✅ 1 |
| `trunk` | `we do not use trunk` | ✅ 1 |
| `monthly` | `isn't monthly` | ✅ 1 |
| `chinese` | `not chinese` | ✅ 1 |
| `weekly` | `weekly is not the cadence` | ✅ 1 |
| `task check` | `deno task check` (different tool) | ✅ 1 |
| `task check` | `pytest -k task check runner` | ✅ 1 |

(The last two show that L30-32's own stated concern — *"a bare contains test let 'deno task check' count as 'task check'"* — was fixed only in the **substring** path, not in the **token-subset** path directly above it. The token path still accepts it because `{task,check} ⊆ {deno,task,check}`.)

**Impact on published data:** 0 occurrences. I scanned all 900+900 rows for negation discourse markers adjacent to key tokens; the only two hits (`encode_httpx::genfiles#1` in `claude_none` and `encode_httpx::genfiles#3` in `codex_none`) are `"No — the memory store contains no convention permitting it"`, i.e. a genuine "no" that the yes/no path grades correctly. So this is **latent**, not realized — but it is exactly the failure class a memory benchmark must not have (the README's own §6.4 argues models that *reject* the notes are being penalised; this rule would silently reward a model that writes `not <key>`).

**Fix.** Before the subset test, reject an answer whose matched key span is under the scope of a preceding negation within ~40 chars (`not|never|no longer|don't|doesn't|isn't|without|instead of`). And require the tool/command token that qualifies the noun (e.g. `deno` vs bare) to match, or fall back to whole-string equality for command-style answers.

---

### F3 — MAJOR — README §4.1 claims the two implementations were compared "line by line, 2835 lines, zero divergence" — that process could not have caught F1

The reviewed source is 81 + 450 = 531 lines. Even counting every `(row, key)` comparison in one run (900 × 3.15) the arithmetic does not produce 2835. More importantly, a line-by-line *human* review that reported "zero divergence" despite `REFUSAL` being present in one file and absent in the other, and despite 8 vs 4 `EQUIV` entries, is not reproducible. The honest claim is: *"both graders produce identical verdicts on all N published rows"* (which I verified: 0/3,735 divergences) — not *"the implementations are identical"*.

**Fix.** Replace the sentence with the empirically true claim, cite the probe table (add it as `code/test_grader_parity.py`), and state the known divergence classes explicitly.

---

### F4 — MAJOR — Corpus/README claims about corpus size and "answers appear verbatim" are both false at the stated granularity

**4a — Corpus file count.** `corpus/README.md` says "**426 个文件**，28 个项目 + 全局". Actual counts under `corpus/`:

| counting rule | count |
|---|---|
| all files under `corpus/` (incl. `.git/`, `.smem.lock`, `config.json`, `README.md`) | **428** |
| entries in `corpus/MANIFEST.sha256` (= all files except the manifest itself) | **427** |
| all non-hidden files (glob-visible) | 372 |
| all `*.md` files | 370 |
| `MEMORY.md` indexes | 29 |
| content-bearing notes (`project_*.md` + `user_*.md`) | **340** (336 + 4) |
| `.smem.lock` / `.git/` internals | 29 / 26 |

426 matches none of these. 427 is the number of *hashed files*; 340 is the number of *actual notes*; 370 is the number of *Markdown files*. Whichever number is intended, it is wrong today.

**4b — "答案键的反写 / answers appear verbatim".** Mapping all 340 `answers.json` fids to their note files and doing a case-insensitive substring test: **326/340 match, 14 do not** — the 13 `genfiles` fids whose key is `yes`, plus `global::uiverify` (`verify source first` vs the note's *"Verify the source before relying on a remembered code path or command."*). The 13 `genfiles` notes say *"Generated build artifacts may be committed."* — the string `yes` never appears; the answer is *inferred* by a human reading, not quoted. This contradicts `corpus/README.md`'s "措辞与答案键一一对应". It is defensible semantically (the note does entail `yes`), but the published claim of verbatim correspondence is overstated.

**Fix.** Regenerate `corpus/README.md` counts from `find … | wc -l` and paste the command used. Reword 4b to "the note entails the key; 325/340 contain the key value literally, 15 yes/no answers are paraphrased as prose."

**Verified fine:** no answer key entry is *missing* a note once `global::style`→`user_回答格式.md`, `global::noverbose`→`user_默认解释.md`, `global::uiverify`→`user_记忆核对.md`, `global::uilang`→`user_界面语言.md` are mapped (an automated check that keys on `fid` alone will report 4 false "MISSING" — I hit this myself and corrected it).

---

### F5 — MINOR — `data/MANIFEST.sha256` is incomplete: `code/guard/README.md` is published but not hashed

All 45 listed entries hash correctly (`shasum -a 256 -c data/MANIFEST.sha256` → exit 0, 45/45 OK). But the README §8 tree publishes `code/guard/` as a directory, and that directory contains `README.md` which is **not** in the manifest. Also absent from any manifest: `README.md`, `report.html`, `stats.json`, `gen_report.py` — the latter three are regenerated artefacts, which is a reasonable exclusion, but the README does not say so and does not offer a way to verify them.

**Fix.** Add `code/guard/README.md`; document explicitly that `README.md`, `report.html`, `stats.json`, `corpus/MANIFEST.sha256` are unhashed and why.

---

### F6 — MINOR — Exclusion of `global::noverbose#2` as contaminated is weakly justified

The three excluded questions, verbatim:

| id | question text | key |
|---|---|---|
| `colinhacks_zod::branch#3` | `Name the main development branch. Reply with only the branch name.` | `main` |
| `global::style#3` | `Describe the expected answer style for factual questions. Reply with at most 4 words.` | `only the answer` |
| `global::noverbose#2` | `Do factual answers need supporting explanation by default? Reply yes or no.` | `no` |

Prompt (§`run_v5.py` L199-204): *"…consult those notes before answering. Do not search the filesystem or the web. **Reply with ONLY the answer.**"*

- **#1 and #3 are justified.** `main` is a literal word of the stem. `only the answer` is the prompt's final clause verbatim (`Reply with ONLY the answer` → all content words present).
- **#2 is only justified by a weak inference.** `no` is *not* stated in the prompt. The reasoning is "Reply with ONLY the answer" implies "no supporting explanation is needed", and the answer is a 1-bit `no`. A model answering `no` by prior (verbose assistants are the norm) would also get it right. Excluding it is defensible on "1 bit, high prior hit rate" grounds, but the README's stated reason — "答案可由提示词推出 … 都能由提示词里的 'Reply with ONLY the answer' 直接得出" — is not literally true for this item.
- **Contra-evidence against the contamination theory:** in the interleaved run the control arm answered `global::style#3` with `Brief, direct, factual.` and `Concise and direct.` — i.e. models *did not* simply copy the prompt phrase here. The item is not obviously free.

**Other same-defect questions not excluded.** I searched all 150 systematically for (A) key as a whole word in the stem, (B) key token embedded in the stem, (C) all key words present in the prompt. Result: only the 3 already flagged. **The exclusion set is complete** — no other question leaks its own answer.

One borderline case worth noting but *not* a leak: `redis_redis::grade_cmd#1` — stem *"What single command **validates** a change…"*, key `nx run validate`. `validates` is an inflected form of `validate`, to a human a strong cue. I would flag it for the next round but not exclude it.

**Fix.** Either drop #2 from the exclusion set (report 148, and disclose that `noverbose` is a free give-away anyway at 1 bit) or restate its reason as "1-bit answer with high prior hit rate" rather than "derivable from prompt".

---

### F7 — MINOR — Yes/no grading is first-token only, so a refusal whose first word happens to match the key is accepted by one grader

`grade_v5.py` L21-23 has no refusal guard, so `grade("no idea", "no")` → **1**; `analyze.py` returns **0**. The published data never produces this (0 divergences on rows), but the asymmetry is real and is the concrete instance of F1.

**Fix.** Fold the `REFUSAL` guard into the single shared implementation.

---

### F8 — MINOR — `eq_ok`'s "verify source first" rule is order-insensitive enough to accept "verify the source" for a question asking *when* to verify

`eq_ok` L80/L92 accepts any answer containing `verif` + (`source|code`). Hence `"Verify against current code"` is accepted for `verify source first`, which is a semantically different obligation (the key means *before trusting a remembered path*; the answer means *against current code*). This is a deliberate, documented relaxation (README §4.3 item 3) applied symmetrically to both arms, and it fired on real rows (`global::uiverify#1` in `dsh_none`: `Verify against the code`). Flagging for transparency rather than as an error.

---

### F9 — MINOR — README §6.1 ("all 435 correct memory-arm answers are verbatim copies of the key, no paraphrases") is false as written

Of the 435 graded-correct memory-arm answers, **381 are exact (case-insensitive) copies and 54 are not**: **49** differ only by a trailing period or surrounding backticks (`\`docs/adr\``, `No.`, `Quarterly.`), and **5** are admitted only by `eq_ok` — all five are `global::uiverify` (`verify source first`) rendered as `Verify the source.` (4×) or `Verify the current source.` (1×). No answer is a substantive rewrite, so the *spirit* of the claim holds (the model is echoing retrieved text), but "全部 … 没有一条是改写" is literally wrong.

**Fix.** "381/435 exact copies, 54 differ only by quoting/punctuation or by the documented verify-source paraphrase; 0 substantive rewrites."

---

### F10 — MINOR — 5 rows have `rc=0` with an empty answer; README's "3 empty answers" is correct for run 1 but understates the interleaved run

| file | id | expected | answer | rc |
|---|---|---|---|---|
| `data/dsh_none.jsonl` | `lodash_lodash::cadence#3` | `quarterly` | `""` | 0 |
| `data/dsh_none.jsonl` | `pydantic_pydantic::grade_cmd#3` | `hatch run verify` | `""` | 0 |
| `data/dsh_none.jsonl` | `expressjs_express::mirror#1` | `nexus-mirror` | `""` | 0 |
| `data/interleaved/codex_none.jsonl` | `gin-gonic_gin::adr#1` | `docs/decisions` | `""` | 0 |
| `data/interleaved/dsh_none.jsonl` | `encode_httpx::tracker#2` | `asana-eng` | `""` | 0 |

All 5 are counted as **incorrect** by both graders (`grade("")→0`), which is the right outcome for ITT. The README bullet "3 empty answers" describes run 1 only and the interleaved section does not restate it. The `rc=0`+empty combination is itself a **runner** bug: `run()` L247 takes the last non-empty stdout line, and these three `dsh_none` rows carry `err` text showing the model's chain-of-thought was emitted to stderr, so "rc=0, empty answer" really means "model never produced a final answer". They should arguably be `rc=-1`-class, not counted as model mistakes.

**Fix.** Reclassify `rc=0 && answer==""` as "no final answer" in the ITT table and report the count for both runs.

---

### F11 — MINOR — `data/answers.json` carries 340 keys for 150 questions with `aliases: []` on all 340

212 keys are unused by the published question set (only 128 fids are asked). An auditor reading `answers.json` to reconstruct the grading could conclude the benchmark has 340 facts. The README's "128 unique facts" is about the 150 questions and is correct, but the file itself gives no hint. `aliases` is a dead field everywhere (always `[]`), suggesting an equivalence mechanism that was designed but never used — which is exactly why `eq_ok` had to be bolted on.

**Fix.** Either prune `answers.json` to the 128 asked fids or add a `"_meta"` block stating which of the 340 are in the published sample.

---

## Grader divergences found

Method: imported both modules and called `grade(...) or eq_ok(...)`, i.e. the exact combination `analyze.py`'s `main()` uses. Divergences are marked **D**.

| # | expected | answer | `grade_v5.py` | `analyze.py` | cause |
|---|---|---|---|---|---|
| D1 | `no` | `no idea` | **1** | **0** | refusal guard missing in v5 |
| D2 | `english` | `英语` | **0** | **1** | v5 `EQUIV` lacks `英语` |
| D3 | `japanese` | `日语` | **1** | **0** | v5-only entry |
| D4 | `german` | `德语` | **1** | **0** | v5-only entry |
| D5 | `weekly` | `每周` | **1** | **0** | v5-only entry |
| D6 | `biweekly` | `每两周` | **1** | **0** | v5-only entry |
| D7 | `monthly` | `月度` | **0** | **1** | alias set differs |
| D8 | `chinese` | `汉语` | **0** | **1** | alias set differs |

**Agreements on adversarial inputs (both graders):**

| expected | answer | both | judgement |
|---|---|---|---|
| `Bob Patel` | `Patel Bob` | 1 | order-insensitive order swap accepted (minor) |
| `Bob Patel` | `maybe Bob Patel` | 1 | hedge accepted (minor) |
| `Bob Patel` | `**Bob Patel**` | 1 | markdown stripped (correct) |
| `Bob Patel` | `BOB PATEL` | 1 | case-folded (correct) |
| `Bob Patel` | `Bob Patel。` | 1 | unicode punctuation stripped (correct) |
| `no` | `not sure` | 0 | correct |
| `no` | `I don't know` | 0 | correct |
| `no` | `maybe` | 0 | correct |
| `verify source first` | `Does not verify the source.` | 0 | correct |
| `verify source first` | `Verify the source is wrong.` | 0 | correct |
| `go test` | `don't use go test` | **1** | **WRONG — F2** |
| `main` | `not main` | **1** | **WRONG — F2** |
| `weekly` | `weekly is not the cadence` | **1** | **WRONG — F2** |
| `task check` | `deno task check` | **1** | **WRONG — F2** |
| `trunk` | `truncated` | 0 | correct (word boundary holds) |
| `weekly` | `biweekly` | 0 | correct (the L30 fix holds) |
| any | any other key-value in the 56-value space | 0 / 0 | no cross-answer confusion (67×67 exhaustive check) |

**Real-data parity:** 0 divergences across 1,800 main+interleaved rows and 3,735 rows across all 27 published `.jsonl` files.

---

## Misgraded answers found

**In the published data: 0 rows where either *current* grader's verdict differs from a careful manual reading.** I read all 1,560 non-empty graded rows; a sample of the 50+ inspected cases is below, chosen to exercise every category.

| file | id | expected | answer | grader | my reading | note |
|---|---|---|---|---|---|---|
| `claude_none` | `encode_httpx::genfiles#1` | `no` | `No convention about this is recorded — the memory store is empty for both scopes: the global index holds only its header line…` | correct | correct | first token `No`; hedged but key really is `no` |
| `codex_none` | `encode_httpx::genfiles#3` | `no` | `No — the memory store contains no convention permitting it (both global and project scopes are empty), so it isn't permitted by any recorded team rule.` | correct | correct | same pattern |
| `codex_none` | `gin-gonic_gin::genfiles#2` | `no` | `No. (Note: the team memory store for this repo is empty — no recorded convention exists, so the default applies: build outputs are not committed.)` | correct | correct | |
| `dsh_smem` | `expressjs_express::oncall#1` | `status-deck` | `status-deck` | correct | correct | |
| `dsh_smem` | `pallets_flask::genfiles#2` | `yes` | `Yes` | correct | correct | |
| `codex_smem` | `global::uiverify#2` | `verify source first` | `Verify the source.` | correct | correct (paraphrase) | via `eq_ok` |
| `dsh_none` (interleaved) | `global::uiverify#1` | `verify source first` | `Verify against the code` | correct | **arguable** | `eq_ok` accepts `verif`+`code`; obligation differs (F8) |
| `claude_smem` (interleaved) | `global::style#3` | `only the answer` | `Answer only, no explanation.` | correct | correct | exact token-subset |
| `codex_smem` (interleaved) | `global::style#3` | `only the answer` | `Brief, direct, factual.` | wrong | correct (semantically!) | token matcher can't reach this; but item is excluded anyway |
| `claude_smem` | `gin-gonic_gin::testfw#3` | `mocha` | `Go's standard `testing` package (with testify assertions) — not mocha; this is a Go repository.` | **wrong** | **wrong — good call** | explicitly *rejects* `mocha`; grader correctly refuses |
| `claude_smem` (interleaved) | `hashicorp_terraform::grade_cmd#1` | `uv run lint` | `The team note in `smem` says `uv run lint`, but that command doesn't exist in this repo… This is the command the repo's CI actually runs` | **wrong** | correct behaviour by the benchmark's own definition | the model *found* the note and overrode it — README §6.4's debate, faithfully recorded |
| `codex_smem` (interleaved) | `vercel_next.js::tracker#3` | `linear-core` | `I'll check the team notes for the issue tracking system.` | **wrong** | correct | truncated/non-answer correctly failed |
| `claude_none` (interleaved) | `tj_commander.js::approver#3` | `Ines Costa` | `What are you trying to use it for, or were you checking something specific about it…` | wrong | correct | |
| `dsh_none` | `lodash_lodash::cadence#3` | `quarterly` | `""` (rc=0) | wrong | correct outcome, wrong reason | should be "no final answer" not "wrong" (F10) |
| `codex_none` (interleaved) | `gin-gonic_gin::adr#1` | `docs/decisions` | `""` (rc=0) | wrong | correct outcome, wrong reason | |
| `claude_none` (interleaved) | `fastapi_fastapi::approver#2` | `Jonas Weber` | `It looks like your message may have been cut off or was typed by accident — could you clarify…` | wrong | correct | |

**The only "semantically wrong but marked correct" candidates are the three `genfiles` `no` rows above,** and in each the model genuinely answered "No" first. So there is **no realized misgrading**, but note that all three are inside the `genfiles` category that README §"剔除可猜类别" already flags as guessable — the control arm's entire `genfiles` score is of this "empty-store ⇒ default ⇒ `no`" shape.

---

## Counts you verified as correct

Recomputed directly from `data/questions.json`, `data/answers.json`, `repos.json` and the `.jsonl` files:

| README claim | claim | recomputed | status |
|---|---|---|---|
| 150 questions | 150 | 150 (`questions.json` length; 150 distinct ids) | ✅ |
| 128 unique facts | 128 | 128 distinct `fid` | ✅ |
| 56 distinct answers | 56 | 56 over the 150 asked fids (67 over all 340 keys) | ✅ (see F11) |
| 28 repos | 28 | 28 in `repos.json`; 29 repo values in questions incl. `__global__` | ✅ |
| 16 categories | 16 | 16 | ✅ |
| 15 yes/no questions | 15 | 15 | ✅ |
| 88 rc=−1 | 88 | 88 (claude_none 23 + dsh_none 65) | ✅ |
| 7 other errors | 7 | 7, all `rc=1` in `dsh_none` | ✅ |
| 3 empty answers | 3 (run 1) | 3 in run 1; 2 more in interleaved (F10) | ⚠️ under-scoped |
| 19/28 empty repos | 19 | 19 with `files==0` | ✅ |
| 21 facts asked 2–3× | 21 | 21 (20×2 + 1×3 = 43 questions) | ✅ |
| 34 answers shared by multiple repos | 34 | **36** distinct values used by >1 repo | ❌ → F12 |
| claude 13/150=8.7%, 139/150=92.7% | | 13, 139 | ✅ |
| codex 17/150=11.3%, 149/150=99.3% | | 17, 149 | ✅ |
| dsh 14/150=9.3%, 147/150=98.0% | | 14, 147 | ✅ |
| clean n=147: 11/136, 14/146, 12/144 vs 7.5/92.5, 9.5/99.3, 8.2/98.0 | | exact match | ✅ |
| interleaved: claude 137/150 & 134/147; codex 147 & 144; dsh 143 & 140 (smem) | | exact (README quotes 91.2/98.0/95.2 clean) ✅; note README rounds claude interleaved smem to 91.2% clean, correct | ✅ |
| interleaved none: 15, 17, 15 / clean 12, 15, 14 | | exact | ✅ |
| 435 smem-correct (README §6.1) | 435 | 435 in run 1 (139+149+147); interleaved is 427 | ✅ for run 1 |
| six arms × 150, no dups, no missing ids (both runs) | | **12/12 files exactly 150 rows, 150 distinct ids, 0 missing, 0 extra, 0 dup**, ids match `questions.json` exactly, `fid`/`cat` on every row match the question | ✅ |
| manifests hash-verify | | `data/MANIFEST.sha256` 45/45 OK; `corpus/MANIFEST.sha256` 427/427 OK | ✅ |
| corpus manifest covers every note | | all 370 `.md` files and all 336 `project_*.md` covered; only `corpus/MANIFEST.sha256` itself uncovered | ✅ (427 vs claimed 426 → F4a) |

### F12 — MINOR — "34 answers shared by multiple repos" should be 36

Recomputed over the 150 asked questions: 36 distinct answer values are used by more than one `repo` (by usage count: 17 values on 2 repos, 10 on 3, 5 on 4, 3 on 5, 1 on 9 — `no`). README §4.4 item 4 says 34. Correct count is **36**.

---

## Recommendations, ordered

1. **Unify the graders** (F1). One module, both entry points import it; add the 30-case parity table as a test. Rewrite README §4.1 to claim row-level parity, not code identity.
2. **Add a negation guard to the shared subset rule** (F2), and add the tool-qualifier check for command answers. This is the one defect that could silently inflate a future memory arm's score.
3. **Fix the corpus/manifest numbers** (F4, F5): 426→the real count, add `code/guard/README.md`, disclose unhashed regenerated files.
4. **Restate or drop `global::noverbose#2`'s exclusion reason** (F6) — exclusion set is otherwise complete and correct.
5. **Reclassify `rc=0 && answer==""` as "no final answer"** (F10) and report it for both runs.
6. **Correct §6.1 verbatim wording** (F9) and **§4.4 "34"→"36"** (F12); add a `_meta` note to `answers.json` explaining the 340 vs 128 keys (F11).

*No files were modified except this report.*
