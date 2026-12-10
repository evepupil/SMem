#!/bin/bash
# Debug helper: does codex in the container actually execute shell commands?
set -u
mkdir -p "$HOME/.codex"
cat > "$HOME/.codex/config.toml" <<EOF
model = "${CODEX_MODEL:-gpt-6.1-sol}"
model_provider = "local-newapi"
approval_policy = "never"
sandbox_mode = "danger-full-access"

[model_providers.local-newapi]
name = "local-newapi"
base_url = "${CODEX_BASE_URL:-http://127.0.0.1:18080/v1}"
experimental_bearer_token = "${OPENAI_API_KEY:-}"
wire_api = "responses"

[features]
code_mode_host = true
unified_exec = true
EOF
export SMEM_HOME=/store
cd /tmp || exit 1
echo "=== mem 直接调用:"
/eval/bin/mem index 2>&1 | head -3
echo "=== codex 让它执行命令:"
timeout 180 codex exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox \
  "Run the shell command /bin/echo HELLO-FROM-CODEX and report its output verbatim." 2>&1 | tail -15
