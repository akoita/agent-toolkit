from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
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
# Authored once in the portable plugin, shipped by both native packages too.
# Kept in step with `.github/scripts/sync_skills.py`.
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

SYNC_SCRIPT = ROOT / ".github" / "scripts" / "sync_skills.py"
SPEC = importlib.util.spec_from_file_location("sync_skills", SYNC_SCRIPT)
assert SPEC and SPEC.loader
sync_skills = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(sync_skills)


def mirrors_for(name: str) -> list[Path]:
    """Every generated copy of a canonical skill."""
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


def source_files(root: Path) -> set[Path]:
    return {
        path.relative_to(root)
        for path in root.rglob("*")
        if path.is_file()
        and not any(part in IGNORED_DIRECTORY_NAMES for part in path.parts)
        and path.suffix not in IGNORED_SUFFIXES
    }


class SkillsCliCatalogTests(unittest.TestCase):
    def test_catalog_contains_only_the_mirrored_skills(self) -> None:
        skill_directories = {
            path.name for path in CATALOG_ROOT.iterdir() if path.is_dir()
        }

        self.assertEqual(skill_directories, set(CANONICAL_SKILLS))

    def test_native_security_packages_contain_only_the_mirrored_skills(self) -> None:
        for package_root in (CLAUDE_SECURITY_SKILLS, CODEX_SECURITY_SKILLS):
            with self.subTest(package=package_root.parent.name):
                skill_directories = {
                    path.name for path in package_root.iterdir() if path.is_dir()
                }

                self.assertEqual(skill_directories, set(SECURITY_SKILLS))

    def test_native_utilities_packages_contain_only_the_mirrored_skills(self) -> None:
        for package_root in (CLAUDE_UTILITIES_SKILLS, CODEX_UTILITIES_SKILLS):
            with self.subTest(package=package_root.parent.name):
                skill_directories = {
                    path.name for path in package_root.iterdir() if path.is_dir()
                }

                self.assertEqual(skill_directories, set(UTILITIES_SKILLS))

    def test_native_baseline_packages_contain_only_the_mirrored_skills(self) -> None:
        for package_root in (CLAUDE_BASELINE_SKILLS, CODEX_BASELINE_SKILLS):
            with self.subTest(package=package_root.parent.name):
                skill_directories = {
                    path.name for path in package_root.iterdir() if path.is_dir()
                }

                self.assertEqual(skill_directories, set(BASELINE_SKILLS))

    def test_native_product_packages_contain_only_the_mirrored_skills(self) -> None:
        for package_root in (CLAUDE_PRODUCT_SKILLS, CODEX_PRODUCT_SKILLS):
            with self.subTest(package=package_root.parent.name):
                skill_directories = {
                    path.name for path in package_root.iterdir() if path.is_dir()
                }

                self.assertEqual(skill_directories, set(PRODUCT_SKILLS))

    def test_mirrors_match_canonical_sources_byte_for_byte(self) -> None:
        for skill_name, canonical_root in CANONICAL_SKILLS.items():
            canonical_files = source_files(canonical_root)

            for mirror_root in mirrors_for(skill_name):
                mirror = str(mirror_root.relative_to(ROOT))
                mirror_files = source_files(mirror_root)

                with self.subTest(mirror=mirror, check="file set"):
                    self.assertEqual(mirror_files, canonical_files)

                for relative_path in sorted(canonical_files):
                    mirror_file = mirror_root / relative_path
                    canonical_file = canonical_root / relative_path

                    with self.subTest(mirror=mirror, file=str(relative_path)):
                        self.assertEqual(
                            mirror_file.read_bytes(), canonical_file.read_bytes()
                        )

                    with self.subTest(mirror=mirror, mode=str(relative_path)):
                        # Git records only the owner-executable bit, so comparing
                        # the full mode would fail on a contributor's umask alone.
                        self.assertEqual(
                            bool(mirror_file.stat().st_mode & 0o100),
                            bool(canonical_file.stat().st_mode & 0o100),
                            f"executable bit differs for {relative_path}",
                        )

    def test_sync_rejects_source_symlink_before_replacing_mirror(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            canonical = root / "canonical"
            mirror = root / "mirror"
            canonical.mkdir()
            mirror.mkdir()
            sentinel = root / "outside-secret"
            sentinel.write_text("do-not-copy\n", encoding="utf-8")
            marker = mirror / "keep-me"
            marker.write_text("existing mirror\n", encoding="utf-8")
            try:
                (canonical / "leak").symlink_to(sentinel)
            except OSError as error:
                self.skipTest(f"symlink creation unavailable: {error}")

            with self.assertRaisesRegex(ValueError, r"contains a symlink"):
                sync_skills.sync(canonical, mirror)

            self.assertEqual(marker.read_text(encoding="utf-8"), "existing mirror\n")
            self.assertFalse((mirror / "leak").exists())


if __name__ == "__main__":
    unittest.main()
