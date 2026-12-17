"""Load the texts in prompts/ - everything a model is told, kept out of the code.

    prompts.load("harness/primer", bodies=...)   # prompts/harness/primer.md

Two conventions (see prompts/README.md):

  * <!-- ... --> comments are notes for the people editing the prompt. They are
    stripped before a model sees the text.
  * {{name}} is a slot the code fills. load() refuses a text with a slot it was
    not given, or a value the text has no slot for.

A harness variant (wys/variants.py) may replace fragments: set_overrides()
maps a name to another file. The MCP server, a process of its own, gets the
map through the environment variable WYS_PROMPT_OVERRIDES (JSON), read here
on import - before it loads its tool descriptions.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

from .config import PROMPTS

_COMMENT_LINES = re.compile(r"^[ \t]*<!--.*?-->[ \t]*(?:\n|$)", re.DOTALL | re.MULTILINE)
_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
_SLOT = re.compile(r"\{\{(\w+)\}\}")


ENV = "WYS_PROMPT_OVERRIDES"
_OVERRIDES: dict[str, Path] = {k: Path(v) for k, v in json.loads(os.environ.get(ENV) or "{}").items()}


def set_overrides(overrides: dict[str, str | Path]) -> None:
    """Replace prompt fragments for this process: {"harness/tools/run": path}."""
    _OVERRIDES.clear()
    _OVERRIDES.update({k: Path(v) for k, v in overrides.items()})


def path(name: str) -> Path:
    return _OVERRIDES.get(name) or PROMPTS / f"{name}.md"


def load(name: str, **values) -> str:
    return load_file(path(name), label=f"prompts/{name}.md", **values)


def load_file(file: Path, label: str | None = None, **values) -> str:
    text = Path(file).read_text(encoding="utf-8")
    text = _COMMENT.sub("", _COMMENT_LINES.sub("", text)).strip()
    slots = set(_SLOT.findall(text))
    if slots != set(values):
        missing, extra = sorted(slots - set(values)), sorted(set(values) - slots)
        raise KeyError(f"{label or file}: slots not filled {missing}, values with no slot {extra}")
    return _SLOT.sub(lambda m: str(values[m.group(1)]), text)
