"""Provider-agnostic LLM client.

The LLM only ever does *judgment, interpretation and narrative*. All arithmetic happens
in Python (paper, Appendix A.1). Every call is logged with model id and sampling params
so runs are auditable (Section 5.3).

Providers: offline (no network; caller supplies a rule-based fallback), anthropic,
openai, ollama. Calls use plain HTTP so no SDKs are required.
"""
from __future__ import annotations

import json
import os
import re
import threading
import time
from dataclasses import dataclass, field
from typing import Any, Callable

import requests


@dataclass
class ModelSpec:
    provider: str = "offline"
    model: str = "claude-haiku-5-5"
    temperature: float | None = None  # sent only if set: current Claude models reject it
    top_p: float | None = None
    max_tokens: int = 8000  # includes thinking tokens
    seed: int = 0
    web_search: bool = False
    base_url: str = ""
    api_key_env: str = ""

    def public(self) -> dict:
        d = self.__dict__.copy()
        d.pop("api_key_env", None)
        if self.provider == "offline":
            d["model"] = "none (rule-based)"
        return d

    def sampling(self) -> dict:
        """Only the sampling parameters that were set explicitly."""
        return {k: v for k, v in (("temperature", self.temperature), ("top_p", self.top_p)) if v is not None}


def resolve_model(models_cfg: dict, agent_id: str) -> ModelSpec:
    spec = dict(models_cfg.get("defaults", {}))
    # longest matching prefix wins
    for key in sorted(models_cfg.get("overrides", {}) or {}, key=len):
        if agent_id == key or agent_id.startswith(key):
            spec.update(models_cfg["overrides"][key])
    prov = spec.get("provider", "offline")
    spec.update({k: v for k, v in (models_cfg.get("providers", {}).get(prov, {}) or {}).items()
                 if k not in spec or k in ("base_url", "api_key_env")})
    allowed = ModelSpec.__dataclass_fields__.keys()
    return ModelSpec(**{k: v for k, v in spec.items() if k in allowed})


class LLMError(RuntimeError):
    pass


# Shared by all clients: every agent has its own client, but a run has one log file.
_LOG_LOCK = threading.Lock()

RETRY_STATUS = {429, 500, 502, 503, 529}
MAX_ATTEMPTS = 4


def _post(url: str, **kw) -> dict:
    """POST with retries on rate limits and overload. Errors carry the provider's own message."""
    for attempt in range(1, MAX_ATTEMPTS + 1):
        r = requests.post(url, **kw)
        if r.status_code < 400:
            return r.json()
        if r.status_code not in RETRY_STATUS or attempt == MAX_ATTEMPTS:
            raise LLMError(f"HTTP {r.status_code}: {r.text[:300]}")
        try:
            wait = float(r.headers.get("retry-after", ""))
        except ValueError:
            wait = 2.0 ** attempt
        time.sleep(min(wait, 60))
    raise LLMError("unreachable")


@dataclass
class LLMClient:
    spec: ModelSpec
    log_path: str | None = None

    # ------------------------------------------------------------------ public
    def judge(self, *, agent_id: str, system: str, prompt: str,
              fallback: Callable[[], dict], validate: Callable[[dict], dict] | None = None) -> dict:
        """Ask for a JSON decision. Offline provider -> fallback(). On any provider failure
        or invalid output -> fallback(), and the failure is recorded in the audit log."""
        t0 = time.time()
        source, raw, err = "offline", None, None
        if self.spec.provider == "offline":
            out = fallback()
        else:
            try:
                raw = self._complete(system, prompt + "\n\nRespond with a single JSON object only.")
                out = _extract_json(raw)
                if validate:
                    out = validate(out)
                source = self.spec.provider
            except Exception as e:  # noqa: BLE001 — any failure degrades to the rule-based skill
                err = f"{type(e).__name__}: {e}"
                out = fallback()
                source = "fallback"
        self._log(agent_id, system, prompt, raw, out, source, err, time.time() - t0)
        out = dict(out)
        out.setdefault("_source", source)
        return out

    def write(self, *, agent_id: str, system: str, prompt: str, fallback: Callable[[], str]) -> str:
        """Free-text narrative (memos, reports)."""
        t0 = time.time()
        source, err = "offline", None
        if self.spec.provider == "offline":
            text = fallback()
        else:
            try:
                text = self._complete(system, prompt)
                source = self.spec.provider
            except Exception as e:  # noqa: BLE001
                err = f"{type(e).__name__}: {e}"
                text, source = fallback(), "fallback"
        self._log(agent_id, system, prompt, None if source != self.spec.provider else text,
                  {"chars": len(text)}, source, err, time.time() - t0)
        return text

    # --------------------------------------------------------------- providers
    def _complete(self, system: str, prompt: str) -> str:
        p = self.spec.provider
        key = os.environ.get(self.spec.api_key_env or "", "")
        if p == "anthropic":
            if not key:
                raise LLMError("ANTHROPIC_API_KEY not set")
            body: dict[str, Any] = {
                "model": self.spec.model, "max_tokens": self.spec.max_tokens,
                "system": system, **self.spec.sampling(),
                "messages": [{"role": "user", "content": prompt}],
            }
            if self.spec.web_search:
                body["tools"] = [{"type": "web_search_20250305", "name": "web_search", "max_uses": 5}]
            data = _post(self.spec.base_url, timeout=180, json=body, headers={
                "x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
            if data.get("stop_reason") in ("max_tokens", "refusal"):
                raise LLMError(f"incomplete answer: stop_reason={data['stop_reason']}")
            return "".join(b.get("text", "") for b in data["content"] if b.get("type") == "text")
        if p == "openai":
            if not key:
                raise LLMError("OPENAI_API_KEY not set")
            data = _post(self.spec.base_url, timeout=180, headers={"Authorization": f"Bearer {key}"}, json={
                "model": self.spec.model, **self.spec.sampling(),
                "seed": self.spec.seed, "max_completion_tokens": self.spec.max_tokens,
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}]})
            return data["choices"][0]["message"]["content"]
        if p == "ollama":
            data = _post(self.spec.base_url, timeout=600, json={
                "model": self.spec.model, "stream": False,
                "options": {**self.spec.sampling(), "seed": self.spec.seed},
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}]})
            return data["message"]["content"]
        raise LLMError(f"unknown provider {p}")

    def _log(self, agent_id, system, prompt, raw, out, source, err, secs):
        if not self.log_path:
            return
        rec = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "agent": agent_id, "model": self.spec.public(),
               "source": source, "error": err, "seconds": round(secs, 2),
               "system_chars": len(system), "prompt": prompt[:20000], "raw_response": raw,
               "parsed": _jsonable(out)}
        with _LOG_LOCK, open(self.log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, default=str) + "\n")


def _extract_json(text: str) -> dict:
    text = text.strip()
    m = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.S)
    if m:
        text = m.group(1)
    else:
        s, e = text.find("{"), text.rfind("}")
        if s < 0 or e < 0:
            raise LLMError("no JSON object in response")
        text = text[s:e + 1]
    obj = json.loads(text)
    if not isinstance(obj, dict):
        raise LLMError("response JSON is not an object")
    return obj


def _jsonable(x):
    try:
        json.dumps(x, default=str)
        return x
    except Exception:  # noqa: BLE001
        return str(x)
