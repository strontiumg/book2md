# book2md

A cross-agent **Agent Skill** that converts photos, screenshots, and scans of **books**, **articles**, **research studies**, and **documentaries** into structured, cited Markdown files—so coding agents and AI IDEs retain grounded knowledge, cite exact pages or timestamps, and abstain instead of hallucinating.

- **Vision-first, zero dependencies**: Your multimodal agent transcribes images directly using strict anti-hallucination rules. The bundled helper (`scripts/book2md.py`) uses only the Python 3.9+ standard library.
- **One canonical skill for every agent**: Root-level `SKILL.md` layout compatible with Antigravity, Claude Code, Codex, Cursor, Gemini CLI, OpenCode, Windsurf, Copilot, and `npx skills`.
- **Automatic routing without bloat**: Stores Markdown under `./knowledge/` (overrideable via `BOOK2MD_HOME` or `--dir`), builds `./knowledge/INDEX.md`, and routes future questions only into the matching file(s).

## Anti-Hallucination Design

- Separates verbatim **`## Source Extract`**, synthesized **`## Key Claims & Takeaways`**, and **`## Gaps & Illegible Regions`**.
- Marks blurry, cropped, glared, or occluded text as `[illegible: reason]` rather than completing sentences from memory.
- Never invents ISBNs, DOIs, authors, years, URLs, page numbers, speaker names, or timestamps not visible in the submitted image(s).
- Preserves study hedges (`suggests`, `may`, `associated with`), statistics, units, tables, and documentary speaker attribution.
- Routes queries via `book2md.py route` and returns `NO_MATCH` when a topic is absent so the agent explicitly says *"Not found in your converted sources."*

## Install

### Option 1: `npx skills` (cross-agent CLI)

```bash
npx skills add strontiumg/book2md
```

### Option 2: Bundled installer (macOS / Linux / Git Bash / WSL)

Copies only the runtime skill payload (`SKILL.md`, `scripts/book2md.py`, `references/`, `LICENSE`) to `~/.agents/skills/book2md` and symlinks every detected agent/IDE skills directory on your machine (deduplicating aliased paths and refusing to overwrite non-symlink folders without `--force`):

```bash
git clone https://github.com/strontiumg/book2md.git
cd book2md
./install.sh
```

Useful flags:

```bash
./install.sh --dry-run            # preview targets without writing
./install.sh --target /custom/dir # change canonical install location
./install.sh --copy               # copy instead of symlink
./install.sh --force              # replace an existing non-symlink directory
./install.sh --uninstall          # remove installed copies/symlinks
```

### Option 3: Manual per-agent paths

Clone or copy `SKILL.md`, `scripts/`, `references/`, and `LICENSE` into the skills directory for your agent:

| Agent / IDE | Global skills path | Project skills path |
| --- | --- | --- |
| Universal (`npx skills`, Gemini CLI, etc.) | `~/.agents/skills/book2md` | `.agents/skills/book2md` |
| Antigravity | `~/.gemini/config/skills/book2md` | `.agents/skills/book2md` |
| Claude Code | `~/.claude/skills/book2md` | `.claude/skills/book2md` |
| Codex | `~/.codex/skills/book2md` | `.codex/skills/book2md` |
| Cursor | `~/.cursor/skills/book2md` | `.cursor/skills/book2md` |
| Gemini CLI | `~/.gemini/skills/book2md` | `.gemini/skills/book2md` |
| OpenCode | `~/.config/opencode/skills/book2md` | `.opencode/skills/book2md` |

On Windows (PowerShell):

```powershell
git clone https://github.com/strontiumg/book2md.git "$HOME\.agents\skills\book2md"
```

### Optional: Always-on Routing Snippet

Copy the short (under 10 lines) snippet for `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursor/rules/book2md.mdc`, `.github/copilot-instructions.md`, or `.windsurfrules` from [`references/routing-rules.md`](references/routing-rules.md). `install.sh` never edits your existing instruction files.

## Usage Examples

- **Book pages**: Attach photos and say *"Convert these book pages with book2md and add them to `./knowledge/`."*
- **Follow-up batch**: Attach the next chapter photos and say *"Append pages 24–31 to the same book in `./knowledge/`."*
- **Article screenshot**: *"Save this article screenshot using book2md and keep the printed publication metadata."*
- **Research paper**: *"Convert these study pages (Abstract, Methods, Table 1) with book2md—preserve exact p-values and sample sizes."*
- **Documentary frames**: *"Convert these documentary screenshots with book2md, keeping lower-third speaker attribution and timestamps."*
- **Grounded query**: *"Based on my converted notes, what sample size and limitations did the study report?"*

## CLI Helper (`scripts/book2md.py`)

Uses Python 3.9+ stdlib only (zero `pip` packages). Library path resolves as `--dir` -> `$BOOK2MD_HOME` -> `./knowledge`.

```bash
python3 ~/.agents/skills/book2md/scripts/book2md.py init              # create folders + INDEX.md
python3 ~/.agents/skills/book2md/scripts/book2md.py index             # rebuild INDEX.md
python3 ~/.agents/skills/book2md/scripts/book2md.py route "p-value"   # find matching notes & citations
python3 ~/.agents/skills/book2md/scripts/book2md.py check             # validate schema, ids, links, markers
python3 ~/.agents/skills/book2md/scripts/book2md.py check --strict    # also fail on warnings
python3 ~/.agents/skills/book2md/scripts/book2md.py doctor            # check Python + optional local OCR
```

All commands except `init` support `--json` for structured output (and `--dir <path>` overrides the library directory).

## Library Layout

```text
knowledge/
├── INDEX.md            # generated deterministically by book2md.py index
├── books/
├── articles/
├── studies/
└── documentaries/
```

## Repository Structure

```text
book2md/
├── SKILL.md
├── scripts/
│   └── book2md.py
├── references/
│   ├── templates.md
│   └── routing-rules.md
├── tests/
│   └── test_book2md.py
├── install.sh
├── .gitignore
├── LICENSE
└── README.md
```

## Privacy, Copyright, and Network Notes

- **No network calls or API keys** are made by `book2md` scripts; image reading uses whatever multimodal agent/IDE session you already run.
- **Original photos stay put**: `book2md` does not copy raw photos into `./knowledge/`.
- **Git safety**: Add `knowledge/` to `.gitignore` before committing in shared or public repositories if your notes contain copyrighted full-text scans or private documents.

## Running Tests

```bash
python3 -m unittest discover -s tests -v
bash -n install.sh
```

## License

[MIT](LICENSE)
