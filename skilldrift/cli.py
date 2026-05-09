from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from skilldrift import __version__
from skilldrift.compare import render_description_note, render_pair_diff
from skilldrift.discover import (
    discover,
    groups_with_drift,
    orphaned_surfaces,
    restrict_cross_editor,
    summarize_coverage,
)


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="skilldrift",
        description=(
            "Detect drifting instructions between Cursor rules (.mdc) and Claude/Codex skills (SKILL.md)."
        ),
    )
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subs = p.add_subparsers(dest="command", required=True)

    scan = subs.add_parser("scan", help="List discovered bundles and surfaces")
    scan.add_argument("root", nargs="?", default=".", type=Path)

    chk = subs.add_parser("check", help="Fail if drift is detected across matched bundles")
    chk.add_argument("root", nargs="?", default=".", type=Path)
    chk.add_argument(
        "--only-cross-editor",
        action="store_true",
        help="Only fail when the same slug appears in 2+ editor surfaces and disagrees.",
    )

    df = subs.add_parser("diff", help="Print unified diffs for drifting bundles")
    df.add_argument("root", nargs="?", default=".", type=Path)
    df.add_argument("--slug", help="Only inspect a single bundle slug")

    rep = subs.add_parser("report", help="Emit JSON diagnostics for CI/dashboards")
    rep.add_argument("root", nargs="?", default=".", type=Path)

    orphans = subs.add_parser(
        "orphans",
        help="List slugs that exist in only one file (potential missing mirrored skills)",
    )
    orphans.add_argument("root", nargs="?", default=".", type=Path)

    return p


def _print_scan(by_slug: dict) -> None:
    cov = summarize_coverage(by_slug)
    lines = []
    lines.append(
        f"Surfaces scanned: {', '.join(f'{k}={v}' for k, v in sorted(cov.items())) or '(none)'}"
    )
    lines.append("")
    for slug in sorted(by_slug.keys()):
        docs = by_slug[slug]
        refs = ", ".join(f"{d.surface.kind}:{d.surface.path}" for d in docs)
        lines.append(f"* {slug} -> {refs}")
    print("\n".join(lines))


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    root: Path = args.root

    if getattr(args, "command", "") != "report" and not root.exists():
        print(f"skilldrift: path not found: {root}", file=sys.stderr)
        return 2

    by_slug = discover(root)

    if args.command == "scan":
        _print_scan(by_slug)
        return 0

    if args.command == "orphans":
        o = orphaned_surfaces(by_slug)
        if not o:
            print("No orphan slugs detected.")
            return 0
        for slug, kinds in sorted(o.items()):
            print(f"{slug} -> only {'/'.join(kinds)}")
        return 0

    drift = groups_with_drift(by_slug)

    if args.command == "report":
        report = {
            "version": __version__,
            "root": str(root.resolve()),
            "coverage": summarize_coverage(by_slug),
            "count_bundles": len(by_slug),
            "slug_orphans": orphaned_surfaces(by_slug),
            "drifting_slugs": sorted(drift.keys()),
            "bundles": {
                slug: [
                    {"surface": d.surface.kind, "path": d.surface.path.as_posix()}
                    for d in docs
                ]
                for slug, docs in sorted(by_slug.items())
            },
        }
        print(json.dumps(report, indent=2))
        return 0

    if args.command == "diff":
        slug_filter: str | None = getattr(args, "slug", None)
        if slug_filter and slug_filter not in by_slug:
            print(f"Unknown slug '{slug_filter}'", file=sys.stderr)
            return 2

        mismatches = drift
        if slug_filter:
            mismatches = {k: v for k, v in mismatches.items() if k == slug_filter}

        if not mismatches:
            print("No drift detected.")
            return 0

        for slug, docs in sorted(mismatches.items()):
            note = render_description_note(docs)
            if note:
                print(f"## {slug}\n{note}\n")
            for i in range(len(docs)):
                for j in range(i + 1, len(docs)):
                    a, b = docs[i], docs[j]
                    blob = render_pair_diff(a, b)
                    if blob.strip():
                        print(f"## {slug}: {a.surface.kind} vs {b.surface.kind}\n{blob}")
        return 0

    if args.command == "check":
        flagged = drift
        if getattr(args, "only_cross_editor", False):
            flagged = restrict_cross_editor(flagged)

        if flagged:
            print("skilldrift: instruction drift detected in:", ", ".join(sorted(flagged.keys())))
            for slug, docs in sorted(flagged.items()):
                uniq = {_norm_snapshot(d) for d in docs}
                kind_list = ",".join(sorted({d.surface.kind for d in docs}))
                print(
                    f"  - {slug} (surfaces: {kind_list}; {len(docs)} files; "
                    f"{len(uniq)} distinct instruction payloads)"
                )
            return 1
        print("skilldrift: OK")
        return 0

    parser.error("unexpected command")


def _norm_snapshot(doc) -> tuple:
    fm_name = doc.frontmatter.get("name")
    fm_name_str = fm_name.strip() if isinstance(fm_name, str) else None
    return (fm_name_str, doc.description, doc.body)


def _run():
    raise SystemExit(main())


if __name__ == "__main__":
    _run()
