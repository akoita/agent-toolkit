#!/usr/bin/env python3
"""Synchronize every generated skill mirror with its canonical source.

The skills CLI discovers skills from a top-level `skills/` directory by
default, and does not follow symlinks, so the catalog has to be a real copy.
The catalog is not the only mirror: portable packages are canonical and their
skills are copied into the applicable native packages. This script performs
those copies so contributors do not have to remember which files moved.
`tests/test_skills_cli_catalog.py` verifies the result.
"""

from __future__ import annotations

import argparse
import filecmp
import shutil
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CATALOG_ROOT = ROOT / "skills"
PORTABLE_SECURITY_SKILLS = ROOT / "plugins" / "portable" / "security" / "skills"
PORTABLE_CODEX_MAESTRO_SKILLS = (
    ROOT / "plugins" / "portable" / "codex-maestro" / "skills"
)
PORTABLE_UTILITIES_SKILLS = ROOT / "plugins" / "portable" / "utilities" / "skills"
CLAUDE_SECURITY_SKILLS = ROOT / "plugins" / "claude" / "security" / "skills"
CODEX_SECURITY_SKILLS = ROOT / "plugins" / "codex" / "codex-security" / "skills"
CODEX_MAESTRO_SKILLS = ROOT / "plugins" / "codex" / "codex-maestro" / "skills"
CLAUDE_UTILITIES_SKILLS = ROOT / "plugins" / "claude" / "utilities" / "skills"
CODEX_UTILITIES_SKILLS = ROOT / "plugins" / "codex" / "codex-utilities" / "skills"
PORTABLE_BASELINE_SKILLS = ROOT / "plugins" / "portable" / "baseline" / "skills"
CLAUDE_BASELINE_SKILLS = ROOT / "plugins" / "claude" / "baseline" / "skills"
CODEX_BASELINE_SKILLS = ROOT / "plugins" / "codex" / "codex-baseline" / "skills"
PORTABLE_PRODUCT_SKILLS = ROOT / "plugins" / "portable" / "product" / "skills"
CLAUDE_PRODUCT_SKILLS = ROOT / "plugins" / "claude" / "product" / "skills"
CODEX_PRODUCT_SKILLS = ROOT / "plugins" / "codex" / "codex-product" / "skills"
# Authored once in the portable package, shipped by both native packages too.
SECURITY_SKILLS = (
    "security-audit",
    "security-review",
    "security-scan",
    "security-supply-chain",
    "security-threat-model",
    "security-smart-contracts",
    "security-ai",
)
UTILITIES_SKILLS = ("document-software", "plan-milestone")
BASELINE_SKILLS = ("project-baseline",)
PRODUCT_SKILLS = ("product-file",)
CANONICAL_SKILLS = {
    "maestro": ROOT / "plugins" / "claude" / "maestro" / "skills" / "maestro",
    "codex-maestro": PORTABLE_CODEX_MAESTRO_SKILLS / "codex-maestro",
    **{name: PORTABLE_UTILITIES_SKILLS / name for name in UTILITIES_SKILLS},
    **{name: PORTABLE_BASELINE_SKILLS / name for name in BASELINE_SKILLS},
    **{name: PORTABLE_PRODUCT_SKILLS / name for name in PRODUCT_SKILLS},
    "setup-agent-toolkit": ROOT / "tools" / "setup-agent-toolkit",
    **{name: PORTABLE_SECURITY_SKILLS / name for name in SECURITY_SKILLS},
}
IGNORED_DIRECTORY_NAMES = {"__pycache__"}
IGNORED_SUFFIXES = {".pyc", ".pyo"}


def mirrors_for(name: str) -> list[Path]:
    """Every generated copy of a canonical skill, in reporting order."""
    mirrors = [CATALOG_ROOT / name]
    if name == "codex-maestro":
        mirrors.append(CODEX_MAESTRO_SKILLS / name)
    if name in SECURITY_SKILLS:
        mirrors.extend(
            [CLAUDE_SECURITY_SKILLS / name, CODEX_SECURITY_SKILLS / name]
        )
    if name in UTILITIES_SKILLS:
        mirrors.extend([CLAUDE_UTILITIES_SKILLS / name, CODEX_UTILITIES_SKILLS / name])
    if name in BASELINE_SKILLS:
        mirrors.extend([CLAUDE_BASELINE_SKILLS / name, CODEX_BASELINE_SKILLS / name])
    if name in PRODUCT_SKILLS:
        mirrors.extend([CLAUDE_PRODUCT_SKILLS / name, CODEX_PRODUCT_SKILLS / name])
    return mirrors


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Report drift and exit non-zero instead of writing",
    )
    return parser.parse_args()


def source_files(root: Path) -> set[Path]:
    return {
        path.relative_to(root)
        for path in root.rglob("*")
        if path.is_file()
        and not any(part in IGNORED_DIRECTORY_NAMES for part in path.parts)
        and path.suffix not in IGNORED_SUFFIXES
    }


def validate_source_tree(root: Path) -> None:
    """Reject links, escapes, and special files before generating mirrors."""
    if root.is_symlink():
        raise ValueError(f"canonical source must not be a symlink: {root}")
    resolved_root = root.resolve()
    for path in root.rglob("*"):
        if path.is_symlink():
            raise ValueError(f"canonical source contains a symlink: {path}")
        try:
            path.resolve().relative_to(resolved_root)
        except ValueError as error:
            raise ValueError(f"canonical source path escapes its root: {path}") from error
        if not path.is_dir() and not path.is_file():
            raise ValueError(f"canonical source contains a special file: {path}")


def is_executable(path: Path) -> bool:
    """Whether git would record this file as mode 100755.

    Git tracks only the owner-executable bit, not full permissions, so
    comparing the whole mode would fail on nothing more than a contributor's
    umask.
    """
    return bool(path.stat().st_mode & 0o100)


def differences(canonical: Path, mirror: Path) -> list[str]:
    """Human-readable drift between a canonical skill and its mirror."""
    canonical_files = source_files(canonical)
    mirror_files = source_files(mirror) if mirror.exists() else set()

    drift = []
    for relative in sorted(canonical_files - mirror_files):
        drift.append(f"missing: {relative}")
    for relative in sorted(mirror_files - canonical_files):
        drift.append(f"extra: {relative}")
    for relative in sorted(canonical_files & mirror_files):
        source, target = canonical / relative, mirror / relative
        if not filecmp.cmp(source, target, shallow=False):
            drift.append(f"content: {relative}")
        elif is_executable(source) != is_executable(target):
            drift.append(f"mode: {relative}")
    return drift


def sync(canonical: Path, mirror: Path) -> None:
    # Validate before deleting the existing mirror. Besides keeping generated
    # trees path-contained, this prevents copytree from dereferencing a source
    # symlink and materializing an out-of-tree file (including local secrets).
    validate_source_tree(canonical)
    if mirror.exists():
        shutil.rmtree(mirror)
    shutil.copytree(
        canonical,
        mirror,
        ignore=shutil.ignore_patterns(*IGNORED_DIRECTORY_NAMES, "*.py[co]"),
    )


def main() -> int:
    args = parse_args()
    drifted = False

    for name, canonical in sorted(CANONICAL_SKILLS.items()):
        if not canonical.is_dir():
            print(f"error: canonical source missing for {name}: {canonical}")
            return 1
        try:
            validate_source_tree(canonical)
        except (OSError, ValueError) as error:
            print(f"error: {error}")
            return 1

        for mirror in mirrors_for(name):
            label = mirror.relative_to(ROOT)
            drift = differences(canonical, mirror)
            if not drift:
                print(f"{label}: in sync")
                continue

            drifted = True
            if args.check:
                print(f"{label}: out of sync")
                for entry in drift:
                    print(f"  {entry}")
            else:
                sync(canonical, mirror)
                print(f"{label}: synchronized ({len(drift)} change(s))")

    if args.check and drifted:
        print("\nRun `python .github/scripts/sync_skills.py` to update the mirrors.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
