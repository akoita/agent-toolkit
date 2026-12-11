"""Agent Forge compatibility of the `skills/` catalog.

Mirrors the rules of Agent Forge's Agent Skills loader without installing it,
so a broken skill fails here first. `.github/scripts/check_agent_forge_skills.py`
runs the real loader in CI. Also keeps the README's support table in step with
the catalog, so it always states exactly which skills are supported.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CATALOG_ROOT = ROOT / "skills"
README = ROOT / "README.md"

# Limits from the Agent Skills specification, as Agent Forge enforces them.
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MAX_NAME = 64
MAX_DESCRIPTION = 1024
STATUSES = {"Supported", "Not supported"}
# Skills that need another platform's features. Keep in step with the README.
UNSUPPORTED = {"maestro", "codex-maestro", "setup-agent-toolkit"}


def catalog_skills() -> dict[str, Path]:
    return {
        path.name: path / "SKILL.md"
        for path in sorted(CATALOG_ROOT.iterdir())
        if path.is_dir() and (path / "SKILL.md").is_file()
    }


def front_matter(text: str) -> dict[str, str]:
    """Parse the top-level scalar and folded-block keys of a SKILL.md header."""
    lines = text.replace("\r\n", "\n").split("\n")
    if lines[0].strip() != "---":
        raise ValueError("no front matter")
    end = lines.index("---", 1)
    fields: dict[str, str] = {}
    key = None
    block: list[str] = []
    for line in lines[1:end]:
        match = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if match:
            if key is not None:
                fields[key] = " ".join(block).strip()
            key, value = match.group(1), match.group(2).strip()
            block = [] if value in {">-", ">", "|", "|-"} else [value.strip("'\"")]
        elif key is not None and line.startswith(" "):
            block.append(line.strip())
    if key is not None:
        fields[key] = " ".join(block).strip()
    return fields


def readme_support_table() -> dict[str, str]:
    text = README.read_text(encoding="utf-8")
    section = text.split("## Agent Forge compatibility", 1)[1].split("\n## ", 1)[0]
    rows = re.findall(r"^\| `([a-z0-9-]+)` \| ([^|]+?) \|", section, re.MULTILINE)
    return {name: status.strip() for name, status in rows}


class AgentForgeLoaderRulesTests(unittest.TestCase):
    def test_every_skill_passes_the_loader_rules(self) -> None:
        skills = catalog_skills()
        self.assertTrue(skills)
        for folder, skill_md in skills.items():
            with self.subTest(skill=folder):
                fields = front_matter(skill_md.read_text(encoding="utf-8"))
                name = fields.get("name", "")
                description = fields.get("description", "")
                self.assertEqual(name, folder)
                self.assertRegex(name, NAME_RE)
                self.assertLessEqual(len(name), MAX_NAME)
                self.assertTrue(description, "a skill without a description is skipped")
                self.assertLessEqual(len(description), MAX_DESCRIPTION)
                self.assertNotEqual(
                    fields.get("disable-model-invocation", "false").lower(), "true"
                )

    def test_front_matter_parser_folds_block_descriptions(self) -> None:
        fields = front_matter("---\nname: x\ndescription: >-\n  one\n  two\n---\nbody\n")
        self.assertEqual(fields, {"name": "x", "description": "one two"})


class AgentForgeReadmeTests(unittest.TestCase):
    def test_readme_lists_every_catalog_skill_once(self) -> None:
        self.assertEqual(set(readme_support_table()), set(catalog_skills()))

    def test_readme_statuses_match_the_unsupported_list(self) -> None:
        table = readme_support_table()
        for name, status in table.items():
            with self.subTest(skill=name):
                self.assertIn(status, STATUSES)
                expected = "Not supported" if name in UNSUPPORTED else "Supported"
                self.assertEqual(status, expected)


if __name__ == "__main__":
    unittest.main()
