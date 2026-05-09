from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from skilldrift.config import assign_slug, load_bundle_specs, parse_bundle_path
from skilldrift.models import ParsedDoc
from skilldrift.parse import parse_cursor_rule, parse_skill_md


def discover(root: Path) -> dict[str, list[ParsedDoc]]:
    root = root.resolve()
    bundles = load_bundle_specs(root)
    if bundles:
        out: dict[str, list[ParsedDoc]] = {}
        for logical_slug, paths in bundles:
            group: list[ParsedDoc] = []
            for p in paths:
                doc = parse_bundle_path(p, root)
                if doc:
                    group.append(assign_slug(doc, logical_slug))
            if group:
                out[logical_slug] = group
        return out

    by_slug: dict[str, list[ParsedDoc]] = defaultdict(list)

    cursor_dir = root / ".cursor" / "rules"
    if cursor_dir.is_dir():
        for p in sorted(cursor_dir.rglob("*.mdc")):
            doc = parse_cursor_rule(p.resolve(), root)
            if doc:
                by_slug[doc.slug].append(doc)

    claude_dir = root / ".claude" / "skills"
    if claude_dir.is_dir():
        for p in sorted(claude_dir.rglob("SKILL.md")):
            doc = parse_skill_md(p.resolve(), root, "claude")
            if doc:
                by_slug[doc.slug].append(doc)

    codex_dir = root / ".codex" / "skills"
    if codex_dir.is_dir():
        for p in sorted(codex_dir.rglob("SKILL.md")):
            doc = parse_skill_md(p.resolve(), root, "codex")
            if doc:
                by_slug[doc.slug].append(doc)

    return dict(by_slug)


def groups_with_drift(by_slug: dict[str, list[ParsedDoc]]) -> dict[str, list[ParsedDoc]]:
    flagged: dict[str, list[ParsedDoc]] = {}
    for slug, docs in sorted(by_slug.items()):
        if len(docs) < 2:
            continue
        norms = {_norm_pair(d) for d in docs}
        if len(norms) > 1:
            flagged[slug] = docs
    return flagged


def restrict_cross_editor(drift: dict[str, list[ParsedDoc]]) -> dict[str, list[ParsedDoc]]:
    filtered: dict[str, list[ParsedDoc]] = {}
    for slug, docs in drift.items():
        kinds = {d.surface.kind for d in docs}
        if len(kinds) >= 2:
            filtered[slug] = docs
    return filtered


def _norm_pair(doc: ParsedDoc) -> tuple[str | None, str]:
    desc = doc.description
    if desc is None and isinstance(doc.frontmatter.get("name"), str):
        desc = doc.frontmatter["name"].strip()
    return (desc, doc.body)


def orphaned_surfaces(by_slug: dict[str, list[ParsedDoc]]) -> dict[str, list[str]]:
    """Slug appears in only one editor surface."""
    orphans: dict[str, list[str]] = {}
    for slug, docs in sorted(by_slug.items()):
        surfaces = sorted({d.surface.kind for d in docs})
        if len(docs) == 1:
            orphans[slug] = surfaces
    return orphans


def summarize_coverage(by_slug: dict[str, list[ParsedDoc]]) -> dict[str, int]:
    counts: dict[str, int] = defaultdict(int)
    for docs in by_slug.values():
        for d in docs:
            counts[d.surface.kind] += 1
    return dict(counts)
