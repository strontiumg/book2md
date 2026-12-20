# Contributing to book2md

Thank you for helping keep `book2md` small, honest, and portable across agents and IDEs.

## Ground Rules

1. **Zero runtime dependencies:** `scripts/book2md.py` must run on Python 3.9+ standard library only (no `pip` packages).
2. **Anti-hallucination first:** Never weaken `[illegible: ...]`, `unknown` metadata defaults, `Source Extract` vs. `Key Claims` separation, or `NO_MATCH` abstention.
3. **Keep `SKILL.md` lean:** Stay well under 500 lines; put detailed schemas or IDE snippets in `references/`.
4. **No secrets or private data:** Never commit API keys, `.env` files, personal machine paths (`/Users/...`), or copyrighted full-text scans.
5. **Cross-platform paths & bash 3.2:** Use POSIX forward slashes in Markdown links and keep `install.sh` compatible with macOS bash 3.2 and Linux bash.

## Checks Before Opening a Pull Request

```bash
python3 -m unittest discover -s tests -v
bash -n install.sh
```

Validate any new SVG in `assets/` as well-formed XML, and add or update unit tests for every behavior change to `scripts/book2md.py` or `install.sh`.
