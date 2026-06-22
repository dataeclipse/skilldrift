from __future__ import annotations

from pathlib import Path

from skilldrift.discover import discover, groups_with_drift, summarize_coverage


def test_readme_drift_demo_is_discoverable() -> None:
    demo = Path(__file__).parents[1] / "examples" / "drift-demo"

    found = discover(demo)
    drift = groups_with_drift(found)

    assert "api-style" in drift
    assert summarize_coverage(found) == {"claude": 1, "codex": 1, "cursor": 1}


def test_detects_cross_editor_drift(tmp_path: Path) -> None:
    cursor = tmp_path / ".cursor" / "rules"
    claude = tmp_path / ".claude" / "skills" / "api-style"
    cursor.mkdir(parents=True)
    claude.mkdir(parents=True)

    (cursor / "api-style.mdc").write_text(
        "---\ndescription: REST handler rules\n---\nAlways return JSON errors.",
        encoding="utf-8",
    )
    (claude / "SKILL.md").write_text(
        "---\nname: api-style\ndescription: REST handler rules\n---\nAlways return plain text errors.",
        encoding="utf-8",
    )

    found = discover(tmp_path)
    assert "api-style" in found
    drift = groups_with_drift(found)
    assert "api-style" in drift


def test_no_false_positive_when_matching(tmp_path: Path) -> None:
    cursor = tmp_path / ".cursor" / "rules"
    claude = tmp_path / ".claude" / "skills" / "lint"
    cursor.mkdir(parents=True)
    claude.mkdir(parents=True)

    body = "Run ruff with the repo config."
    (cursor / "lint.mdc").write_text(
        f"---\ndescription: Linting\n---\n{body}",
        encoding="utf-8",
    )
    (claude / "SKILL.md").write_text(
        f"---\nname: lint\ndescription: Linting\n---\n{body}",
        encoding="utf-8",
    )

    found = discover(tmp_path)
    assert groups_with_drift(found) == {}


def test_orphan_slug_when_only_cursor(tmp_path: Path) -> None:
    cursor = tmp_path / ".cursor" / "rules"
    cursor.mkdir(parents=True)
    (cursor / "solo.mdc").write_text(
        "---\ndescription: Only here\n---\nBody.",
        encoding="utf-8",
    )
    from skilldrift.discover import orphaned_surfaces

    assert orphaned_surfaces(discover(tmp_path)) == {"solo": ["cursor"]}
