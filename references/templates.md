# `book2md` Source Templates

Use the matching template when creating a new source file under `<library>/<type>s/<slug>.md`. Keep metadata strictly grounded in what is visible in the submitted images; use `unknown` for missing fields rather than guessing.

## Common Frontmatter Fields

| Field | Format | Rule |
| --- | --- | --- |
| `id` | `lowercase-hyphen-slug` | Unique across the library (e.g., `thinking-fast-and-slow`). |
| `title` | quoted string | Exact visible title; use `unknown` if cropped out. |
| `type` | `book` \| `article` \| `study` \| `documentary` | Exact singular enum value. |
| `authors` | YAML list | Visible authors, directors, or creators; `[]` if not shown. |
| `year` | 4-digit year or `unknown` | Only when visible on the page, header, or credits. |
| `source_ref` | quoted string | Visible ISBN, DOI, journal, URL, series/episode, or `unknown`. |
| `coverage` | quoted string | Captured span (e.g., `pp. 12-15`, `§2-§3`, `00:04:10-00:18:45`). |
| `tags` | YAML list | 3-7 concise lowercase topic tags for routing. |
| `captured_at` | `YYYY-MM-DD` | Date of conversion. |
| `completeness` | `partial` \| `complete` | Default to `partial` unless the whole source was supplied. |
| `confidence` | `high` \| `medium` \| `low` | `high` = crisp/full; `medium` = minor glare/crops; `low` = heavy blur/missing text. |
| `images_seen` | integer | Total photos/frames inspected for this file so far. |

---

## Book Template (`books/<slug>.md`)

```markdown
---
id: book-slug
title: "Exact Book Title"
type: book
authors:
  - "Author Name"
year: unknown
source_ref: "ISBN or edition if visible, else unknown"
coverage: "pp. 12-14"
tags:
  - topic-one
  - topic-two
captured_at: 2026-01-15
completeness: partial
confidence: high
images_seen: 2
---

# Exact Book Title

## Source Extract

### p. 12 — Chapter or Section Heading (if visible)

Transcribe the visible body text faithfully, keeping paragraph breaks, headings, footnotes, and qualifiers intact. Mark unreadable spans as `[illegible: glare]` or `[illegible: cropped]`.

### p. 13

Continue page by page. Record visible page numbers exactly; use `[page-unnumbered, img 2]` when no page number appears.

## Key Claims & Takeaways

- Summarize only claims present in the Source Extract above, citing `[p. 12]`.

## Quotes

- "Exact verbatim quote copied from the image." [p. 12]

## Figures, Tables & Equations

- Describe charts/diagrams strictly from visible axes, labels, and numbers; reproduce tables in Markdown and equations in LaTeX only when legible. Use `None visible.` if absent.

## Gaps & Illegible Regions

- List every `[illegible: ...]`, cut-off margin, missing page jump (e.g., `p. 13 -> p. 16 missing`), or footnote reference whose text was not pictured. Write `None.` only when every image was crisp and complete.

## Verification Checklist

- [ ] Numbers, dates, names, and negations double-checked against source images
- [ ] No unpictured metadata (ISBN, year, author) guessed from memory
- [ ] `book2md.py index` and `book2md.py check` pass
```

---

## Article Template (`articles/<slug>.md`)

```markdown
---
id: article-slug
title: "Exact Article Headline"
type: article
authors:
  - "Byline Name"
year: unknown
source_ref: "Publication name, date, or URL if visible, else unknown"
coverage: "§1-§3"
tags:
  - topic-one
  - topic-two
captured_at: 2026-01-15
completeness: partial
confidence: high
images_seen: 1
---

# Exact Article Headline

## Source Extract

### §1 — Headline / Deck / Opening

Transcribe visible text verbatim, preserving pull-quotes, attributions, dates, and hyperlinks/URLs only when printed verbatim.

## Key Claims & Takeaways

- Grounded summary bullets referencing `[§1]`, `[§2]`, or `[p. N]`.

## Quotes

- "Exact verbatim quote." [§1]

## Figures, Tables & Equations

- Visible charts, captions, credits, or tables. Write `None visible.` if absent.

## Gaps & Illegible Regions

- Note cut-off sidebars, paywall truncations, cropped headers, or `[illegible: ...]` spans. Write `None.` if fully legible.

## Verification Checklist

- [ ] Headline, byline, date, and quoted numbers match the image
- [ ] No inferred URLs, sources, or conclusions outside the captured frame
- [ ] `book2md.py index` and `book2md.py check` pass
```

---

## Research Study Template (`studies/<slug>.md`)

```markdown
---
id: study-slug
title: "Exact Paper Title"
type: study
authors:
  - "First Author"
  - "Second Author"
year: unknown
source_ref: "Journal/preprint venue, volume, DOI if visible, else unknown"
coverage: "Abstract, Methods, Table 1 (pp. 1-4)"
tags:
  - topic-one
  - study-design
captured_at: 2026-01-15
completeness: partial
confidence: high
images_seen: 3
---

# Exact Paper Title

## Source Extract

### Abstract [p. 1]

Transcribe verbatim. Never alter p-values, confidence intervals, effect sizes, sample sizes (`n = ...`), units, or causal hedges ("associated with", "suggests", "may").

### Methods [p. 2]

Sample size, inclusion/exclusion criteria, controls, instruments, and analysis methods as pictured.

### Results & Limitations [p. 3]

Reported findings, null results, and author-stated limitations verbatim.

## Key Claims & Takeaways

- Distinguish correlational vs causal claims explicitly, citing `[p. N]` or `[Table 1]`.

## Quotes

- "Exact verbatim finding or limitation." [p. 3]

## Figures, Tables & Equations

Transcribe visible table headers, rows, units, footnotes, and sample sizes verbatim. Never interpolate missing chart values; mark unreadable bars/points `[illegible: chart resolution]`.

## Gaps & Illegible Regions

- Flag missing pages, cropped error bars, unseen Supplementary Material, or missing conflict-of-interest/funding sections. Write `None.` if all supplied pages are fully legible.

## Verification Checklist

- [ ] All statistics (`n`, `%`, `p`, `CI`, units) re-read digit-for-digit from images
- [ ] Hedges and limitations preserved without strengthening causal language
- [ ] `book2md.py index` and `book2md.py check` pass
```

---

## Documentary Template (`documentaries/<slug>.md`)

```markdown
---
id: documentary-slug
title: "Exact Documentary or Episode Title"
type: documentary
authors:
  - "Director / Host / Channel (if visible)"
year: unknown
source_ref: "Series, episode number, platform if visible, else unknown"
coverage: "00:04:10-00:18:45"
tags:
  - documentary
  - topic-one
captured_at: 2026-01-15
completeness: partial
confidence: medium
images_seen: 4
---

# Exact Documentary or Episode Title

## Source Extract

### [00:04:10] — Title Card / On-Screen Graphic

Record on-screen text, charts, lower-thirds (speaker name and stated role), and subtitles verbatim. Use `[timestamp-unseen, img 1]` if the player scrub bar is cropped out.

### [00:09:22] — Speaker: Name (Title Card Role)

- Subtitle/caption verbatim: "..."
- Visual/source cited on screen: e.g., graphic label or citation, or `none shown`.

## Key Claims & Takeaways

- Attribute every claim to the documentary or named speaker (e.g., "Narrator claims..." or "[Speaker] states..."), citing `[MM:SS]`. Do not present documentary claims as independently verified fact unless the source evidence is shown on screen.

## Quotes

- "Exact subtitle or title-card text." [00:09:22]

## Figures, Tables & Equations

- Visible maps, timelines, infographics, and labeled axes only. Write `None visible.` if absent.

## Gaps & Illegible Regions

- Note obscured subtitles, fast motion blur, unshown citations for dramatic stats, or missing timestamps. Write `None.` if crisp and timestamped.

## Verification Checklist

- [ ] Speaker attribution matches visible lower-thirds (not guessed voices/faces)
- [ ] Narrator claims remain attributed rather than rewritten as objective consensus
- [ ] `book2md.py index` and `book2md.py check` pass
```

---

## Appending New Pages or Frames to an Existing Source

When `book2md.py route` finds an existing file for the same book, article, study, or documentary:

1. Append new `### p. <N>`, `### §<sec>`, or `### [HH:MM:SS]` sections in order inside `## Source Extract`. Do not delete or rewrite earlier verified extracts unless correcting a typo against a clearer retake.
2. Add new summary bullets, quotes, tables/equations, and any new `[illegible: ...]` entries to their respective sections.
3. Update frontmatter: extend `coverage`, increment `images_seen`, keep `confidence` honest (lower it if the new batch is blurry), and set `completeness: complete` only when the user confirms the entire source is captured.
4. Re-run `book2md.py index` and `book2md.py check`.
