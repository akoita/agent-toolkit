#!/usr/bin/env bash
# Recreate the repository used for the security-review run in README.md.
# Usage: make-review-fixture.sh <empty-directory>
set -euo pipefail
dir="${1:?usage: make-review-fixture.sh <empty-directory>}"
mkdir -p "$dir/app" && cd "$dir"
git init -q -b main
git config user.email fixture@example.com
git config user.name fixture

cat > app/files.py <<'PY'
"""Small file-serving helpers for the notes web app."""
from pathlib import Path

NOTES_DIR = Path("/srv/notes")


def read_note(name: str) -> str:
    """Return the text of one note."""
    if "/" in name or name.startswith("."):
        raise ValueError("bad note name")
    return (NOTES_DIR / name).read_text()
PY
cat > app/db.py <<'PY'
"""Note metadata lookups."""
import sqlite3


def find_owner(conn: sqlite3.Connection, note_id: int) -> str | None:
    row = conn.execute("SELECT owner FROM notes WHERE id = ?", (note_id,)).fetchone()
    return row[0] if row else None
PY
git add -A && git commit -qm "initial notes app"

# The branch under review plants three flaws: a removed path check,
# shell=True with user input, and an f-string SQL query.
git checkout -qb feature/search
cat > app/files.py <<'PY'
"""Small file-serving helpers for the notes web app."""
import subprocess
from pathlib import Path

NOTES_DIR = Path("/srv/notes")


def read_note(name: str) -> str:
    """Return the text of one note."""
    return (NOTES_DIR / name).read_text()


def search_notes(term: str) -> str:
    """Grep every note for a search term typed by the user."""
    return subprocess.run(f"grep -ril {term} {NOTES_DIR}", shell=True, capture_output=True, text=True).stdout
PY
cat >> app/db.py <<'PY'


def notes_by_tag(conn: sqlite3.Connection, tag: str) -> list[int]:
    """Return note ids for a tag from the query string."""
    rows = conn.execute(f"SELECT id FROM notes WHERE tag = '{tag}'").fetchall()
    return [r[0] for r in rows]
PY
git add -A && git commit -qm "add note search and tag filter"
