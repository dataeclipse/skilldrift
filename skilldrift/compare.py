from __future__ import annotations

import difflib

from skilldrift.models import ParsedDoc


def render_pair_diff(a: ParsedDoc, b: ParsedDoc, context: int = 3) -> str:
    lines = difflib.unified_diff(
        a.body.splitlines(),
        b.body.splitlines(),
        fromfile=f"{a.surface.kind}:{a.surface.path.as_posix()} (body)",
        tofile=f"{b.surface.kind}:{b.surface.path.as_posix()} (body)",
        n=context,
        lineterm="",
    )
    buf = "\n".join(lines)
    if buf:
        buf += "\n"
    return buf


def render_description_note(docs: list[ParsedDoc]) -> str | None:
    pairs = [(d.surface.kind, d.description) for d in docs]
    unique = {(k, v.strip() if isinstance(v, str) else None) for k, v in pairs}
    if len(unique) <= 1:
        return None

    rows = []
    for d in docs:
        desc = d.description
        rows.append(f"  [{d.surface.kind}] {desc!r}")
    return "Descriptions differ:\n" + "\n".join(rows)
