#!/bin/bash
# Build the whole real-documentation environment from the repositories' own
# docs, in one command, so the round that used to depend on a hand-picked
# corpus now has a reproducible one.
#
#   ./code/prepare_real_round.sh <docs-root> <repos-tree> <src-store> <work-dir>
#
# Produces, under <work-dir>:
#   store/          memory store holding the selected real documents
#   store-agents/   the same facts as AGENTS.md / CLAUDE.md
#   repos_nodocs/   a copy of the repository tree with every document removed
#   ids.txt         the question ids this round asks
#   corpus.manifest sha256 of every document that was selected
#
# Removing the documents is the part that matters. If they stay in the working
# tree, the control arm finds the answer by grepping the repository and the
# experiment measures "will the agent read a file it already has", not memory.
# The first version of this round did exactly that, which is why the deletion is
# scripted here instead of left to whoever ran it.
set -euo pipefail

DOCS=${1:?usage: prepare_real_round.sh <docs-root> <repos> <src-store> <work-dir>}
REPOS=${2:?}
SRC_STORE=${3:?}
WORK=${4:?}

HERE=$(cd "$(dirname "$0")" && pwd)
QUESTIONS=${QUESTIONS:-$HERE/../data/real2/questions.json}
mkdir -p "$WORK"

echo "== 1/4 语料与指令文件 =="
# Two ways in. Rebuilding from the repository tree is the honest one, but the
# snapshot is not immutable: on a shared machine four documents of moment_moment
# disappeared between the build and today, so re-deriving now yields 141 instead
# of 144. The corpus that was actually measured is therefore shipped as data,
# with a sha256 per document and a mapping back to its original path. Using the
# shipped copy means a reader reproduces the round without owning an 860 MB tree
# that may no longer exist in the same state.
SHIPPED=$HERE/../data/real2/corpus
if [ "${USE_SHIPPED_CORPUS:-1}" = "1" ] && [ -f "$SHIPPED/MANIFEST.sha256" ]; then
  echo "  使用随仓库发布的语料（$SHIPPED）"
  rm -rf "$WORK/store"
  mkdir -p "$WORK/store/projects"
  cp -a "$SHIPPED"/* "$WORK/store/projects/"
  rm -f "$WORK/store/projects/MANIFEST.sha256" "$WORK/store/projects/ORIGIN.tsv"
  python3 - "$WORK/store/projects" <<'PY2'
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(sys.argv[1]), ".."))
# 索引按 smem 的格式重建：目录里每篇一个条目
for d in sorted(os.listdir(sys.argv[1])):
    full = os.path.join(sys.argv[1], d)
    if not os.path.isdir(full):
        continue
    entries = []
    for f in sorted(os.listdir(full)):
        if not f.endswith(".md") or f == "MEMORY.md":
            continue
        name = f
        try:
            for line in open(os.path.join(full, f), encoding="utf-8",
                             errors="replace").read().split("\n")[:6]:
                if line.startswith("name: "):
                    name = line[6:].strip()
                    break
        except OSError:
            pass
        entries.append("- [%s](%s)" % (name, f))
    with open(os.path.join(full, "MEMORY.md"), "w", encoding="utf-8") as fh:
        fh.write("# Project Memory Index\n\n" + "\n".join(entries) + "\n")
print("indexed %d projects" % len([d for d in os.listdir(sys.argv[1])
                                   if os.path.isdir(os.path.join(sys.argv[1], d))]))
PY2
  cp "$SHIPPED/MANIFEST.sha256" "$WORK/corpus.shipped.sha256"
  # The instruction files are the other half of the treatment: same facts, but
  # delivered as one AGENTS.md / CLAUDE.md per repository. They are shipped for
  # the same reason as the corpus -- regenerating them requires the tree the
  # corpus came from.
  rm -rf "$WORK/store-agents"
  cp -a "$HERE/../data/real2/agents" "$WORK/store-agents"
  cp "$HERE/../data/real2/agents/MANIFEST.sha256" "$WORK/agents.shipped.sha256"
else
  python3 "$HERE/build_real_corpus.py" \
    --store "$SRC_STORE" --docs "$DOCS" --out "$WORK/store"
  mv "$(dirname "$WORK/store")/real-corpus.manifest" "$WORK/corpus.manifest"
fi

echo "== 2/4 从工作树剥掉文档 =="
rm -rf "$WORK/repos_nodocs"
cp -a "$REPOS" "$WORK/repos_nodocs"
python3 - "$WORK/repos_nodocs" <<'PY'
import os, sys
root = sys.argv[1]
removed = 0
for dirpath, _, files in os.walk(root):
    for f in files:
        if f.lower().endswith((".md", ".mdx", ".rst")):
            try:
                os.remove(os.path.join(dirpath, f))
                removed += 1
            except FileNotFoundError:
                pass
print("removed %d document files" % removed)
# Refuse to continue if any survived: a partial strip silently advantages the
# control arm on whichever repositories still had their docs.
left = [os.path.join(d, f) for d, _, fs in os.walk(root)
        for f in fs if f.lower().endswith((".md", ".mdx", ".rst"))]
if left:
    sys.exit("ABORT: %d documents remain, e.g. %s" % (len(left), left[0]))
PY

echo "== 3/4 生成带指令文件的无文档工作树 =="
# build_real_corpus.py already wrote per-repository AGENTS.md / CLAUDE.md next
# to the store; they go into the same stripped tree the other conditions use.
rm -rf "$WORK/repos_nodocs_agents"
cp -a "$WORK/repos_nodocs" "$WORK/repos_nodocs_agents"
python3 - "$WORK" <<'PY'
import os, shutil, sys
work = os.path.abspath(sys.argv[1])
src = os.path.join(work, "store-agents")
dst = os.path.join(work, "repos_nodocs_agents")
n = 0
for repo in sorted(os.listdir(src)):
    d = os.path.join(dst, repo)
    if not os.path.isdir(d):
        print("skip %s (no repository directory)" % repo)
        continue
    for f in ("AGENTS.md", "CLAUDE.md"):
        p = os.path.join(src, repo, f)
        if os.path.exists(p):
            shutil.copyfile(p, os.path.join(d, f))
            n += 1
print("installed %d instruction files" % n)
PY

echo "== 4/4 题号清单 =="
python3 - "$WORK" "$QUESTIONS" <<'PY'
import json, os, sys
work, questions = sys.argv[1], sys.argv[2]
if not os.path.exists(questions):
    sys.exit("ABORT: question set not found: " + questions)
qs = json.load(open(questions))
# The ids live in their own directory. Mounting the work directory itself would
# put the store inside the container for the arms that must not see it, and the
# leak scan refuses to start -- correctly.
os.makedirs(os.path.join(work, "ids"), exist_ok=True)
with open(os.path.join(work, "ids", "ids.txt"), "w") as fh:
    ids = [q["id"] for q in qs]
    fh.write("\n".join(ids) + "\n")
print("questions: %d" % len(ids))
PY

echo
echo "完成。下一步："
echo "  IMAGE=... REAL_WORK=$WORK ./docker/run_round.sh real"
