#!/usr/bin/env python3
"""Zero-dependency CLI helper for book2md knowledge libraries (Python 3.9+ stdlib)."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

VALID_TYPES = ("book", "article", "study", "documentary")
TYPE_DIRS = ("books", "articles", "studies", "documentaries")
VALID_COMPLETENESS = ("partial", "complete")
VALID_CONFIDENCE = ("high", "medium", "low")
REQUIRED_KEYS = ("id", "title", "type", "captured_at", "completeness", "confidence")
REQUIRED_HEADINGS = ("Source Extract", "Gaps & Illegible Regions")
STOPWORDS = frozenset(
    {
        "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for", "of",
        "with", "by", "from", "as", "is", "are", "was", "were", "be", "been", "being",
        "that", "this", "these", "those", "it", "its", "what", "which", "who", "how",
        "when", "where", "why", "do", "does", "did", "can", "could", "should", "would",
        "my", "your", "our", "their", "about", "into", "over", "under", "have",
        "has", "had", "not", "no", "say", "says", "said", "me", "us", "you",
    }
)
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
ILLEGIBLE_RE = re.compile(r"\[illegible\b", re.IGNORECASE)
CITATION_RE = re.compile(
    r"(?:\bp{1,2}\.\s*\d+|§\s*\w+|\b\d{1,2}:\d{2}(?::\d{2})?\b|\bimg\s+\d+)",
    re.IGNORECASE,
)
PLACEHOLDER_RE = re.compile(r"\b(?:TODO|TBD)\b")
INDEX_LINK_RE = re.compile(r"\]\(([^)#]+\.md)\)")
TOKEN_RE = re.compile(r"[a-z0-9]+")


@dataclass
class DocRecord:
    path: Path
    rel_path: str
    meta: dict[str, Any] = field(default_factory=dict)
    body: str = ""
    error: str | None = None


def resolve_library(cli_dir: str | None) -> Path:
    raw = cli_dir or os.environ.get("BOOK2MD_HOME") or "knowledge"
    return Path(raw).expanduser().resolve()


def _strip_inline_comment(value: str) -> str:
    in_quote: str | None = None
    escaped = False
    for idx, ch in enumerate(value):
        if escaped:
            escaped = False
            continue
        if ch == "\\" and in_quote == '"':
            escaped = True
            continue
        if ch in ('"', "'"):
            if in_quote == ch:
                in_quote = None
            elif in_quote is None:
                in_quote = ch
        elif ch == "#" and in_quote is None and (idx == 0 or value[idx - 1].isspace()):
            return value[:idx].rstrip()
    return value.strip()


def _unquote(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
        inner = value[1:-1]
        if value[0] == '"':
            inner = inner.replace('\\"', '"').replace("\\\\", "\\")
        else:
            inner = inner.replace("''", "'")
        return inner
    return value


def _split_inline_list(raw: str) -> list[str]:
    inner = raw[1:-1].strip()
    if not inner:
        return []
    items: list[str] = []
    buf: list[str] = []
    in_quote: str | None = None
    escaped = False
    for ch in inner:
        if escaped:
            buf.append(ch)
            escaped = False
            continue
        if ch == "\\" and in_quote == '"':
            buf.append(ch)
            escaped = True
            continue
        if ch in ('"', "'"):
            if in_quote == ch:
                in_quote = None
            elif in_quote is None:
                in_quote = ch
            buf.append(ch)
        elif ch == "," and in_quote is None:
            token = "".join(buf).strip()
            if token:
                items.append(_unquote(token))
            buf = []
        else:
            buf.append(ch)
    if in_quote is not None:
        raise ValueError(f"Unclosed quote in inline list: {raw}")
    tail = "".join(buf).strip()
    if tail:
        items.append(_unquote(tail))
    return items


def _parse_scalar(raw: str) -> Any:
    val = _strip_inline_comment(raw)
    if not val:
        return ""
    if val.startswith("[") and val.endswith("]"):
        return _split_inline_list(val)
    if val.startswith("[") or val.endswith("]"):
        raise ValueError(f"Malformed inline list: {val}")
    if (val[0] in ('"', "'")) and (len(val) < 2 or val[-1] != val[0]):
        raise ValueError(f"Unclosed quote in value: {val}")
    unquoted = _unquote(val)
    if val[0] not in ('"', "'") and re.fullmatch(r"\d+", unquoted):
        return int(unquoted)
    return unquoted


def parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    if not normalized.startswith("---\n"):
        raise ValueError("Missing opening YAML frontmatter delimiter '---'")
    end_idx = normalized.find("\n---", 4)
    if end_idx == -1:
        raise ValueError("Missing closing YAML frontmatter delimiter '---'")
    after = end_idx + 4
    if after < len(normalized) and normalized[after] != "\n":
        raise ValueError("Closing '---' delimiter must be on its own line")
    header = normalized[4:end_idx]
    body = normalized[after + 1 :] if after < len(normalized) else ""

    meta: dict[str, Any] = {}
    current_list_key: str | None = None
    for lineno, line in enumerate(header.split("\n"), start=2):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if re.match(r"^\s*-\s*", line):
            if current_list_key is None:
                raise ValueError(f"Unexpected list item at line {lineno}: {stripped}")
            item_raw = _strip_inline_comment(re.sub(r"^\s*-\s*", "", line, count=1))
            if (item_raw and item_raw[0] in ('"', "'")) and (
                len(item_raw) < 2 or item_raw[-1] != item_raw[0]
            ):
                raise ValueError(f"Unclosed quote in list item at line {lineno}: {item_raw}")
            meta[current_list_key].append(_unquote(item_raw))
            continue
        if ":" not in line:
            raise ValueError(f"Invalid frontmatter entry at line {lineno}: {stripped}")
        key, raw_val = line.split(":", 1)
        key = key.strip()
        if not key or not re.fullmatch(r"[A-Za-z0-9_-]+", key):
            raise ValueError(f"Invalid frontmatter key at line {lineno}: {key!r}")
        if not _strip_inline_comment(raw_val):
            meta[key] = []
            current_list_key = key
        else:
            meta[key] = _parse_scalar(raw_val)
            current_list_key = None
    return meta, body


def iter_source_files(lib: Path) -> list[Path]:
    if not lib.exists():
        return []
    files: list[Path] = []
    for path in lib.rglob("*.md"):
        if not path.is_file():
            continue
        rel = path.relative_to(lib)
        # Skip generated index/readme files and hidden directories.
        if any(part.startswith(".") for part in rel.parts):
            continue
        if len(rel.parts) == 1 and rel.name.lower() in ("index.md", "readme.md"):
            continue
        files.append(path)
    return sorted(files, key=lambda p: p.relative_to(lib).as_posix())


def load_docs(lib: Path) -> list[DocRecord]:
    docs: list[DocRecord] = []
    for path in iter_source_files(lib):
        rel_path = path.relative_to(lib).as_posix()
        try:
            text = path.read_text(encoding="utf-8")
            meta, body = parse_frontmatter(text)
            docs.append(DocRecord(path=path, rel_path=rel_path, meta=meta, body=body))
        except Exception as exc:  # report per-file cleanly instead of crashing batch
            docs.append(DocRecord(path=path, rel_path=rel_path, error=str(exc)))
    return docs


def _cell(value: Any) -> str:
    if isinstance(value, list):
        text = ", ".join(str(x) for x in value)
    else:
        text = "" if value is None else str(value)
    return text.replace("\n", " ").replace("|", r"\|").strip()


def _extract_headings(body: str) -> list[tuple[int, str]]:
    headings: list[tuple[int, str]] = []
    for line in body.splitlines():
        m = HEADING_RE.match(line)
        if m:
            headings.append((len(m.group(1)), m.group(2).strip()))
    return headings


def _section_content(body: str, target_heading: str) -> str | None:
    lines = body.splitlines()
    start_level: int | None = None
    collected: list[str] = []
    target_cf = target_heading.casefold()
    for line in lines:
        m = HEADING_RE.match(line)
        if m:
            level = len(m.group(1))
            title = m.group(2).strip().casefold()
            if start_level is None:
                if title == target_cf:
                    start_level = level
                continue
            if level <= start_level:
                break
        if start_level is not None:
            collected.append(line)
    if start_level is None:
        return None
    return "\n".join(collected).strip()


def _render_index(docs: list[DocRecord]) -> str:
    valid = [d for d in docs if d.error is None]
    valid.sort(key=lambda d: (str(d.meta.get("type", "")), str(d.meta.get("id", d.rel_path))))
    today = date.today().isoformat()
    lines = [
        "# Knowledge Library Index",
        "",
        "Generated by `book2md.py index`. Do not edit rows manually; update source files and rebuild.",
        "",
        f"- Total sources: {len(valid)}",
        f"- Last indexed: {today}",
        "",
    ]
    if not valid:
        lines.append("No sources converted yet.")
        lines.append("")
        return "\n".join(lines)
    lines.extend(
        [
            "| ID | Type | Title | Authors | Coverage | Tags | Confidence | Completeness | Illegible | File |",
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    for doc in valid:
        m = doc.meta
        illegible_count = len(ILLEGIBLE_RE.findall(doc.body))
        lines.append(
            "| "
            + " | ".join(
                [
                    _cell(m.get("id", "")),
                    _cell(m.get("type", "")),
                    _cell(m.get("title", "")),
                    _cell(m.get("authors", [])),
                    _cell(m.get("coverage", "")),
                    _cell(m.get("tags", [])),
                    _cell(m.get("confidence", "")),
                    _cell(m.get("completeness", "")),
                    str(illegible_count),
                    f"[{doc.rel_path}]({doc.rel_path})",
                ]
            )
            + " |"
        )
    lines.append("")
    return "\n".join(lines)


def _tokenize(text: str) -> list[str]:
    tokens: list[str] = []
    seen: set[str] = set()
    for tok in TOKEN_RE.findall(text.lower()):
        if len(tok) < 2 or tok in STOPWORDS or tok in seen:
            continue
        seen.add(tok)
        tokens.append(tok)
    return tokens


def _token_matches(qtok: str, words: list[str]) -> bool:
    for w in words:
        if qtok == w:
            return True
        if len(qtok) >= 4 and len(w) >= 4 and (w.startswith(qtok) or qtok.startswith(w)):
            return True
    return False


def cmd_init(args: argparse.Namespace) -> int:
    lib = resolve_library(getattr(args, "dir", None))
    created: list[str] = []
    for sub in TYPE_DIRS:
        folder = lib / sub
        if not folder.exists():
            folder.mkdir(parents=True, exist_ok=True)
            created.append(f"{sub}/")
    index_path = lib / "INDEX.md"
    if not index_path.exists():
        index_path.write_text(_render_index([]), encoding="utf-8")
        created.append("INDEX.md")
    if created:
        print(f"Initialized {lib} (created: {', '.join(created)})")
    else:
        print(f"Already initialized: {lib}")
    return 0


def cmd_index(args: argparse.Namespace) -> int:
    lib = resolve_library(getattr(args, "dir", None))
    if not lib.exists():
        print(f"ERROR: library directory does not exist: {lib} (run 'init' first)", file=sys.stderr)
        return 1
    docs = load_docs(lib)
    errors = [{"file": d.rel_path, "error": d.error} for d in docs if d.error]
    index_path = lib / "INDEX.md"
    index_path.write_text(_render_index(docs), encoding="utf-8")
    valid_count = len(docs) - len(errors)
    payload = {
        "library": str(lib),
        "index_file": str(index_path),
        "indexed": valid_count,
        "errors": errors,
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"Indexed {valid_count} source(s) into {index_path}")
        for err in errors:
            print(f"ERROR [{err['file']}]: {err['error']}", file=sys.stderr)
    return 1 if errors else 0


def cmd_route(args: argparse.Namespace) -> int:
    lib = resolve_library(getattr(args, "dir", None))
    qtokens = _tokenize(args.query)
    if not lib.exists() or not qtokens:
        payload = {"library": str(lib), "query": args.query, "matches": []}
        if args.json:
            print(json.dumps(payload, indent=2))
        else:
            print("NO_MATCH")
        return 0

    # ponytail: O(n) scan over Markdown files is sub-second for personal libraries
    # (hundreds of docs). Upgrade to SQLite FTS5 if library exceeds ~5,000 documents.
    docs = load_docs(lib)
    matches: list[dict[str, Any]] = []
    for doc in docs:
        if doc.error:
            continue
        m = doc.meta
        id_words = TOKEN_RE.findall(str(m.get("id", "")).lower())
        title_words = TOKEN_RE.findall(str(m.get("title", "")).lower())
        tag_val = m.get("tags", [])
        tag_text = " ".join(tag_val) if isinstance(tag_val, list) else str(tag_val)
        tag_words = TOKEN_RE.findall(tag_text.lower())
        author_val = m.get("authors", [])
        author_text = " ".join(author_val) if isinstance(author_val, list) else str(author_val)
        author_words = TOKEN_RE.findall(author_text.lower())
        headings = [h for _, h in _extract_headings(doc.body)]
        heading_words = TOKEN_RE.findall(" ".join(headings).lower())

        score = 0.0
        matched_tokens: set[str] = set()
        for qtok in qtokens:
            hit = False
            if _token_matches(qtok, id_words) or _token_matches(qtok, title_words):
                score += 6.0
                hit = True
            if _token_matches(qtok, tag_words):
                score += 4.0
                hit = True
            if _token_matches(qtok, author_words):
                score += 3.5
                hit = True
            if _token_matches(qtok, heading_words):
                score += 2.0
                hit = True
            if hit:
                matched_tokens.add(qtok)

        current_heading = ""
        excerpts: list[dict[str, str]] = []
        body_hits = 0
        for line in doc.body.splitlines():
            hm = HEADING_RE.match(line)
            if hm:
                current_heading = hm.group(2).strip()
                continue
            stripped = line.strip()
            if not stripped:
                continue
            line_words = TOKEN_RE.findall(stripped.lower())
            line_matched = [qt for qt in qtokens if _token_matches(qt, line_words)]
            if line_matched:
                matched_tokens.update(line_matched)
                body_hits += 1
                if len(excerpts) < 3:
                    snippet = stripped if len(stripped) <= 180 else stripped[:177] + "..."
                    excerpts.append({"heading": current_heading, "snippet": snippet})
        score += min(body_hits, 6) * 1.2

        if score < 1.2:
            continue
        # Require stronger relative coverage for multi-word queries so unrelated words don't noise-match.
        if len(qtokens) >= 2 and len(matched_tokens) == 1 and score < 4.0:
            continue

        matches.append(
            {
                "id": m.get("id", ""),
                "type": m.get("type", ""),
                "title": m.get("title", ""),
                "file": doc.rel_path,
                "coverage": m.get("coverage", ""),
                "completeness": m.get("completeness", ""),
                "confidence": m.get("confidence", ""),
                "illegible_count": len(ILLEGIBLE_RE.findall(doc.body)),
                "score": round(score, 2),
                "matched_tokens": sorted(matched_tokens),
                "excerpts": excerpts,
            }
        )

    matches.sort(key=lambda item: (-item["score"], item["id"]))
    matches = matches[: max(1, args.top)]
    payload = {"library": str(lib), "query": args.query, "matches": matches}
    if args.json:
        print(json.dumps(payload, indent=2))
        return 0
    if not matches:
        print("NO_MATCH")
        return 0
    for item in matches:
        flags: list[str] = []
        if item["completeness"] == "partial":
            flags.append("partial")
        if item["illegible_count"] > 0:
            flags.append(f"{item['illegible_count']} illegible")
        if item["confidence"] in ("low", "medium"):
            flags.append(f"confidence:{item['confidence']}")
        flag_str = f" [{', '.join(flags)}]" if flags else ""
        print(
            f"- {item['id']} ({item['type']}, score={item['score']}){flag_str}: "
            f"{item['title']} -> {item['file']} (coverage: {item['coverage'] or 'unspecified'})"
        )
        for ex in item["excerpts"]:
            loc = f"[{ex['heading']}] " if ex["heading"] else ""
            print(f"    {loc}{ex['snippet']}")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    lib = resolve_library(getattr(args, "dir", None))
    if not lib.exists():
        print(f"ERROR: library directory does not exist: {lib}", file=sys.stderr)
        return 1
    docs = load_docs(lib)
    errors: list[str] = []
    warnings: list[str] = []
    seen_ids: dict[str, str] = {}
    illegible_total = 0

    for doc in docs:
        if doc.error:
            errors.append(f"{doc.rel_path}: {doc.error}")
            continue
        m = doc.meta
        for key in REQUIRED_KEYS:
            val = m.get(key)
            if val is None or (isinstance(val, str) and not val.strip()):
                errors.append(f"{doc.rel_path}: missing required frontmatter key '{key}'")
        doc_id = str(m.get("id", "")).strip()
        if doc_id:
            if not SLUG_RE.match(doc_id):
                errors.append(f"{doc.rel_path}: invalid id '{doc_id}' (use lowercase hyphen-case)")
            elif doc_id in seen_ids:
                errors.append(f"{doc.rel_path}: duplicate id '{doc_id}' (already used by {seen_ids[doc_id]})")
            else:
                seen_ids[doc_id] = doc.rel_path
        doc_type = str(m.get("type", "")).strip()
        if doc_type and doc_type not in VALID_TYPES:
            errors.append(f"{doc.rel_path}: invalid type '{doc_type}' (expected one of {', '.join(VALID_TYPES)})")
        captured_at = str(m.get("captured_at", "")).strip()
        if captured_at and not DATE_RE.match(captured_at):
            errors.append(f"{doc.rel_path}: invalid captured_at '{captured_at}' (expected YYYY-MM-DD)")
        comp = str(m.get("completeness", "")).strip()
        if comp and comp not in VALID_COMPLETENESS:
            errors.append(f"{doc.rel_path}: invalid completeness '{comp}'")
        conf = str(m.get("confidence", "")).strip()
        if conf and conf not in VALID_CONFIDENCE:
            errors.append(f"{doc.rel_path}: invalid confidence '{conf}'")

        for key, val in m.items():
            if isinstance(val, str) and PLACEHOLDER_RE.search(val):
                warnings.append(f"{doc.rel_path}: placeholder marker in frontmatter '{key}'")

        for heading in REQUIRED_HEADINGS:
            section = _section_content(doc.body, heading)
            if section is None:
                errors.append(f"{doc.rel_path}: missing required heading '## {heading}'")
            elif heading == "Source Extract" and not section.strip():
                warnings.append(f"{doc.rel_path}: '## Source Extract' is empty")

        if not CITATION_RE.search(doc.body):
            warnings.append(f"{doc.rel_path}: no page, section, timestamp, or image citation markers found")
        illegible_total += len(ILLEGIBLE_RE.findall(doc.body))

    index_path = lib / "INDEX.md"
    if not index_path.exists():
        if docs:
            warnings.append("INDEX.md is missing (run 'book2md.py index')")
    else:
        index_text = index_path.read_text(encoding="utf-8")
        indexed_links = set(INDEX_LINK_RE.findall(index_text))
        valid_paths = {d.rel_path for d in docs if d.error is None}
        for rel in sorted(valid_paths - indexed_links):
            warnings.append(f"INDEX.md is stale: missing entry for {rel}")
        for link in sorted(indexed_links - valid_paths):
            warnings.append(f"INDEX.md has broken link: {link}")

    payload = {
        "library": str(lib),
        "documents": len(docs),
        "illegible_markers": illegible_total,
        "errors": errors,
        "warnings": warnings,
        "ok": not errors and (not args.strict or not warnings),
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(
            f"Checked {len(docs)} source(s) in {lib} "
            f"(errors: {len(errors)}, warnings: {len(warnings)}, illegible: {illegible_total})"
        )
        for msg in errors:
            print(f"ERROR: {msg}", file=sys.stderr)
        for msg in warnings:
            print(f"WARNING: {msg}", file=sys.stderr)
        if payload["ok"]:
            print("OK")
    return 0 if payload["ok"] else 1


def cmd_doctor(args: argparse.Namespace) -> int:
    lib = resolve_library(getattr(args, "dir", None))
    docs = load_docs(lib) if lib.exists() else []
    payload = {
        "python": sys.version.split()[0],
        "python_ok": sys.version_info >= (3, 9),
        "library": str(lib),
        "library_exists": lib.exists(),
        "index_exists": (lib / "INDEX.md").exists(),
        "documents": len(docs),
        "optional_ocr": {
            "tesseract": shutil.which("tesseract"),
            "pdftotext": shutil.which("pdftotext"),
        },
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"Python: {payload['python']} ({'OK' if payload['python_ok'] else 'need >= 3.9'})")
        print(f"Library: {payload['library']} (exists={payload['library_exists']}, index={payload['index_exists']}, docs={payload['documents']})")
        print(f"Optional local OCR: tesseract={payload['optional_ocr']['tesseract'] or 'not installed'}, pdftotext={payload['optional_ocr']['pdftotext'] or 'not installed'}")
    return 0 if payload["python_ok"] else 1


def build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument(
        "--dir",
        default=argparse.SUPPRESS,
        help="Library directory (defaults to $BOOK2MD_HOME or ./knowledge)",
    )

    parser = argparse.ArgumentParser(
        prog="book2md.py",
        description="Manage, index, route, and validate a book2md grounded Markdown library.",
        parents=[common],
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", parents=[common], help="Create library directories and INDEX.md")
    p_init.set_defaults(func=cmd_init)

    p_index = sub.add_parser("index", parents=[common], help="Rebuild INDEX.md from source files")
    p_index.add_argument("--json", action="store_true", help="Emit JSON output")
    p_index.set_defaults(func=cmd_index)

    p_route = sub.add_parser("route", parents=[common], help="Find relevant sources for a query")
    p_route.add_argument("query", help="Search query or user question")
    p_route.add_argument("--top", type=int, default=5, help="Maximum matches to return")
    p_route.add_argument("--json", action="store_true", help="Emit JSON output")
    p_route.set_defaults(func=cmd_route)

    p_check = sub.add_parser("check", parents=[common], help="Validate frontmatter, headings, and index")
    p_check.add_argument("--strict", action="store_true", help="Treat warnings as failures")
    p_check.add_argument("--json", action="store_true", help="Emit JSON output")
    p_check.set_defaults(func=cmd_check)

    p_doctor = sub.add_parser("doctor", parents=[common], help="Check Python, library, and optional OCR")
    p_doctor.add_argument("--json", action="store_true", help="Emit JSON output")
    p_doctor.set_defaults(func=cmd_doctor)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
