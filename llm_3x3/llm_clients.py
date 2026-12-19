"""Dependency-minimal LLM clients (stdlib only) + dry-run stub.

Supported providers: openai, anthropic, xai, custom (any OpenAI-compatible OPENAI_BASE_URL).
The dry-run stub NEVER pretends to be a model: it returns a fixed marker string so the
pipeline (prompting, extraction, grading, logging) can be validated end-to-end.
"""
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

DRY_RUN_MARKER = (
    "# DRY_RUN_STUB: no model was called; this is not an LLM response.\n"
    "def solve(xs):\n"
    "    raise NotImplementedError('dry-run stub')\n"
)

DEFAULT_MODELS = {
    "openai": {"r0": "gpt-4.1-nano", "r1": "gpt-4.1-mini", "r2": "gpt-4.1"},
    "anthropic": {"r0": "claude-3-5-haiku-latest", "r1": "claude-sonnet-4-5", "r2": "claude-opus-4-5"},
    "xai": {"r0": "grok-3-mini", "r1": "grok-4-fast", "r2": "grok-4"},
    "custom": {"r0": "model-small", "r1": "model-mid", "r2": "model-frontier"},
}

KEY_ENV = {
    "openai": "OPENAI_API_KEY",
    "anthropic": "ANTHROPIC_API_KEY",
    "xai": "XAI_API_KEY",
    "custom": "OPENAI_API_KEY",
}


def load_dotenv(path):
    """Minimal .env loader (does not override existing environment variables)."""
    p = Path(path)
    if not p.is_file():
        return
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k, v = k.strip(), v.strip().strip('"').strip("'")
        if k and k not in os.environ:
            os.environ[k] = v


class LLMError(RuntimeError):
    pass


def _post_json(url, headers, payload, timeout, retries=3):
    data = json.dumps(payload).encode("utf-8")
    last = None
    for attempt in range(retries):
        req = urllib.request.Request(url, data=data, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")[:500]
            last = LLMError("HTTP " + str(e.code) + ": " + body)
            if e.code not in (408, 409, 429, 500, 502, 503, 504):
                raise last
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            last = LLMError("network error: " + str(e))
        time.sleep(2 ** attempt)
    raise last


class DryRunClient:
    provider = "dry-run"
    is_dry_run = True

    def complete(self, model, system, user, max_tokens, timeout):
        return {"text": DRY_RUN_MARKER, "usage": None, "model": model, "dry_run": True}


class OpenAICompatClient:
    is_dry_run = False

    def __init__(self, provider, api_key, base_url):
        self.provider = provider
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")

    def complete(self, model, system, user, max_tokens, timeout):
        payload = {
            "model": model,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "max_tokens": max_tokens,
            "temperature": 0,
        }
        headers = {"Content-Type": "application/json", "Authorization": "Bearer " + self.api_key}
        try:
            data = _post_json(self.base_url + "/chat/completions", headers, payload, timeout)
        except LLMError as e:
            if "max_tokens" in str(e) or "temperature" in str(e):
                payload.pop("temperature", None)
                payload["max_completion_tokens"] = payload.pop("max_tokens")
                data = _post_json(self.base_url + "/chat/completions", headers, payload, timeout)
            else:
                raise
        text = data["choices"][0]["message"].get("content") or ""
        return {"text": text, "usage": data.get("usage"), "model": data.get("model", model), "dry_run": False}


class AnthropicClient:
    provider = "anthropic"
    is_dry_run = False

    def __init__(self, api_key, base_url="https://api.anthropic.com"):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")

    def complete(self, model, system, user, max_tokens, timeout):
        payload = {
            "model": model,
            "system": system,
            "messages": [{"role": "user", "content": user}],
            "max_tokens": max_tokens,
            "temperature": 0,
        }
        headers = {
            "Content-Type": "application/json",
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
        }
        data = _post_json(self.base_url + "/v1/messages", headers, payload, timeout)
        text = "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text")
        return {"text": text, "usage": data.get("usage"), "model": data.get("model", model), "dry_run": False}


def make_client(provider, dry_run=False):
    if dry_run:
        return DryRunClient()
    if provider not in KEY_ENV:
        raise LLMError("unknown provider " + repr(provider))
    key = os.environ.get(KEY_ENV[provider])
    if not key and provider == "custom":
        key = os.environ.get("CUSTOM_API_KEY")
    if not key:
        raise LLMError("missing API key: set " + KEY_ENV[provider] + " (environment or llm_3x3/.env)")
    if provider == "anthropic":
        return AnthropicClient(key, os.environ.get("ANTHROPIC_BASE_URL", "https://api.anthropic.com"))
    if provider == "xai":
        return OpenAICompatClient("xai", key, os.environ.get("XAI_BASE_URL", "https://api.x.ai/v1"))
    if provider == "openai":
        return OpenAICompatClient("openai", key, os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1"))
    base = os.environ.get("OPENAI_BASE_URL")
    if not base:
        raise LLMError("provider 'custom' requires OPENAI_BASE_URL")
    return OpenAICompatClient("custom", key, base)
