"""Transport shim: the minimal surface of ``google.generativeai`` (nb 1/3/4) and ``google.genai``
(nb 5/6) that the notebooks call, backed by an :class:`~koa.notebook_port.llm.LlmClient`.

The notebook code asks for ``gemini-2.0-flash-lite``/``gemini-2.0-flash`` by name; the shim
records the requested name and sends the prompt to whichever client the run was configured
with (the reference stand-in or a model under test). Nothing else about the call changes: no
system prompt, no response schema, single user turn — as in the notebooks.
"""
from __future__ import annotations

import collections
import datetime
import hashlib
import json
import math
import os
import re
import time
import types
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from koa.notebook_port.llm import LlmCall, LlmClient

HERE = Path(__file__).resolve().parent


class _FinishReason:
    def __init__(self, name: str) -> None:
        self.name = name or "STOP"


class _Resp:
    """Looks like a google SDK response: ``.text`` and ``.candidates[0].finish_reason.name``."""

    def __init__(self, call: LlmCall) -> None:
        self.text = call.text
        self.candidates = [types.SimpleNamespace(finish_reason=_FinishReason(call.finish_reason),
                                                 content=types.SimpleNamespace(parts=[types.SimpleNamespace(text=call.text)]))]
        self.usage = call


class GenerationConfig(dict):
    """Stand-in for google.generativeai.types.GenerationConfig."""

    def __init__(self, temperature=None, max_output_tokens=None, **kw):
        super().__init__(temperature=temperature, max_output_tokens=max_output_tokens, **kw)


def _overrides(cfg) -> dict:
    if not cfg:
        return {}
    return {k: v for k, v in dict(cfg).items() if v is not None and k in ("temperature", "max_output_tokens")}


class _LegacyModel:
    def __init__(self, client: LlmClient, name: str) -> None:
        self._client, self.model_name = client, name

    def generate_content(self, prompt, generation_config=None, **_kw):
        return _Resp(self._client.generate(str(prompt), requested_model=self.model_name,
                                           overrides=_overrides(generation_config)))


def legacy_genai(client: LlmClient) -> types.SimpleNamespace:
    """``import google.generativeai as genai`` look-alike."""
    return types.SimpleNamespace(
        configure=lambda **_kw: None,
        GenerativeModel=lambda name="gemini-2.0-flash-lite", **_kw: _LegacyModel(client, name),
        types=types.SimpleNamespace(GenerationConfig=GenerationConfig),
    )


class _Models:
    def __init__(self, client: LlmClient) -> None:
        self._client = client

    def generate_content(self, model=None, contents=None, config=None, **_kw):
        return _Resp(self._client.generate(str(contents), requested_model=model, overrides=_overrides(config)))


def new_genai(client: LlmClient) -> types.SimpleNamespace:
    """``from google import genai`` look-alike (``genai.Client(api_key=...).models.generate_content``)."""
    return types.SimpleNamespace(Client=lambda api_key=None, **_kw: types.SimpleNamespace(models=_Models(client)))


def load_verbatim(module: str, client: LlmClient, *, sdk: str) -> dict[str, Any]:
    """Execute a generated ``_nbN_verbatim.py`` in a fresh namespace seeded with the notebook's
    own imports and the transport shim. Returns the namespace (functions, prompts, constants)."""
    ns: dict[str, Any] = {
        "__name__": f"koa.notebook_port.{module}",
        # The notebook code reads the key from os.environ only to hand it to the SDK; the shim
        # ignores it (the LlmClient reads the real key itself), so the notebook code sees a
        # placeholder and the real key never enters its namespace.
        "os": types.SimpleNamespace(environ={"GOOGLE_API_KEY": "via-koa-shim", "GEMINI_API_KEY": "via-koa-shim"},
                                    path=os.path), "re": re, "json": json, "time": time, "math": math, "hashlib": hashlib,
        "datetime": datetime, "collections": collections, "Path": Path,
        "Counter": Counter, "defaultdict": defaultdict,
        "Dict": Dict, "List": List, "Optional": Optional, "Tuple": Tuple, "Any": Any,
        "GenerationConfig": GenerationConfig,
    }
    if sdk == "legacy":
        ns["genai"] = legacy_genai(client)
    else:
        ns["genai"] = new_genai(client)
    if module == "_nb5_verbatim":
        import yaml  # noqa: F401  (notebook 5 imports yaml + jsonschema)
        from jsonschema import Draft202012Validator, validate
        ns.update(yaml=yaml, Draft202012Validator=Draft202012Validator, validate=validate)
    src = (HERE / f"{module}.py").read_text(encoding="utf-8")
    exec(compile(src, str(HERE / f"{module}.py"), "exec"), ns)
    return ns
