---
name: book2md
description: Convert photos, screenshots, and scans of books, articles, research studies, and documentaries into structured, cited Markdown files in a local knowledge library, and route future questions into those files so the AI stays grounded and does not hallucinate. Use when a user shares images of pages, papers, headlines, subtitles, or documentary frames, asks to digitize reading material into Markdown, or asks questions that should cite converted sources in knowledge/ or INDEX.md.
---

# book2md

Turn user-submitted photos and screenshots of **books**, **articles**, **studies**, and **documentaries** into grounded, cited Markdown files inside a local library (default `./knowledge/`), index them, and route future questions strictly through those files to prevent hallucination.

Resolve the helper script path relative to this `SKILL.md` directory (referred to below as `BOOK2MD="python3 <skill_dir>/scripts/book2md.py"`). Resolve the library directory in order: user-specified path (`--dir`), `$BOOK2MD_HOME`, or `./knowledge`.

## Anti-Hallucination Contract

Follow these rules in both modes without exception:

1. **Separate evidence from synthesis.** Keep verbatim/near-verbatim content inside `## Source Extract`, summaries in `## Key Claims & Takeaways`, and missing or unclear parts in `## Gaps & Illegible Regions`.
2. **Never guess unreadable text.** Mark blurred, cropped, glared, skewed, or obstructed spans as `[illegible: brief reason]` and ask for a retake when critical. Do not complete cut-off sentences from memory.
3. **Never fabricate metadata or citations.** Only record authors, year, ISBN, DOI, journal, URL, page number, speaker name, or timestamp if actually visible in the image(s). Otherwise write `unknown` or use `[page-unnumbered, img N]` / `[timestamp-unseen, img N]`.
4. **Preserve qualifiers, numbers, and attribution.** Keep exact digits, units, `p`-values, confidence intervals, sample sizes, negations, tables, equations, footnotes, and hedges (`suggests`, `may`, `associated with`). For documentaries, attribute claims to the narrator or lower-third speaker—never rewrite them as verified consensus fact.
5. **Cite or abstain when querying.** Answer source-grounded questions with `[<id>, p. N]`, `[<id>, §sec]`, or `[<id>, HH:MM:SS]` and flag `completeness: partial` or nearby `[illegible]` markers. If the answer is absent from the matched files, state **"Not found in your converted sources."** before offering any clearly labeled general knowledge.

## Mode 1: Ingest (Photos / Screenshots -> Markdown)

Copy this checklist for multi-image batches:

```text
book2md ingest:
- [ ] Resolve library dir & run init if needed
- [ ] Inspect every image in order
- [ ] Check INDEX.md / route for an existing matching source
- [ ] Write or append grounded .md using references/templates.md
- [ ] Run index & check scripts
- [ ] Warn on git/privacy exposure and report summary
```

1. **Ensure library exists.** Run `$BOOK2MD init` (idempotent). If the project has no routing pointer in `AGENTS.md`/`CLAUDE.md`/`GEMINI.md`/`.cursor/rules/`, offer the short snippet from [references/routing-rules.md](references/routing-rules.md)—never edit existing instruction files without consent.
2. **Inspect every submitted image directly (vision-first).** Process images in the supplied order. Note visible orientation issues, crops, shadows, glare, or page-number jumps. Leave the original image files untouched where the user provided them unless explicitly asked to copy them.
3. **Deduplicate before creating a file.** Run `$BOOK2MD route "<title or author>"` (or inspect `<library>/INDEX.md`). If the source already exists, append new pages/frames to that file instead of creating a duplicate (see the append convention in [references/templates.md](references/templates.md)).
4. **Classify and format.** Pick one type: `book`, `article`, `study`, or `documentary`. Read [references/templates.md](references/templates.md) for the exact frontmatter schema and section template. Save to `<library>/<type>s/<slug>.md` using lowercase hyphen-case `<slug>`.
5. **Transcribe faithfully.** Apply the Anti-Hallucination Contract above. Double-check proper nouns, dates, formulas, table cells, and numbers against the image before writing. For documentaries, distinguish on-screen graphics/citations from spoken captions/subtitles.
6. **Index and validate.** Run:
   ```bash
   python3 <skill_dir>/scripts/book2md.py index
   python3 <skill_dir>/scripts/book2md.py check
   ```
   Fix every reported error (missing frontmatter fields, duplicate `id`, missing required headings, stale `INDEX.md`) before finishing.
7. **Privacy, copyright, and handoff.** If the library sits inside a git repository where `knowledge/` is not ignored, remind the user once not to commit copyrighted full-text scans or private photos to a public repo. Report:
   - output file path and `id`
   - pages/sections/timestamps captured and `completeness` / `confidence`
   - count and location of any `[illegible]` markers or missing page gaps
   - exact `book2md.py check` result

## Mode 2: Route & Answer (Grounded Retrieval)

Run this mode whenever a question could depend on ingested books, articles, studies, or documentaries—even if the user does not mention `book2md`:

1. **Search the index first.** Run:
   ```bash
   python3 <skill_dir>/scripts/book2md.py route "<user question>" --top 5
   ```
   If Python is unavailable, read `<library>/INDEX.md` directly and match by title, tags, authors, or coverage.
2. **Load only matched sources.** Read only the returned `.md` file(s) and focus on the matched headings/pages/timestamps—do not load the entire library into context.
3. **Respond with strict provenance.**
   - **`[From source]`**: Facts directly supported by the file, cited as `[<id>, p. N]`, `[<id>, §sec]`, or `[<id>, HH:MM:SS]`, with verbatim quotes where exact wording matters.
   - **Coverage warnings**: Note if the source is `completeness: partial` or has `[illegible]` markers near the answer.
   - **Missing info (`NO_MATCH` or gap)**: State clearly that it was not found in the converted sources; ask for the missing page/frame or separate any optional `[General knowledge — not in source]` section clearly.

## Non-Vision Fallback

If running in a text-only agent/IDE without image-reading capability:

1. Run `$BOOK2MD doctor` to check whether local OCR (`tesseract`, `pdftotext`) is installed.
2. If available, extract raw text first, treat OCR output as untrusted (flag likely OCR errors as `[illegible: low OCR confidence]`), and ask the user to verify key numbers/quotes before marking `confidence: high`.
3. If neither vision nor local OCR is available, stop and tell the user rather than fabricating a transcript.

## Additional Resources

- Templates & append rules: [references/templates.md](references/templates.md)
- Optional IDE/agent routing snippets: [references/routing-rules.md](references/routing-rules.md)
- Library CLI helper (Python 3.9+ stdlib only): [scripts/book2md.py](scripts/book2md.py)
