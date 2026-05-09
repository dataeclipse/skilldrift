from __future__ import annotations

import re
from pathlib import Path

import yaml

from skilldrift.models import ParsedDoc, Surface

_SLUG_CHARS = re.compile(r"[^a-z0-9]+")


def _slugify(part: str) -> str:
    s = part.strip().lower()
    s = _SLUG_CHARS.sub("-", s)
    return s.strip("-")


def split_frontmatter(text: str) -> tuple[dict, str]:
    raw = text.lstrip("\ufeff")
    if not raw.startswith("---"):
        return {}, raw

    lines = raw.splitlines()
    if len(lines) < 2:
        return {}, raw

    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break

    if end is None:
        return {}, raw

    fm_block = "\n".join(lines[1:end])
    body = "\n".join(lines[end + 1 :]).lstrip("\n")
    if not fm_block.strip():
        return {}, body

    data = yaml.safe_load(fm_block) or {}
    if not isinstance(data, dict):
        return {}, body
    return data, body


def parse_cursor_rule(path: Path, root: Path) -> ParsedDoc | None:
    path = path.resolve()
    root = root.resolve()
    slug = _slugify(path.stem)
    if not slug:
        return None
    text = path.read_text(encoding="utf-8")
    fm, body = split_frontmatter(text)
    surf = Surface("cursor", path.relative_to(root))
    return ParsedDoc(surface=surf, slug=slug, frontmatter=fm, body=_normalize(body))


def parse_skill_md(path: Path, root: Path, kind: str) -> ParsedDoc | None:
    path = path.resolve()
    root = root.resolve()
    if path.name != "SKILL.md":
        return None
    parent = path.parent.name
    slug = _slugify(parent)
    if not slug:
        return None
    text = path.read_text(encoding="utf-8")
    fm, body = split_frontmatter(text)

    fm_name = fm.get("name")
    if isinstance(fm_name, str) and fm_name.strip():
        name_slug = _slugify(fm_name.strip())
        if name_slug != slug:
            slug = name_slug

    surf = Surface(kind, path.relative_to(root))
    return ParsedDoc(surface=surf, slug=slug, frontmatter=fm, body=_normalize(body))


def _normalize(s: str) -> str:
    s = s.replace("\r\n", "\n").strip()
    s = re.sub(r"[ \t]+\n", "\n", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s
