# Optional Routing Rules for Other Agents & IDEs

Copy **one** snippet below into a project's instruction file so agents automatically check `./knowledge/INDEX.md` before answering questions that may be covered by your converted books, articles, studies, or documentaries.

Always merge with user consent—never overwrite an existing instruction file. Replace `./knowledge/` if you store your library at a custom `BOOK2MD_HOME` path.

---

## `AGENTS.md` (Codex, Antigravity, OpenCode, generic agents)

```markdown
## Grounded Knowledge Routing (book2md)
- When a question may relate to books, articles, studies, or documentaries the user captured, check `./knowledge/INDEX.md` first (or run `book2md.py route "<query>"`) and read only matched files.
- Cite `[id, p. N]`, `[id, §sec]`, or `[id, HH:MM:SS]`. If absent from `./knowledge/`, say so explicitly before offering clearly labeled general knowledge.
- When the user submits photos/screenshots of reading material or documentaries, activate the `book2md` skill to convert them into grounded Markdown instead of summarizing from memory.
```

## `CLAUDE.md` (Claude Code)

```markdown
## Grounded Knowledge Routing (book2md)
- Before answering questions that may depend on ingested books, articles, studies, or documentaries, read `./knowledge/INDEX.md` (or run `python3 ~/.agents/skills/book2md/scripts/book2md.py route "<query>"`) and load only matched files.
- Cite `[id, p. N]`, `[id, §sec]`, or `[id, HH:MM:SS]`; never extrapolate beyond the captured text without labeling it as general knowledge.
- Use the `book2md` skill whenever photos or screenshots of books, articles, studies, or documentaries are provided.
```

## `GEMINI.md` (Gemini CLI / Antigravity)

```markdown
## Grounded Knowledge Routing (book2md)
- Route factual queries covering the user's captured books, articles, studies, or documentaries through `./knowledge/INDEX.md` before answering.
- Cite exact `[id, p. N]`, `[id, §sec]`, or `[id, HH:MM:SS]` markers and flag `[illegible]` spans or `completeness: partial`.
- Invoke the `book2md` skill to convert submitted page/frame photos into grounded Markdown files.
```

## `.cursor/rules/book2md.mdc` (Cursor)

```markdown
---
description: Route source-grounded questions to ./knowledge/ and convert book/article/study/documentary photos via book2md
alwaysApply: true
---
Check `./knowledge/INDEX.md` before answering questions about books, articles, studies, or documentaries the user captured; load only matched `.md` files and cite `[id, p. N]` / `[id, §sec]` / `[id, HH:MM:SS]`. State clearly when a fact is not in `./knowledge/`. Use the `book2md` skill for submitted photos/screenshots.
```

## `.github/copilot-instructions.md` (GitHub Copilot)

```markdown
## Grounded Knowledge Routing (book2md)
Check `./knowledge/INDEX.md` first for questions about captured books, articles, studies, or documentaries; read only matched files, cite `[id, p. N]` / `[id, §sec]` / `[id, HH:MM:SS]`, and explicitly mark anything not present in `./knowledge/` as general knowledge. Use the `book2md` skill to convert submitted photos/screenshots into Markdown.
```

## `.windsurfrules` (Windsurf)

```markdown
Check `./knowledge/INDEX.md` before answering questions that may depend on captured books, articles, studies, or documentaries. Read only matched files, cite `[id, p. N]` / `[id, §sec]` / `[id, HH:MM:SS]`, and state when a claim is missing from `./knowledge/` rather than guessing. Use the `book2md` skill for submitted photos or screenshots.
```
