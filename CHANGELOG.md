# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-05-09

### Added

- CLI: `scan`, `check`, `diff`, `orphans`, `report` for Cursor rules, Claude Code skills, and Codex skills.
- Optional `skilldrift.toml` bundle manifest for mismatched paths.
- Example drift bundle under `examples/drift-demo/`.
- Smoke script `scripts/materialize_live_skills.py` for testing against public `SKILL.md` trees.
- CI workflow (pytest + drift-demo exit-code check).
- PyPI publish workflow on `v*` tags (trusted publishing).

