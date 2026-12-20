<div align="center">

<img src="assets/hero-photo.jpg" alt="book2md — open book, printed paper, article card, and documentary frame scanned into clean structured Markdown slabs" width="100%" />

<br />

<img src="assets/book2md-icon.svg" alt="book2md emblem" width="76" height="76" />

# book2md

**Grounded photo-to-Markdown knowledge skill for AI agents and AI IDEs.**

*Turn photos of books, articles, studies, and documentaries into cited Markdown — so your AI retains real knowledge and abstains instead of hallucinating.*

[![License: MIT](https://img.shields.io/badge/License-MIT-10b981.svg)](LICENSE)
[![CI](https://github.com/strontiumg/book2md/actions/workflows/ci.yml/badge.svg)](https://github.com/strontiumg/book2md/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.9%2B%20Stdlib-3b82f6.svg)](scripts/book2md.py)
[![Sources](https://img.shields.io/badge/Templates-4%20Source%20Types-f59e0b.svg)](references/templates.md)
[![Dependencies](https://img.shields.io/badge/Runtime%20Deps-Zero-06b6d4.svg)](SKILL.md)
[![Agents](https://img.shields.io/badge/Agents-7%2B%20Supported-6366f1.svg)](references/routing-rules.md)

[Install](#install) · [Architecture](#architecture) · [Anti-Hallucination](#anti-hallucination) · [Formats](#four-source-formats) · [CLI](#cli-helper) · [Docs](#documentation)

</div>

---

## Why book2md?

Pasting page photos into chat produces fluent summaries that vanish next session, mix memory with source text, and invent missing details. **`book2md`** turns them into a durable, verified local library:

| Pillar | What It Enforces |
| :--- | :--- |
| **Evidence vs. Synthesis** | Separates verbatim `Source Extract`, summarized `Key Claims`, and `Gaps & Illegible Regions`. |
| **Zero Silent Guessing** | Marks blur, glare, or crops as `[illegible: reason]` and missing metadata as `unknown`. |
| **Exact Provenance** | Anchors notes with `[p. N]`, `[§sec]`, `[Table 1]`, or `[HH:MM:SS]` and preserves hedges. |
| **Scoped Routing** | Queries `./knowledge/INDEX.md` first, loads only matched files, and returns `NO_MATCH` if absent. |
| **Zero Dependencies** | Vision-first `SKILL.md` plus a Python 3.9+ stdlib helper — no API keys, servers, or `pip` installs. |

---

## Install

### Option 1 — `npx skills` (Fastest)

```bash
npx skills add strontiumg/book2md
```

### Option 2 — Bundled Installer (macOS / Linux / WSL)

Copies only the runtime payload (`SKILL.md`, `scripts/`, `references/`, `LICENSE`) into `~/.agents/skills/book2md` and symlinks every detected agent directory (deduplicating aliased paths):

```bash
git clone https://github.com/strontiumg/book2md.git
cd book2md
./install.sh
```

<details>
<summary><strong>Installer flags</strong></summary>

```bash
# Preview actions without writing
./install.sh --dry-run

# Custom canonical install location
./install.sh --target /custom/path

# Copy instead of symlink
./install.sh --copy

# Replace an existing non-symlink directory
./install.sh --force

# Remove installed copies and symlinks
./install.sh --uninstall
```

</details>

### Option 3 — Manual Per-Agent Paths

Copy `SKILL.md`, `scripts/`, `references/`, and `LICENSE` to your host's global skills folder:

| Agent / IDE | Global skills path |
| :--- | :--- |
| **Universal / `npx skills`** | `~/.agents/skills/book2md` |
| **Antigravity** | `~/.gemini/config/skills/book2md` |
| **Claude Code** | `~/.claude/skills/book2md` |
| **Codex** | `~/.codex/skills/book2md` |
| **Cursor** | `~/.cursor/skills/book2md` |
| **Gemini CLI** | `~/.gemini/skills/book2md` |
| **OpenCode** | `~/.config/opencode/skills/book2md` |

<details>
<summary><strong>Project-local paths &amp; Windows PowerShell</strong></summary>

Use `.agents/skills/book2md` (universal / Antigravity), `.claude/skills/book2md`, `.codex/skills/book2md`, `.cursor/skills/book2md`, `.gemini/skills/book2md`, or `.opencode/skills/book2md`.

Windows (PowerShell):

```powershell
$dst = "$HOME\.agents\skills\book2md"
git clone https://github.com/strontiumg/book2md.git $dst
```

</details>

> **Optional always-on routing:** `install.sh` never edits your existing instruction files. To make an agent check `./knowledge/INDEX.md` automatically, copy a ≤10-line snippet from [`references/routing-rules.md`](references/routing-rules.md) for `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursor/rules/book2md.mdc`, `.github/copilot-instructions.md`, or `.windsurfrules`.

---

## Architecture

<p align="center">
  <img src="assets/architecture-diagram.svg" alt="book2md grounded knowledge architecture diagram" width="100%" />
</p>

### Two-Mode Execution Pipeline

<p align="center">
  <img src="assets/workflow-pipeline.svg" alt="book2md Mode 1 Ingest and Mode 2 Route execution pipeline" width="100%" />
</p>

---

## Anti-Hallucination

<p align="center">
  <img src="assets/anti-hallucination-shield.svg" alt="Comparison between raw chat summary hallucinations and book2md grounded output" width="100%" />
</p>

### Honest Capability Matrix

| Layer | Status | Details |
| :--- | :--- | :--- |
| **Core Skill (`SKILL.md`)** | **Live** | Vision-first ingest & query contract |
| **4 Source Templates** | **Live** | Book, article, study, documentary schemas |
| **CLI (`book2md.py`)** | **Live** | Stdlib `init`, `index`, `route`, `check`, `doctor` |
| **Cross-Agent Installer** | **Live** | macOS bash 3.2+ / Linux with dedupe |
| **CI Test Matrix** | **Live** | Ubuntu & macOS · Python 3.9 & 3.12 |
| **Local OCR Fallback** | **Optional** | Detects `tesseract` / `pdftotext` only |
| **Cloud / Vector DB** | **Non-Goal** | Local Markdown files only; zero network |

---

## Four Source Formats

<p align="center">
  <img src="assets/source-types-grid.svg" alt="book2md templates for books, articles, research studies, and documentaries" width="100%" />
</p>

### Example Prompts

- **Book pages:** *"Convert these book pages with `book2md` and add them to `./knowledge/`."*
- **Append batch:** *"Append pages 24–31 to the same book in `./knowledge/`."*
- **Article:** *"Save this article screenshot using `book2md`, keeping only printed metadata."*
- **Research study:** *"Convert Abstract, Methods, and Table 1 with `book2md` — keep exact `p`-values and `n`."*
- **Documentary:** *"Convert these frames with `book2md`, preserving timestamps and lower-third attribution."*
- **Grounded query:** *"From my converted sources, what sample size and limitations were reported?"*

<details>
<summary><strong>Preview a grounded output file (<code>examples/sample-study.md</code>)</strong></summary>

<br />

- Separates verbatim `Abstract [p. 1]` and `Table 1 [p. 2]` from takeaways.
- Keeps hedges intact: *"associated with"* instead of *"causes"*.
- Marks glare explicitly: `[illegible: glare on CI bracket]`.
- Leaves cropped header fields as `unknown` instead of inventing a DOI or year.
- Passes `book2md.py check --strict`. See the full file at [`examples/sample-study.md`](examples/sample-study.md).

</details>

---

## CLI Helper

Uses Python 3.9+ standard library only. Library path resolves as `--dir` → `$BOOK2MD_HOME` → `./knowledge`.

```bash
B2M="python3 ~/.agents/skills/book2md/scripts/book2md.py"

# Create library folders & INDEX.md
$B2M init

# Rebuild deterministic INDEX.md
$B2M index

# Find matching files & citations
$B2M route "slow-wave sleep"

# Validate schema, IDs, headings & index
$B2M check --strict

# Check Python & optional local OCR
$B2M doctor
```

Every command except `init` accepts `--json` for structured output (and `--dir <path>` overrides the target library).

```text
knowledge/
├── INDEX.md         # auto-generated
├── books/
├── articles/
├── studies/
└── documentaries/
```

---

## Privacy, Copyright & Limitations

- **Zero network calls or API keys** inside `book2md`; image reading runs inside your own agent or IDE session.
- **Raw photos stay put** and are not duplicated into `./knowledge/`.
- **Git safety:** Keep `knowledge/` in `.gitignore` if your notes contain copyrighted scans or private records.
- **Routing scale:** Linear scan over Markdown files is sub-second for personal libraries (hundreds of docs); large multi-thousand-doc corpora would benefit from SQLite FTS5.
- **Non-vision hosts:** If an agent cannot read images and neither `tesseract` nor `pdftotext` is installed, `book2md` stops and reports it rather than guessing text.

---

## Documentation

| File | Description |
| :--- | :--- |
| [SKILL.md](SKILL.md) | Canonical skill instructions & grounding rules |
| [references/templates.md](references/templates.md) | Templates for all 4 source types & append rules |
| [references/routing-rules.md](references/routing-rules.md) | Optional ≤10-line IDE routing snippets |
| [examples/sample-study.md](examples/sample-study.md) | Illustrative grounded study note |
| [docs/SECURITY.md](docs/SECURITY.md) | Privacy, copyright & untrusted-input policy |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Ground rules & PR verification checks |
| [CHANGELOG.md](CHANGELOG.md) | Release history |
| [LICENSE](LICENSE) | MIT License |

<details>
<summary><strong>Repository Structure &amp; Local Tests</strong></summary>

```text
book2md/
├── SKILL.md
├── scripts/book2md.py
├── references/
│   ├── templates.md
│   └── routing-rules.md
├── examples/sample-study.md
├── assets/
│   ├── hero-photo.jpg
│   ├── book2md-icon.svg
│   ├── architecture-diagram.svg
│   ├── workflow-pipeline.svg
│   ├── anti-hallucination-shield.svg
│   └── source-types-grid.svg
├── docs/SECURITY.md
├── tests/test_book2md.py
├── .github/workflows/ci.yml
├── install.sh
├── CONTRIBUTING.md
├── CHANGELOG.md
└── LICENSE
```

```bash
python3 -m unittest discover -s tests -v
bash -n install.sh
```

</details>

---

<div align="center">
  <sub>Zero external dependencies · Vision-first · Grounded &amp; citable · <a href="LICENSE">MIT License</a></sub>
</div>
