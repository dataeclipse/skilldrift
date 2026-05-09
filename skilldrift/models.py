from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class Surface:
    kind: str  # cursor | claude | codex
    path: Path


@dataclass(frozen=True, slots=True)
class ParsedDoc:
    surface: Surface
    slug: str
    frontmatter: dict
    body: str

    @property
    def description(self) -> str | None:
        desc = self.frontmatter.get("description")
        if desc is None:
            return None
        if isinstance(desc, str):
            return desc.strip() or None
        return str(desc)
