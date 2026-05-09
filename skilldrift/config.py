from __future__ import annotations

from pathlib import Path

import tomllib

from skilldrift.models import ParsedDoc, Surface
from skilldrift.parse import parse_cursor_rule, parse_skill_md, _slugify


def load_bundle_specs(root: Path) -> list[tuple[str, list[Path]]] | None:
    root = root.resolve()
    for name in ("skilldrift.toml", ".skilldrift.toml"):
        p = root / name
        if not p.is_file():
            continue
        data = tomllib.loads(p.read_text(encoding="utf-8"))
        bundles_raw = data.get("bundle") or data.get("bundles")
        if bundles_raw is None:
            continue
        if not isinstance(bundles_raw, list):
            continue
        out: list[tuple[str, list[Path]]] = []
        for b in bundles_raw:
            if not isinstance(b, dict):
                continue
            logical = b.get("logical") or b.get("name") or b.get("id")
            paths = b.get("paths") or b.get("files")
            if not isinstance(logical, str) or not isinstance(paths, list):
                continue
            resolved: list[Path] = []
            for item in paths:
                if isinstance(item, str):
                    cand = (root / item).resolve()
                    if cand.is_file():
                        resolved.append(cand)
            if logical.strip() and resolved:
                slug = _slugify(logical.strip())
                if slug:
                    out.append((slug, resolved))
        return out if out else None
    return None


def parse_bundle_path(path: Path, root: Path) -> ParsedDoc | None:
    path = path.resolve()
    root = root.resolve()
    parts_low = tuple(x.lower() for x in path.parts)

    if path.suffix.lower() == ".mdc" and "cursor" in parts_low:
        return parse_cursor_rule(path, root)

    if path.name == "SKILL.md" and ".claude" in parts_low and "skills" in parts_low:
        return parse_skill_md(path, root, "claude")

    if path.name == "SKILL.md" and ".codex" in parts_low and "skills" in parts_low:
        return parse_skill_md(path, root, "codex")

    return None


def assign_slug(doc: ParsedDoc, slug: str) -> ParsedDoc:
    return ParsedDoc(surface=doc.surface, slug=slug, frontmatter=doc.frontmatter, body=doc.body)
