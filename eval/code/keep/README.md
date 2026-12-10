# Upstream instruction files, as they existed before this evaluation

Two of the 28 repositories already shipped their own `AGENTS.md` or `CLAUDE.md`.
The agents condition appends the generated notes to those files rather than
replacing them, so the repository keeps the upstream guidance it had during the
runs that produced the published numbers.

These copies exist so the append is reproducible: `gen_agents_md.py --keep
code/keep` rebuilds the exact files that were deployed.

| file | source |
|---|---|
| `date-fns_date-fns_AGENTS.md` | date-fns/date-fns @ a9739fb3e5384a810e90d7376446f6d84ecc5029 |
| `facebook_react_CLAUDE.md` | facebook/react @ main (no pinned SHA was recorded for this repo) |

Both were fetched from raw.githubusercontent.com and match the byte sizes that
were on the evaluation host before they were modified (1210 B and 359 B).
