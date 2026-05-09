# skilldrift

CLI that checks whether **Cursor** rules (`.cursor/rules/*.mdc`) and **Claude / Codex** skills (`SKILL.md` under `.claude/skills/` or `.codex/skills/`) **say the same thing**. If matched bundles diverge, `skilldrift check` exits non-zero (for CI).

## Install

```bash
pip install .
# dev
pip install -e ".[dev]"
```

## Usage

```bash
skilldrift scan .          # list matched bundles
skilldrift check .         # exit 1 if drift
skilldrift check . --only-cross-editor
skilldrift diff .
skilldrift orphans .
skilldrift report .        # JSON
```

Optional **`skilldrift.toml`** if paths do not share one slug:

```toml
[[bundles]]
logical = "api-style"
paths = [
  ".cursor/rules/custom.mdc",
  ".claude/skills/api-style/SKILL.md",
]
```

Example mismatch: **`examples/drift-demo/`**

```bash
skilldrift diff examples/drift-demo
```

## License

MIT
