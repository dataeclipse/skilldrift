# skilldrift

[![PyPI version](https://img.shields.io/pypi/v/skilldrift.svg)](https://pypi.org/project/skilldrift/)
[![Python versions](https://img.shields.io/pypi/pyversions/skilldrift.svg)](https://pypi.org/project/skilldrift/)
[![CI](https://img.shields.io/github/actions/workflow/status/OWNER/skilldrift/ci.yml?branch=main&label=ci)](https://github.com/OWNER/skilldrift/actions/workflows/ci.yml)

**Stop your AI editors from disagreeing with each other.**

Converters can copy a skill from Claude → Cursor (or the other way around), but real teams usually end up with **two living sources of truth** that slowly diverge. `skilldrift` is a tiny CLI that scans the places those instructions actually live and **fails CI** when the same logical bundle drifts apart.

> **After you create your GitHub repo**, replace **`OWNER`** in the CI badge URL above with your username or organization (or delete that badge until then).

## What it checks

- **Cursor**: `.cursor/rules/**/*.mdc`
- **Claude Code**: `.claude/skills/*/SKILL.md`
- **Codex**: `.codex/skills/*/SKILL.md`

Files are matched by **slug**:

- Cursor: the rule filename (`foo-bar.mdc` → `foo-bar`)
- Claude/Codex: the skill folder name, or the `name` field in frontmatter when it disagrees with the folder

When two or more matched files exist and their normalized **description + body** differ, `skilldrift check` exits non-zero.

## Install

From PyPI (after your first release):

```bash
pip install skilldrift
```

From a checkout:

```bash
pip install .
# or, during development
pip install -e ".[dev]"
```

## Example session

`scan` lists every matched bundle and which editor surface it came from:

```text
$ skilldrift scan examples/drift-demo

Surfaces scanned: claude=1, cursor=1

* api-style -> cursor:.cursor/rules/api-style.mdc, claude:.claude/skills/api-style/SKILL.md
```

`check` is the CI gate (exit code **1** when drift exists):

```text
$ skilldrift check examples/drift-demo
skilldrift: instruction drift detected in: api-style
  - api-style (surfaces: claude,cursor; 2 files; 2 distinct instruction payloads)
```

`diff` shows a unified diff of the instruction bodies (exit **0** — it only reports):

```text
$ skilldrift diff examples/drift-demo
## api-style: cursor vs claude
--- cursor:.cursor/rules/api-style.mdc (body)
+++ claude:.claude/skills/api-style/SKILL.md (body)
@@ -1,2 +1,2 @@
 ...
```

## Commands

```bash
# Human-readable inventory
skilldrift scan .

# CI gate (fails on drift)
skilldrift check .

# Only fail when the same slug is present in 2+ editor surfaces
skilldrift check . --only-cross-editor

# Unified diffs for debugging
skilldrift diff .

# Slugs that only exist once (often a missing mirror)
skilldrift orphans .

# JSON for dashboards / GitHub Actions summaries
skilldrift report .
```

## Optional manifest for messy repositories

If your Cursor filename cannot match the Claude folder slug, add `skilldrift.toml` at the repo root:

```toml
[[bundles]]
logical = "api-style"
paths = [
  ".cursor/rules/custom-name.mdc",
  ".claude/skills/api-style/SKILL.md",
]
```

When this file is present, **only** the listed paths participate (auto-discovery is disabled).

## Try the demo drift

This repository ships a deliberately mismatched pair under `examples/drift-demo/`:

```bash
skilldrift diff examples/drift-demo
```

## Test with real upstream skills (no Claude/Codex apps)

Skills are plain files. Shallow-clone a public pack, materialize into `.claude/skills` + `.cursor/rules`, then run `skilldrift`:

```bash
git clone --depth 1 https://github.com/addyosmani/agent-skills.git _download_skills
# If the folder already exists: git -C _download_skills pull --ff-only
python scripts/materialize_live_skills.py
# Optional custom output path:
# python scripts/materialize_live_skills.py path/to/out
python -m skilldrift check _skilldrift_live
```

Expect **`code-simplification` to fail** (intentional drift marker) and **`test-driven-development` to pass**.

## GitHub Actions (example)

```yaml
- uses: actions/setup-python@v5
  with:
    python-version: "3.12"
- run: pip install skilldrift
- run: skilldrift check .
```

## Publishing & releases

See [RELEASING.md](RELEASING.md) for PyPI trusted publishing, tagging, and the GitHub `pypi` environment.

## Why this exists

There are already format converters and skill linters. What was missing (in a single, boring tool) is **multi-surface drift detection** tuned for the way polyglot agent setups evolve in real repositories.

## License

MIT
