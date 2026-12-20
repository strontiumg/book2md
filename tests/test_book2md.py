#!/usr/bin/env python3
"""Stdlib test suite for book2md CLI, SKILL.md integrity, and install.sh."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "scripts" / "book2md.py"
INSTALLER = REPO_ROOT / "install.sh"

BOOK_DOC = """---
id: deep-work
title: "Deep Work: Rules for Focused Success"
type: book
authors:
  - "Cal Newport"
year: 2016
source_ref: "unknown"
coverage: "pp. 12-13"
tags: [focus, attention, productivity]
captured_at: 2026-01-15
completeness: partial
confidence: high
images_seen: 2
---

# Deep Work: Rules for Focused Success

## Source Extract

### p. 12 — Rule #1

Focus without distraction on a cognitively demanding task [illegible: glare].

### p. 13

Attention residue slows switching between tasks.

## Key Claims & Takeaways

- Deep work enables hard skill acquisition [p. 12].

## Gaps & Illegible Regions

- One glared word on p. 12.
"""

STUDY_DOC = """---
id: sleep-consolidation-2024
title: "Sleep & Memory Consolidation | Pilot Study"
type: study
authors: ["Müller, A.", "Patel, R."]
year: 2024
source_ref: "doi:10.1000/example"
coverage: "Abstract, Results (pp. 1-2)"
tags:
  - neuroscience
  - sleep
  - memory
captured_at: 2026-02-01
completeness: complete
confidence: medium
images_seen: 2
---

# Sleep & Memory Consolidation | Pilot Study

## Source Extract

### Abstract [p. 1]

In a randomized cohort (n = 84), slow-wave sleep was associated with higher recall (p = 0.03).

## Key Claims & Takeaways

- Higher recall correlated with slow-wave sleep; causal mechanism remains untested [p. 1].

## Gaps & Illegible Regions

- None.
"""

ARTICLE_DOC = """---
id: quiet-interfaces
title: 'Calm Interfaces: Notes on Design'
type: article
authors: ["Sample Author"]
year: unknown
source_ref: "Example Magazine"
coverage: "§1"
tags: [design, ux]
captured_at: 2026-03-10
completeness: partial
confidence: high
images_seen: 1
---

# Calm Interfaces: Notes on Design

## Source Extract

### §1 — Opening

Interfaces that minimize chrome reduce cognitive load during reading.

## Gaps & Illegible Regions

- None.
"""

DOC_FILM = """---
id: grid-shift-ep1
title: "The Grid Shift — Episode 1"
type: documentary
authors: ["Host Name (lower-third)"]
year: unknown
source_ref: "Ep. 1"
coverage: "00:04:10-00:06:00"
tags: [energy, grid, storage]
captured_at: 2026-04-02
completeness: partial
confidence: medium
images_seen: 2
---

# The Grid Shift — Episode 1

## Source Extract

### [00:04:10] — Narrator

Subtitle verbatim: "Grid-scale batteries doubled capacity over two years."

## Gaps & Illegible Regions

- On-screen source footnote too small to read [illegible: low resolution].
"""


def run_cli(*args: str, cwd: Path | None = None, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=cwd,
        env=env,
        text=True,
        capture_output=True,
    )


class TestBook2MdCLI(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.lib = Path(self.tmp.name) / "knowledge"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _populate(self) -> None:
        self.assertEqual(run_cli("--dir", str(self.lib), "init").returncode, 0)
        (self.lib / "books" / "deep-work.md").write_text(BOOK_DOC, encoding="utf-8")
        (self.lib / "studies" / "sleep-consolidation-2024.md").write_text(STUDY_DOC, encoding="utf-8")
        (self.lib / "articles" / "quiet-interfaces.md").write_text(ARTICLE_DOC, encoding="utf-8")
        (self.lib / "documentaries" / "grid-shift-ep1.md").write_text(DOC_FILM, encoding="utf-8")

    def test_init_idempotent_and_empty_library(self) -> None:
        r1 = run_cli("--dir", str(self.lib), "init")
        self.assertEqual(r1.returncode, 0, r1.stderr)
        for sub in ("books", "articles", "studies", "documentaries"):
            self.assertTrue((self.lib / sub).is_dir())
        self.assertTrue((self.lib / "INDEX.md").is_file())

        r2 = run_cli("init", "--dir", str(self.lib))
        self.assertEqual(r2.returncode, 0)
        self.assertIn("Already initialized", r2.stdout)

        rc = run_cli("--dir", str(self.lib), "check", "--strict", "--json")
        self.assertEqual(rc.returncode, 0, rc.stdout + rc.stderr)
        self.assertTrue(json.loads(rc.stdout)["ok"])

        rr = run_cli("--dir", str(self.lib), "route", "attention residue")
        self.assertEqual(rr.returncode, 0)
        self.assertEqual(rr.stdout.strip(), "NO_MATCH")

    def test_env_var_library_resolution(self) -> None:
        env = dict(os.environ, BOOK2MD_HOME=str(self.lib))
        r = run_cli("init", env=env)
        self.assertEqual(r.returncode, 0)
        self.assertTrue((self.lib / "INDEX.md").is_file())

    def test_index_and_check_all_four_types(self) -> None:
        self._populate()
        ri = run_cli("--dir", str(self.lib), "index", "--json")
        self.assertEqual(ri.returncode, 0, ri.stderr)
        data = json.loads(ri.stdout)
        self.assertEqual(data["indexed"], 4)
        self.assertEqual(data["errors"], [])

        index_md = (self.lib / "INDEX.md").read_text(encoding="utf-8")
        self.assertIn("Müller, A.", index_md)
        self.assertIn(r"Sleep & Memory Consolidation \| Pilot Study", index_md)
        self.assertIn("[books/deep-work.md](books/deep-work.md)", index_md)
        self.assertIn("[documentaries/grid-shift-ep1.md](documentaries/grid-shift-ep1.md)", index_md)
        self.assertNotIn("\\books\\", index_md)

        rc = run_cli("--dir", str(self.lib), "check", "--strict", "--json")
        self.assertEqual(rc.returncode, 0, rc.stdout + rc.stderr)
        check_data = json.loads(rc.stdout)
        self.assertEqual(check_data["documents"], 4)
        self.assertEqual(check_data["illegible_markers"], 2)
        self.assertEqual(check_data["errors"], [])
        self.assertEqual(check_data["warnings"], [])

    def test_route_ranking_warnings_and_no_match(self) -> None:
        self._populate()
        run_cli("--dir", str(self.lib), "index")

        r_book = run_cli("--dir", str(self.lib), "route", "attention residue distraction", "--json")
        self.assertEqual(r_book.returncode, 0)
        matches = json.loads(r_book.stdout)["matches"]
        self.assertEqual(matches[0]["id"], "deep-work")
        self.assertEqual(matches[0]["illegible_count"], 1)
        self.assertEqual(matches[0]["completeness"], "partial")
        self.assertTrue(any("p. 13" in ex["heading"] for ex in matches[0]["excerpts"]))

        r_study = run_cli("--dir", str(self.lib), "route", "slow-wave sleep p 0.03", "--json")
        self.assertEqual(json.loads(r_study.stdout)["matches"][0]["id"], "sleep-consolidation-2024")

        r_doc = run_cli("--dir", str(self.lib), "route", "grid batteries doubled", "--json")
        doc_match = json.loads(r_doc.stdout)["matches"][0]
        self.assertEqual(doc_match["id"], "grid-shift-ep1")
        self.assertTrue(any("00:04:10" in ex["heading"] for ex in doc_match["excerpts"]))

        r_miss = run_cli("--dir", str(self.lib), "route", "quantum chromodynamics lattice", "--json")
        self.assertEqual(json.loads(r_miss.stdout)["matches"], [])
        r_miss_txt = run_cli("--dir", str(self.lib), "route", "quantum chromodynamics lattice")
        self.assertEqual(r_miss_txt.stdout.strip(), "NO_MATCH")

    def test_check_catches_errors_and_stale_index(self) -> None:
        self._populate()
        run_cli("--dir", str(self.lib), "index")

        # Duplicate ID + invalid enum + missing heading + malformed frontmatter + unindexed file
        bad_dup = BOOK_DOC.replace("pp. 12-13", "pp. 14-15")
        (self.lib / "books" / "deep-work-copy.md").write_text(bad_dup, encoding="utf-8")
        bad_enum = ARTICLE_DOC.replace("type: article", "type: podcast").replace(
            "## Gaps & Illegible Regions\n\n- None.", ""
        ).replace("id: quiet-interfaces", "id: bad-enum-doc").replace("year: unknown", "year: TODO")
        (self.lib / "articles" / "bad-enum.md").write_text(bad_enum, encoding="utf-8")
        (self.lib / "articles" / "broken.md").write_text("# No frontmatter\n", encoding="utf-8")

        rc = run_cli("--dir", str(self.lib), "check", "--json")
        self.assertEqual(rc.returncode, 1)
        data = json.loads(rc.stdout)
        joined_err = "\n".join(data["errors"])
        joined_warn = "\n".join(data["warnings"])
        self.assertIn("duplicate id 'deep-work'", joined_err)
        self.assertIn("invalid type 'podcast'", joined_err)
        self.assertIn("missing required heading '## Gaps & Illegible Regions'", joined_err)
        self.assertIn("Missing opening YAML frontmatter delimiter", joined_err)
        self.assertIn("placeholder marker in frontmatter 'year'", joined_warn)
        self.assertIn("INDEX.md is stale", joined_warn)

    def test_doctor_reports_valid_json(self) -> None:
        rd = run_cli("--dir", str(self.lib), "doctor", "--json")
        self.assertEqual(rd.returncode, 0)
        data = json.loads(rd.stdout)
        self.assertTrue(data["python_ok"])
        self.assertIn("optional_ocr", data)


class TestSkillAndInstaller(unittest.TestCase):
    def test_skill_frontmatter_length_and_links(self) -> None:
        skill_md = REPO_ROOT / "SKILL.md"
        text = skill_md.read_text(encoding="utf-8")
        lines = text.splitlines()
        self.assertLess(len(lines), 500)
        match = re.match(r"^---\n(.*?)\n---", text, re.DOTALL)
        self.assertIsNotNone(match)
        fm = match.group(1)
        self.assertIn("name: book2md", fm)
        desc_match = re.search(r"description:\s*(.+)", fm)
        self.assertIsNotNone(desc_match)
        self.assertNotIn("<", desc_match.group(1))
        self.assertNotIn(">", desc_match.group(1))
        self.assertLessEqual(len(desc_match.group(1)), 1024)

        for target in re.findall(r"\[[^\]]+\]\(([^)#]+)\)", text):
            if target.startswith(("http://", "https://")):
                continue
            self.assertTrue((REPO_ROOT / target).exists(), f"Broken link in SKILL.md: {target}")

    def test_install_script_syntax_payload_safety_and_uninstall(self) -> None:
        syntax = subprocess.run(["bash", "-n", str(INSTALLER)], text=True, capture_output=True)
        self.assertEqual(syntax.returncode, 0, syntax.stderr)

        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "custom" / "book2md"
            dry = subprocess.run(
                ["bash", str(INSTALLER), "--dry-run", "--target", str(target)],
                text=True,
                capture_output=True,
            )
            self.assertEqual(dry.returncode, 0, dry.stderr)
            self.assertFalse(target.exists())

            inst = subprocess.run(
                ["bash", str(INSTALLER), "--target", str(target)],
                text=True,
                capture_output=True,
            )
            self.assertEqual(inst.returncode, 0, inst.stderr)
            self.assertTrue((target / "SKILL.md").is_file())
            self.assertTrue((target / "scripts" / "book2md.py").is_file())
            self.assertTrue((target / "references" / "templates.md").is_file())
            self.assertTrue((target / "references" / "routing-rules.md").is_file())
            self.assertTrue((target / "LICENSE").is_file())
            self.assertFalse((target / ".git").exists())
            self.assertFalse((target / "tests").exists())

            # Without --force, existing non-symlink dir is skipped safely.
            skip = subprocess.run(
                ["bash", str(INSTALLER), "--target", str(target)],
                text=True,
                capture_output=True,
            )
            self.assertEqual(skip.returncode, 0)
            self.assertIn("SKIP", skip.stdout)

            uninst_skip = subprocess.run(
                ["bash", str(INSTALLER), "--uninstall", "--target", str(target)],
                text=True,
                capture_output=True,
            )
            self.assertEqual(uninst_skip.returncode, 0)
            self.assertTrue(target.exists())

            uninst_force = subprocess.run(
                ["bash", str(INSTALLER), "--uninstall", "--force", "--target", str(target)],
                text=True,
                capture_output=True,
            )
            self.assertEqual(uninst_force.returncode, 0)
            self.assertFalse(target.exists())


if __name__ == "__main__":
    unittest.main()
