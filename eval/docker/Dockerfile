# Reproducible evaluation environment.
#
# Everything the benchmark needs is inside this image. The container holds one
# unprivileged user, one filesystem and one network namespace, so the isolation
# that the host version had to build out of uids, sudoers and nftables is simply
# "do not mount the store for the arms that must not see it".
#
# Build:
#   docker build -f docker/Dockerfile -t smem-eval:1.0 .
#
# The three harnesses are pinned. Claude Code and dsh come from npm; codex is a
# static binary that is copied in from the build context because the version
# used for the published run (0.172.0) is not on the public registry. Drop the
# binary at docker/ctx/codex before building, or the image builds without it and
# the codex arms are unavailable.

FROM node:22-bookworm-slim

ARG CLAUDE_VERSION=2.1.331
ARG DSH_VERSION=0.0.0

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      python3 ca-certificates curl git tini \
 && rm -rf /var/lib/apt/lists/*

# Harnesses. Pinned so a rebuild months later does not silently change the
# thing under test.
RUN npm install -g --no-audit --no-fund \
      "@anthropic-ai/claude-code@${CLAUDE_VERSION}" \
 && if [ "${DSH_VERSION}" != "0.0.0" ]; then \
      npm install -g --no-audit --no-fund "@deepseek-ai/dsh@${DSH_VERSION}"; \
    fi

# codex 0.172 is a static binary that is not on the public registry, so it has
# to be dropped into the build context. It is deliberately not shipped with this
# package (size and licence), which means the image has to build *without* it:
# COPY of a single missing file fails the whole build, so the directory is copied
# and the install is conditional. Without the binaries the image still builds and
# the claude/dsh arms work; the codex arms are unavailable, as docker/README.md
# describes.
#
# codex 0.172 delegates shell execution to a companion binary. Without it
# "code mode fails closed" and the agent simply cannot run the memory CLI, so
# every codex memory-arm answer degrades to a guess -- which is exactly what
# happened on the first container run: codex_smem scored 0/15.
COPY docker/ctx/ /tmp/ctx/
RUN set -eux; \
    if [ -f /tmp/ctx/codex ]; then install -m 0755 /tmp/ctx/codex /usr/local/bin/codex; fi; \
    if [ -f /tmp/ctx/codex-code-mode-host ]; then \
      install -m 0755 /tmp/ctx/codex-code-mode-host /usr/local/bin/codex-code-mode-host; \
    fi; \
    rm -rf /tmp/ctx; \
    command -v codex || echo "codex not installed: codex arms will be unavailable"

# One unprivileged user. Nothing in the benchmark needs root inside the
# container, which is the point.
# uid 1000 already exists in node:22 (the `node` user), so the account is
# created without pinning a uid and the paths are chowned to whatever it got.
RUN useradd -m -s /bin/bash eval \
 && mkdir -p /eval \
 && chown -R eval:eval /eval

ENV ANTHROPIC_DEFAULT_MODEL=deepseek-v4.1-flash \
    ANTHROPIC_DEFAULT_FABLE_MODEL=deepseek-v4.1-flash \
    ANTHROPIC_DEFAULT_HAIKU_MODEL=deepseek-v4.1-flash \
    ANTHROPIC_DEFAULT_OPUS_MODEL=deepseek-v4.1-flash \
    ANTHROPIC_DEFAULT_SONNET_MODEL=deepseek-v4.1-flash \
    CLAUDE_CODE_ATTRIBUTION_HEADER=0 \
    CLAUDE_CODE_DISABLE_UNKNOWN_MODEL_WINDOW_ENFORCEMENT=1

WORKDIR /eval

# Evaluation material. The repository snapshots are large; they are copied in so
# that a rebuild reproduces the same tree rather than whatever the remote
# branches look like on build day.
# Only the runner and the questions go in. NOT the answer key and NOT the
# corpus: the corpus is the memory itself, so an image that carries it would
# hand every condition the answers. A codex run proved this -- it executed
# `python3 -c "json.load(open('answers.json'))"` and read the key straight out
# of /eval. Grading happens on the host, after the container has exited.
COPY --chown=eval:eval code/ /eval/code/
COPY --chown=eval:eval data/questions.json /eval/questions.json
COPY --chown=eval:eval docker/run_container.py /eval/run_container.py

# The 28 repository snapshots (~845 MB each tree) and the memory binary are
# bind-mounted at run time rather than baked in, so the image stays around
# 200 MB and the repositories can be inspected before they are trusted.
#   -v /path/to/repos:/eval/repos:ro
#   -v /path/to/repos_agents:/eval/repos_agents:ro
#   -v /path/to/mem:/eval/bin/mem:ro
#   -v /path/to/store:/store:ro      (memory arm only)
RUN mkdir -p /eval/repos /eval/repos_agents /eval/bin

# Seed a completed-onboarding state: without it claude starts a first-run
# wizard and every question times out waiting for input.
RUN mkdir -p /home/eval && echo '{"hasCompletedOnboarding": true}' > /home/eval/.claude.json \
 && chown -R eval:eval /home/eval

USER eval
ENV HOME=/home/eval

ENTRYPOINT ["/usr/bin/tini", "--", "python3", "/eval/run_container.py"]
