#!/bin/bash
# Build the large-corpus environment: 1200 notes per repository, installed into
# a memory store, plus the matching instruction files and agent-tree.
#
#   ./code/prepare_scale_round.sh <src-store> <work-dir> [per-repo]
#
# The notes themselves come from code/gen_scale_corpus.py, which is seeded, so
# the corpus is byte-reproducible. What was missing until now is the step that
# puts those notes into a store the container can mount; without it the scale
# round could only be run by whoever still had the original directory around.
set -euo pipefail

SRC_STORE=${1:?usage: prepare_scale_round.sh <src-store> <work-dir> [per-repo]}
WORK=${2:?}
PER_REPO=${3:-1200}

HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$WORK"

echo "== 1/3 生成语料（seed 7，$PER_REPO 条/仓库）=="
python3 "$HERE/gen_scale_corpus.py" --out "$WORK/corpus_scale" --per-repo "$PER_REPO"

echo "== 2/3 装进 store =="
rm -rf "$WORK/store"
cp -a "$SRC_STORE" "$WORK/store"
python3 - "$WORK" <<'PY'
import os, shutil, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
work = os.path.abspath(sys.argv[1])
store = os.path.join(work, "store")
corpus = os.path.join(work, "corpus_scale")
projects = os.path.join(store, "projects")

def dashed(name):
    return name.replace("_", "-").replace(".", "-").lower()

def find_project(repo):
    want = dashed(repo)
    for name in sorted(os.listdir(projects)):
        if name.lower().startswith(want):
            return os.path.join(projects, name)
    return None

total = 0
for repo in sorted(os.listdir(corpus)):
    src = os.path.join(corpus, repo)
    if not os.path.isdir(src):
        continue
    proj = find_project(repo)
    if proj is None:
        print("skip %s (no store directory)" % repo)
        continue
    for f in os.listdir(proj):
        if f.endswith(".md") and f != "MEMORY.md":
            os.remove(os.path.join(proj, f))
    n = 0
    for f in sorted(os.listdir(src)):
        if not f.endswith(".md"):
            continue
        shutil.copyfile(os.path.join(src, f), os.path.join(proj, f))
        n += 1
    entries = []
    for f in sorted(os.listdir(proj)):
        if not f.endswith(".md") or f == "MEMORY.md":
            continue
        name = f
        for line in open(os.path.join(proj, f)).read().split("\n")[:6]:
            if line.startswith("name: "):
                name = line[6:].strip()
                break
        entries.append("- [%s](%s)" % (name, f))
    with open(os.path.join(proj, "MEMORY.md"), "w") as fh:
        fh.write("# Project Memory Index\n\n" + "\n".join(entries) + "\n")
    total += n
    print("%-24s %d 条" % (repo, n))
print("store 合计 %d 条笔记" % total)
PY

echo "== 3/4 生成 AGENTS.md =="
python3 "$HERE/gen_agents_md.py" --corpus "$WORK/corpus_scale" \
  --repos "$HERE/../repos.json" --out "$WORK/agents_scale"

echo "== 4/4 生成带指令文件的工作树 =="
# The agents condition is the same repository tree with the instruction files
# dropped in, so it has to be built from the same source tree the other two
# conditions use -- otherwise the two differ in more than the memory channel.
REPOS_TREE=${REPOS_TREE:?set REPOS_TREE to the clean repository tree}
rm -rf "$WORK/repos_agents"
cp -a "$REPOS_TREE" "$WORK/repos_agents"
python3 - "$WORK" <<'PY'
import os, shutil, sys
work = os.path.abspath(sys.argv[1])
src = os.path.join(work, "agents_scale")
dst = os.path.join(work, "repos_agents")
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

echo
echo "完成。下一步："
echo "  SCALE_WORK=$WORK ./docker/run_round.sh scale"
