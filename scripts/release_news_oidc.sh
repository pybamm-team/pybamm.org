#!/usr/bin/env bash
# Request a fresh GitHub identity only when a draft or access check needs it.
set -euo pipefail

: "${ANTHROPIC_FEDERATION_RULE_ID:?Missing federation rule ID}"
: "${ANTHROPIC_ORGANIZATION_ID:?Missing Anthropic organisation ID}"
: "${ANTHROPIC_WORKSPACE_ID:?Missing Anthropic workspace ID}"

ANTHROPIC_IDENTITY_TOKEN_FILE=$(mktemp "$RUNNER_TEMP/anthropic-oidc.XXXXXXXX")
export ANTHROPIC_IDENTITY_TOKEN_FILE
trap 'rm -f "$ANTHROPIC_IDENTITY_TOKEN_FILE"' EXIT
curl --fail --silent --show-error --max-time 30 \
  --header "Authorization: Bearer $ACTIONS_ID_TOKEN_REQUEST_TOKEN" \
  "$ACTIONS_ID_TOKEN_REQUEST_URL&audience=https://api.anthropic.com" |
  jq -er '.value | select(type == "string" and length > 0)' > "$ANTHROPIC_IDENTITY_TOKEN_FILE"

# Static credentials and profiles take precedence over federation in the SDK.
unset ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN ANTHROPIC_PROFILE ANTHROPIC_IDENTITY_TOKEN
unset ACTIONS_ID_TOKEN_REQUEST_TOKEN ACTIONS_ID_TOKEN_REQUEST_URL
uv run --locked scripts/release_news.py "$@"
