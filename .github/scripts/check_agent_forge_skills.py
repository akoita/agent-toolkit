#!/usr/bin/env python3
"""Check that every catalog skill loads cleanly in Agent Forge.

Runs Agent Forge's own Agent Skills loader over `skills/` and fails when a
skill is missing, hidden from the model, has an empty body, or produces any
loader diagnostic (a naming, description or parsing problem). Needs the
`agent-forge` package; CI installs a pinned release. The stdlib test
`tests/test_agent_forge_compatibility.py` mirrors the same rules offline.
"""

from __future__ import annotations

import sys
from pathlib import Path

from agent_forge.skills.loader import discover_skills

ROOT = Path(__file__).resolve().parents[2]
CATALOG_ROOT = ROOT / "skills"


def main() -> int:
    expected = sorted(
        path.name
        for path in CATALOG_ROOT.iterdir()
        if path.is_dir() and (path / "SKILL.md").is_file()
    )
    catalog = discover_skills(
        None, include_project=False, include_user=False, extra_dirs=[str(CATALOG_ROOT)]
    )
    errors = list(catalog.diagnostics)
    for name in expected:
        skill = catalog.get(name)
        if skill is None:
            errors.append(f"{name}: not loaded")
            continue
        if not skill.model_invocable:
            errors.append(f"{name}: hidden from the model")
        if not skill.read_body().strip():
            errors.append(f"{name}: empty body")
    extra = sorted(set(catalog.skills) - set(expected))
    errors.extend(f"{name}: loaded but not in skills/" for name in extra)

    for error in errors:
        print(f"error: {error}", file=sys.stderr)
    if errors:
        return 1
    print(f"Agent Forge loaded {len(expected)} skills with no diagnostics.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
