#!/usr/bin/env bash
# litellm model shim: speaks BOTH OpenAI /v1/chat/completions AND Anthropic
# /v1/messages, translating to Google Gemini (dev runs only). Replaces the old
# hand-rolled shim that only handled the OpenAI protocol (pi-opus calls the
# Anthropic Messages API and got 400s -> 'done after 0 requests').
set -euo pipefail
: "${SHIM_GOOGLE_KEY:?set SHIM_GOOGLE_KEY to a Gemini API key}"
: "${MODEL_PROXY_KEY:=dev-key}"
export MODEL_PROXY_KEY
exec uv run --no-project --python 3.11 --with 'litellm[proxy]==1.90.0' litellm \
  --config "$(dirname "$0")/proxy_config.yaml" \
  --host "${MODEL_PROXY_HOST:-0.0.0.0}" --port "${MODEL_PROXY_PORT:-4000}"
