# Third condition: plain AGENTS.md / CLAUDE.md

450 runs (3 harnesses x 150 questions). Produced 2026-12-01 with the prompts
symmetric across all three conditions.

Two earlier versions of this directory were discarded and are kept for audit:

- `data/agents_v1_superseded/` — the first run. Its global items (5 per arm)
  executed in a non-git directory, so no harness loaded the instruction file.
  Its prompt also lacked the `Do not search the filesystem or the web.` clause
  that the other two conditions carry, which let the arm grep the filesystem.

The published numbers come only from the files in this directory.
