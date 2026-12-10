#!/bin/bash
# Token measurement for codex and dsh. Both print a usage line; grab it.
set -u
Q="May build outputs be committed to this repo? Reply yes or no."
cd /eval/repos/pallets_flask || exit 1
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

echo "  codex:"
timeout 200 codex exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox "$Q" 2>&1 \
  | grep -A1 -i "tokens used" | tail -2

echo "  dsh:"
timeout 200 dsh --profile headless \
  --patch "$HOME/.dsh/profiles/dsh-tui/cordis.patch.yml" headless "$Q" 2>&1 \
  | grep -iE "token|usage" | tail -3
