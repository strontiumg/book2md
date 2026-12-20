# Changelog

## v1.0.0 — 2026-12-20

Initial public release of `book2md`.

- **Core Skill (`SKILL.md`):** Vision-first transcription workflow for books, articles, research studies, and documentaries with strict anti-hallucination contract and `NO_MATCH` query abstention.
- **Templates & Routing Snippets (`references/`):** Dedicated frontmatter + Markdown templates for all four source types, multi-batch append convention, and optional ≤10-line snippets for `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursor/rules/book2md.mdc`, `.github/copilot-instructions.md`, and `.windsurfrules`.
- **Zero-Dependency CLI (`scripts/book2md.py`):** Python 3.9+ stdlib helper supporting `init`, `index`, `route`, `check` (`--strict`), `doctor`, and `--json`.
- **Cross-Agent Installer (`install.sh`):** Payload-only installer for macOS/Linux bash 3.2+ with symlink deduplication, `--dry-run`, `--copy`, `--force`, `--target`, and `--uninstall`.
- **Visual Brand Kit & Docs (`assets/`, `examples/`, `docs/`):** Editorial hero artwork, vector emblem, system architecture diagram, two-mode pipeline diagram, before/after anti-hallucination comparison, source-format overview, illustrative example study, and security/privacy guide.
- **CI (`.github/workflows/ci.yml`):** Automated test matrix across `ubuntu-latest` and `macos-latest` on Python `3.9` and `3.12`.
