"""Build a disposable tree from downloaded `skills/<slug>/SKILL.md` repos."""

from __future__ import annotations

import argparse
from pathlib import Path

import yaml


def split_frontmatter(text: str) -> tuple[dict, str]:
    raw = text.lstrip("\ufeff")
    if not raw.startswith("---"):
        return {}, raw
    chunks = raw.split("---", 2)
    if len(chunks) < 3:
        return {}, raw
    fm = yaml.safe_load(chunks[1]) or {}
    body = chunks[2].lstrip("\n")
    return (fm if isinstance(fm, dict) else {}), body


def write_bundle(
    *,
    download_skills: Path,
    out_root: Path,
    slug: str,
    drift: bool,
) -> None:
    src = download_skills / slug / "SKILL.md"
    text = src.read_text(encoding="utf-8")
    fm, body = split_frontmatter(text)
    desc = fm.get("description", "")
    if not isinstance(desc, str):
        desc = str(desc)

    cl_dir = out_root / ".claude" / "skills" / slug
    cl_dir.mkdir(parents=True, exist_ok=True)
    (cl_dir / "SKILL.md").write_text(text, encoding="utf-8")

    cursor_dir = out_root / ".cursor" / "rules"
    cursor_dir.mkdir(parents=True, exist_ok=True)

    body_cursor = body
    if drift:
        body_cursor = body.replace("simplify", "simplify (DRIFT_MARKER)", 1)

    desc_block = yaml.safe_dump(
        {"description": desc},
        default_flow_style=False,
        allow_unicode=True,
        sort_keys=False,
    ).strip()

    mdc = "---\n" + desc_block + "\n---\n\n" + body_cursor
    (cursor_dir / f"{slug}.mdc").write_text(mdc, encoding="utf-8")


def main() -> None:
    repo = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(
        description="Copy real SKILL.md trees into .claude/skills + .cursor/rules for skilldrift smoke tests.",
    )
    parser.add_argument(
        "out_dir",
        nargs="?",
        default=None,
        help="Output directory (default: <repo>/_skilldrift_live)",
    )
    args = parser.parse_args()

    dl = repo / "_download_skills" / "skills"
    out = Path(args.out_dir).resolve() if args.out_dir else (repo / "_skilldrift_live")

    if not dl.is_dir():
        raise SystemExit(
            f"Missing {dl}.\n"
            "Clone once (from repo root):\n"
            "  git clone --depth 1 https://github.com/addyosmani/agent-skills.git _download_skills\n"
            "If _download_skills already exists, update it instead:\n"
            "  git -C _download_skills pull --ff-only"
        )

    if out.exists():
        import shutil

        shutil.rmtree(out)

    # Aligned copy of a real upstream skill
    write_bundle(download_skills=dl, out_root=out, slug="test-driven-development", drift=False)
    # Same layout, intentional one-line drift marker
    write_bundle(download_skills=dl, out_root=out, slug="code-simplification", drift=True)

    print(out.resolve())


if __name__ == "__main__":
    main()
