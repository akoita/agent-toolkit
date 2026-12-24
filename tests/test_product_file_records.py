from __future__ import annotations

import contextlib
import datetime as dt
import hashlib
import importlib.util
import io
import re
import sys
import tempfile
import unittest
from pathlib import Path
from types import ModuleType


ROOT = Path(__file__).resolve().parents[1]
SKILL_ROOT = ROOT / "plugins" / "portable" / "product" / "skills" / "product-file"
TODAY = dt.date(2030, 1, 15)

SECTIONS = """
## Who it is for

Freelance translators.

## Problem

They lose invoices. Source: support thread of 2029-11-02.

## Goals

| Goal | Measure | Target | By |
| --- | --- | --- | --- |
| Invoices found | Weekly users | 30 | 2030-06-30 |

## Non-goals

- No team accounts.

## Constraints

- One maintainer.

## Horizon

- **Now:** import works.

## Stop conditions

| Condition | Measure | Threshold | Read at |
| --- | --- | --- | --- |
| Nobody uses it | Weekly users | under 5 | 2030-06-30 |

## Opposite case

| Reason | Evidence | Owner's answer |
| --- | --- | --- |
| Spreadsheets are enough | Two interviews | Not for more than ten clients |

## Evidence

- Support thread of 2029-11-02 supports the problem.
"""


def load() -> ModuleType:
    path = SKILL_ROOT / "scripts" / "records_check.py"
    spec = importlib.util.spec_from_file_location("product_file_records_check", path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def header(**overrides: str) -> str:
    fields = {
        "record": "direction",
        "title": "Invoice finder direction",
        "owner": "Jane Doe",
        "audience": "Contributors",
        "limits": "Hosted service only",
        "status": "decided",
        "decided_on": "2030-01-02",
        "review_by": "2030-06-30",
    }
    fields.update(overrides)
    lines = [f"{key}: {value}" for key, value in fields.items()]
    return "---\n" + "\n".join(lines) + "\n---\n"


class RecordsCheckTests(unittest.TestCase):
    def setUp(self) -> None:
        self.module = load()
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)

    def problems(self, text: str) -> list[str]:
        (self.folder / "direction.md").write_text(text, encoding="utf-8")
        records = self.module.load_records(self.folder)
        self.assertEqual(len(records), 1)
        self.module.check_record(records[0], TODAY)
        return records[0].problems

    def run_main(self, *args: str) -> tuple[int, str]:
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            code = self.module.main([str(self.folder), "--today", "2030-01-15", *args])
        return code, output.getvalue()

    def test_complete_decided_record_has_no_problems(self) -> None:
        self.assertEqual(self.problems(header() + SECTIONS), [])

    def test_missing_owner_audience_and_limits_are_reported(self) -> None:
        problems = self.problems(header(owner="", audience="", limits="") + SECTIONS)

        for name in ("owner", "audience", "limits"):
            self.assertIn(f"header field `{name}` is missing or empty", problems)

    def test_decided_record_needs_both_dates(self) -> None:
        problems = self.problems(header(decided_on="", review_by="") + SECTIONS)

        self.assertIn("decided record has no `decided_on`", problems)
        self.assertIn("decided record has no `review_by`", problems)

    def test_draft_record_needs_no_dates(self) -> None:
        text = header(status="draft", decided_on="", review_by="") + SECTIONS

        self.assertEqual(self.problems(text), [])

    def test_review_due_on_or_after_the_review_date(self) -> None:
        due = self.problems(header(review_by="2030-01-15") + SECTIONS)
        not_due = self.problems(header(review_by="2030-01-16") + SECTIONS)

        self.assertEqual(due, ["review is due (review_by 2030-01-15)"])
        self.assertEqual(not_due, [])

    def test_superseded_record_is_not_due_for_review(self) -> None:
        text = header(status="superseded", review_by="2029-01-01") + SECTIONS

        self.assertEqual(self.problems(text), [])

    def test_invalid_dates_and_order_are_reported(self) -> None:
        bad_format = self.problems(header(review_by="30/06/2030") + SECTIONS)
        bad_order = self.problems(header(review_by="2030-01-01") + SECTIONS)

        self.assertIn("`review_by` is not a YYYY-MM-DD date: 30/06/2030", bad_format)
        self.assertIn("`review_by` is before `decided_on`", bad_order)

    def test_unknown_status_and_record_type_are_reported(self) -> None:
        problems = self.problems(header(status="approved", record="memo") + SECTIONS)

        self.assertTrue(any("unknown status `approved`" in p for p in problems))
        self.assertTrue(any("unknown record type `memo`" in p for p in problems))

    def test_missing_and_empty_sections_are_reported(self) -> None:
        body = SECTIONS.replace("## Stop conditions", "## Something else")
        body = body.replace("- One maintainer.\n", "")

        problems = self.problems(header() + body)

        self.assertIn("section `Stop conditions` is missing", problems)
        self.assertIn("section `Constraints` is empty", problems)

    def test_heading_inside_a_code_fence_is_not_a_section(self) -> None:
        body = SECTIONS.replace(
            "## Stop conditions", "```\n## Stop conditions\n```\n"
        )

        self.assertIn(
            "section `Stop conditions` is missing", self.problems(header() + body)
        )

    def test_placeholders_block_a_decided_record_but_not_a_draft(self) -> None:
        body = SECTIONS.replace("Freelance translators.", "<the people who pay>")
        decided = self.problems(header(owner="<the person who decides>") + body)
        draft = self.problems(
            header(status="draft", owner="<the person who decides>") + body
        )

        self.assertEqual(
            decided,
            ["template placeholders remain in: owner, section Who it is for"],
        )
        self.assertEqual(draft, [])

    def test_shipped_template_is_a_valid_draft(self) -> None:
        template = (SKILL_ROOT / "assets" / "direction.md").read_text(encoding="utf-8")

        self.assertEqual(self.problems(template), [])

    def test_template_sections_match_the_checker_and_the_guide(self) -> None:
        template = (SKILL_ROOT / "assets" / "direction.md").read_text(encoding="utf-8")
        guide = (SKILL_ROOT / "references" / "direction-record.md").read_text(
            encoding="utf-8"
        )
        _, body = self.module.split_header(template)

        self.assertEqual(
            tuple(self.module.split_sections(body)),
            self.module.SECTIONS["direction"],
        )
        for name in self.module.SECTIONS["direction"]:
            self.assertIn(f"| {name} |", guide)

    def test_shipped_retire_template_is_a_valid_draft(self) -> None:
        template = (SKILL_ROOT / "assets" / "retire.md").read_text(encoding="utf-8")

        self.assertEqual(self.problems(template), [])

    def test_retire_template_sections_match_the_checker_and_the_guide(self) -> None:
        template = (SKILL_ROOT / "assets" / "retire.md").read_text(encoding="utf-8")
        guide = (SKILL_ROOT / "references" / "retire-plan.md").read_text(
            encoding="utf-8"
        )
        _, body = self.module.split_header(template)

        self.assertEqual(
            tuple(self.module.split_sections(body)), self.module.SECTIONS["retire"]
        )
        for name in self.module.SECTIONS["retire"]:
            self.assertIn(f"| {name} |", guide)
        for verdict in self.module.VERDICT_COLUMNS[("retire", "Checklist", "Verdict")]:
            self.assertIn(f"| {verdict.capitalize()} |", guide)

    def test_retire_checklist_rejects_unknown_verdicts(self) -> None:
        template = (SKILL_ROOT / "assets" / "retire.md").read_text(encoding="utf-8")
        text = template.replace(
            "| 1 | The decision is recorded with owner, reason and date "
            "| Not enough evidence |",
            "| 1 | The decision is recorded with owner, reason and date | Done |",
        ).replace(
            "| 2 | People who rely on it are told, with notice "
            "| Not enough evidence |",
            "| 2 | People who rely on it are told, with notice | **Missed** |",
        )

        self.assertEqual(
            self.problems(text),
            [
                "section `Checklist`: `Done` is not a verdict (use: met, missed, "
                "not applicable, not enough evidence, owner to confirm)"
            ],
        )

    def test_retire_checklist_needs_a_verdict_column(self) -> None:
        template = (SKILL_ROOT / "assets" / "retire.md").read_text(encoding="utf-8")
        text = template.replace("| # | Check | Verdict |", "| # | Check | Status |")

        self.assertIn(
            "section `Checklist` has no `Verdict` column", self.problems(text)
        )

    def obligations(self) -> str:
        return (SKILL_ROOT / "assets" / "obligations.md").read_text(encoding="utf-8")

    def test_shipped_obligations_template_is_a_valid_draft(self) -> None:
        self.assertEqual(self.problems(self.obligations()), [])

    def test_obligations_template_sections_match_the_checker_and_the_guide(
        self,
    ) -> None:
        guide = (SKILL_ROOT / "references" / "obligations-triage.md").read_text(
            encoding="utf-8"
        )
        _, body = self.module.split_header(self.obligations())

        self.assertEqual(
            tuple(self.module.split_sections(body)),
            self.module.SECTIONS["obligations"],
        )
        for name in self.module.SECTIONS["obligations"]:
            self.assertIn(f"| {name} |", guide)
        allowed = self.module.VERDICT_COLUMNS[("obligations", "Obligations", "Applies")]
        for verdict in allowed:
            self.assertIn(f"| {verdict.capitalize()} |", guide)

    def test_obligations_rows_need_a_checked_date_and_a_known_verdict(self) -> None:
        text = self.obligations().replace(
            "| <YYYY-MM-DD> | Unclear |", "| Dec 2026 | Compliant |"
        )

        self.assertEqual(
            self.problems(text),
            [
                "section `Obligations`: `Compliant` is not a verdict "
                "(use: applies, probably, unclear, not applicable)",
                "section `Obligations`: `Checked on` is not a YYYY-MM-DD date: "
                "Dec 2026",
            ],
        )

    def test_obligations_date_placeholder_is_allowed_only_in_a_draft(self) -> None:
        decided = self.problems(
            self.obligations()
            .replace("status: draft", "status: decided")
            .replace("decided_on:", "decided_on: 2030-01-02")
            .replace("review_by:", "review_by: 2030-06-30")
        )

        self.assertIn(
            "section `Obligations`: `Checked on` is not a YYYY-MM-DD date: "
            "<YYYY-MM-DD>",
            decided,
        )

    def architecture(self) -> str:
        return (SKILL_ROOT / "assets" / "architecture.md").read_text(encoding="utf-8")

    def test_architecture_template_sections_match_the_checker_and_the_guide(
        self,
    ) -> None:
        guide = (SKILL_ROOT / "references" / "architecture-note.md").read_text(
            encoding="utf-8"
        )
        _, body = self.module.split_header(self.architecture())

        self.assertEqual(
            tuple(self.module.split_sections(body)),
            self.module.SECTIONS["architecture"],
        )
        for name in self.module.SECTIONS["architecture"]:
            self.assertIn(f"| {name} |", guide)
        allowed = self.module.VERDICT_COLUMNS[("architecture", "Horizons", "Fits")]
        for verdict in allowed:
            self.assertIn(f"| {verdict.capitalize()} |", guide)

    def test_architecture_template_draft_passes_the_check(self) -> None:
        self.assertEqual(self.problems(self.architecture()), [])

    def test_architecture_needs_known_fits_and_a_runway_date(self) -> None:
        text = (
            self.architecture()
            .replace("| Now | <what the next weeks must achieve, with its budget> | "
                     "<components that serve it, from the deploy docs> | "
                     "Not enough evidence |",
                     "| Now | Invites | Cloud Run | Probably fine |")
            .replace("| <YYYY-MM-DD> |", "| mid-January |")
        )

        self.assertEqual(
            self.problems(text),
            [
                "section `Horizons`: `Probably fine` is not a verdict "
                "(use: fits, gap, not enough evidence)",
                "section `Runway`: `Lasts until` is not a YYYY-MM-DD date: "
                "mid-January",
            ],
        )

    def release(self) -> str:
        return (SKILL_ROOT / "assets" / "release.md").read_text(encoding="utf-8")

    def frozen_release(self) -> str:
        text = self.release()
        _, body = self.module.split_header(text)
        digest = self.module.frozen_digest("release", self.module.split_sections(body))
        return text.replace("released_on:", "released_on: 2030-01-10").replace(
            "frozen_sha256:", f"frozen_sha256: {digest}"
        )

    def test_shipped_release_template_is_a_valid_draft(self) -> None:
        self.assertEqual(self.problems(self.release()), [])

    def test_release_template_sections_match_the_checker_and_the_guide(self) -> None:
        guide = (SKILL_ROOT / "references" / "release-record.md").read_text(
            encoding="utf-8"
        )
        _, body = self.module.split_header(self.release())

        self.assertEqual(
            tuple(self.module.split_sections(body)), self.module.SECTIONS["release"]
        )
        for name in self.module.SECTIONS["release"]:
            self.assertIn(f"| {name} |", guide)
        for verdict in self.module.VERDICT_COLUMNS[("release", "Results", "Verdict")]:
            self.assertIn(f"| {verdict.capitalize()} |", guide)

    def test_frozen_release_passes_until_a_frozen_section_changes(self) -> None:
        frozen = self.frozen_release()
        after_results = frozen.replace("| Pending |", "| Misses |")
        edited_plan = frozen.replace("| <value> |\n\n## When", "| <other> |\n\n## When")

        self.assertEqual(self.problems(frozen), [])
        self.assertEqual(self.problems(after_results), [])
        self.assertTrue(
            any("frozen sections changed" in p for p in self.problems(edited_plan))
        )

    def test_decided_release_must_have_been_frozen(self) -> None:
        text = (
            self.release()
            .replace("status: draft", "status: decided")
            .replace("decided_on:", "decided_on: 2030-01-12")
            .replace("review_by:", "review_by: 2030-02-12")
        )

        self.assertIn(
            "decided release record was never frozen (no `frozen_sha256`)",
            self.problems(text),
        )

    def test_frozen_digest_needs_a_release_date(self) -> None:
        text = self.frozen_release().replace("released_on: 2030-01-10", "released_on:")

        self.assertIn(
            "`frozen_sha256` is set but `released_on` is not", self.problems(text)
        )

    def test_unknown_result_verdict_is_reported(self) -> None:
        text = self.release().replace("| Pending |", "| Looks fine |")

        self.assertTrue(
            any("`Looks fine` is not a verdict" in p for p in self.problems(text))
        )

    def test_digest_option_prints_the_value_to_freeze(self) -> None:
        path = self.folder / "release.md"
        path.write_text(self.release(), encoding="utf-8")
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = self.module.main(["--digest", str(path)])

        _, body = self.module.split_header(self.release())
        expected = self.module.frozen_digest("release", self.module.split_sections(body))
        self.assertEqual(code, 0)
        self.assertEqual(output.getvalue().strip(), expected)

    def test_digest_option_refuses_a_record_without_frozen_sections(self) -> None:
        path = self.folder / "direction.md"
        path.write_text(header() + SECTIONS, encoding="utf-8")
        output = io.StringIO()
        with contextlib.redirect_stderr(output):
            code = self.module.main(["--digest", str(path)])

        self.assertEqual(code, 2)
        self.assertIn("has no frozen sections", output.getvalue())

    def spec(self) -> str:
        return (SKILL_ROOT / "assets" / "spec.md").read_text(encoding="utf-8")

    def frozen_spec(self, name: str, content: bytes) -> str:
        """Return an approved spec with one check file."""
        text = self.spec()
        for old, new in (
            ("<path from the repository root>", name),
            ("<digest>", hashlib.sha256(content).hexdigest()),
            ("status: draft", "status: decided"),
            ("decided_on:", "decided_on: 2030-01-02"),
            ("review_by:", "review_by: 2030-06-30"),
        ):
            self.assertIn(old, text)
            text = text.replace(old, new)
        text = re.sub(r"<[^<>\n]+>", "filled in", text)
        _, body = self.module.split_header(text)
        digest = self.module.frozen_digest("spec", self.module.split_sections(body))
        return text.replace("frozen_sha256:", f"frozen_sha256: {digest}")

    def test_spec_template_is_a_valid_draft_and_matches_the_guide(self) -> None:
        guide = (SKILL_ROOT / "references" / "change-spec.md").read_text(
            encoding="utf-8"
        )
        _, body = self.module.split_header(self.spec())

        self.assertEqual(self.problems(self.spec()), [])
        self.assertEqual(
            tuple(self.module.split_sections(body)), self.module.SECTIONS["spec"]
        )
        for name in self.module.SECTIONS["spec"]:
            self.assertIn(f"| {name} |", guide)
        allowed = self.module.VERDICT_COLUMNS[
            ("spec", "Acceptance checks", "Before the change")
        ]
        for verdict in allowed:
            self.assertIn(f"| {verdict.capitalize()} |", guide)

    def test_frozen_sections_of_each_record_are_documented(self) -> None:
        text = (SKILL_ROOT / "references" / "record-format.md").read_text(
            encoding="utf-8"
        )

        for kind, names in self.module.FROZEN_SECTIONS.items():
            self.assertIn(f"| `{kind}` | {', '.join(names)} |", text)

    def test_approved_spec_passes_until_a_frozen_section_changes(self) -> None:
        frozen = self.frozen_spec("tests/test_a.py", b"assert True\n")
        answered = frozen.replace("## Evidence\n", "## Evidence\n\n- More.\n")
        weakened = frozen.replace("| Not run |", "| Passes |")

        self.assertEqual(self.problems(frozen), [])
        self.assertEqual(self.problems(answered), [])
        self.assertTrue(
            any("changed after approval" in p for p in self.problems(weakened))
        )

    def test_approved_spec_must_have_been_frozen(self) -> None:
        text = re.sub(
            r"frozen_sha256: .*", "frozen_sha256:", self.frozen_spec("a.py", b"")
        )

        self.assertEqual(
            self.problems(text),
            ["decided spec record was never frozen (no `frozen_sha256`)"],
        )

    def test_spec_check_files_need_a_repository_path_and_a_digest(self) -> None:
        for name in ("../a.py", "/etc/a.py", "C:/a.py", "tests\\a.py", "./a.py"):
            with self.subTest(name=name):
                self.assertEqual(
                    self.problems(self.frozen_spec(name, b"")),
                    [
                        f"section `Check files`: `{name}` is not a path "
                        "inside the repository"
                    ],
                )
        text = self.spec().replace(
            "| <path from the repository root> | A1 | <digest> |",
            "| tests/a.py | A1 | abc |\n| tests/a.py | A1 | |",
        )
        self.assertEqual(
            self.problems(text),
            [
                "section `Check files`: `tests/a.py` has no SHA-256 digest: abc",
                "section `Check files`: `tests/a.py` is listed twice",
                "section `Check files`: `tests/a.py` has no SHA-256 digest: (empty)",
            ],
        )

    def test_spec_without_check_files_must_say_why(self) -> None:
        table = self.spec().split("## Check files\n")[1].split("## Opposite")[0]

        self.assertEqual(
            self.problems(self.spec().replace(table, "\nNone: checked by hand.\n\n")),
            [],
        )
        self.assertTrue(
            any(
                "`None:` and the reason" in p
                for p in self.problems(self.spec().replace(table, "\nThe tests.\n\n"))
            )
        )

    def test_root_option_compares_check_files_with_their_digests(self) -> None:
        repository = self.folder / "repository"
        (repository / "tests").mkdir(parents=True)
        check = repository / "tests" / "test_a.py"
        check.write_bytes(b"assert total == 3\n")
        (self.folder / "spec.md").write_text(
            self.frozen_spec("tests/test_a.py", check.read_bytes()), encoding="utf-8"
        )
        root = ("--check", "--root", str(repository))
        self.assertEqual(self.run_main(*root)[0], 0)

        check.write_bytes(b"assert True\n")
        code, output = self.run_main(*root)
        self.assertEqual(code, 1)
        self.assertIn("check file `tests/test_a.py` changed", output)
        self.assertEqual(self.run_main("--check")[0], 0)

        check.unlink()
        self.assertIn("does not exist", self.run_main(*root)[1])
        self.assertEqual(self.run_main("--root", str(repository / "no"))[0], 2)

    def test_root_option_refuses_a_link_that_leaves_the_repository(self) -> None:
        repository = self.folder / "repository"
        repository.mkdir()
        outside = self.folder / "outside.py"
        outside.write_bytes(b"x\n")
        (repository / "a.py").symlink_to(outside)
        (self.folder / "spec.md").write_text(
            self.frozen_spec("a.py", b"x\n"), encoding="utf-8"
        )

        self.assertIn(
            "points outside the repository",
            self.run_main("--root", str(repository))[1],
        )

    def test_hash_option_prints_the_digest_of_each_file(self) -> None:
        path = self.folder / "a.py"
        path.write_bytes(b"x\r\n")

        for extra, expected in (([], 0), ([str(self.folder / "absent")], 2)):
            output = io.StringIO()
            with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
                code = self.module.main(["--hash", str(path), *extra])
            self.assertEqual(code, expected)
            if not extra:
                self.assertEqual(
                    output.getvalue(),
                    f"{hashlib.sha256(path.read_bytes()).hexdigest()}  "
                    f"{path.as_posix()}\n",
                )

    def test_files_without_a_record_header_are_ignored(self) -> None:
        (self.folder / "notes.md").write_text("# Notes\n", encoding="utf-8")
        (self.folder / "post.md").write_text("---\ntitle: x\n---\n", encoding="utf-8")

        code, output = self.run_main("--check")

        self.assertEqual(code, 0)
        self.assertIn("No records found", output)

    def test_check_mode_exits_one_only_when_a_record_has_problems(self) -> None:
        (self.folder / "direction.md").write_text(header() + SECTIONS, encoding="utf-8")
        self.assertEqual(self.run_main("--check")[0], 0)

        nested = self.folder / "old"
        nested.mkdir()
        (nested / "direction.md").write_text(
            header(review_by="2030-01-10") + SECTIONS, encoding="utf-8"
        )
        report_code, report = self.run_main()
        check_code, _ = self.run_main("--check")

        self.assertEqual(report_code, 0)
        self.assertEqual(check_code, 1)
        self.assertIn("old/direction.md  [direction, decided]  1 problem(s)", report)
        self.assertIn("2 record(s), 1 with problems.", report)

    def test_missing_folder_exits_two(self) -> None:
        output = io.StringIO()
        with contextlib.redirect_stderr(output):
            code = self.module.main([str(self.folder / "absent")])

        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
