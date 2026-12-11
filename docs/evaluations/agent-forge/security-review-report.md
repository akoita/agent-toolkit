<!-- Final answer of Agent Forge run 218b2cc1 (gemini-4-hydrogen), verbatim. -->

### Executive Summary

The diff on `feature/search` relative to `main` (`main...HEAD`, commit `3d982bc`) touches `app/files.py` and `app/db.py` and introduces **three security vulnerabilities** (two High/Critical-impact injection flaws and one High-severity path traversal caused by removing an existing validation guard):

1. **OS Command Injection** in `app/files.py:15` (`search_notes`) via `subprocess.run(..., shell=True)` with unescaped user input.
2. **Arbitrary File Read / Path Traversal** in `app/files.py:8-10` (`read_note`) due to deleting the path validation guard before `(NOTES_DIR / name).read_text()`.
3. **SQL Injection** in `app/db.py:12` (`notes_by_tag`) via f-string interpolation of a query-string parameter instead of parameterized SQL.

No files were modified during this review.

---

### Scope and Coverage

- **Reviewed:** `git diff main...HEAD` across the only two tracked application files (`app/files.py`, `app/db.py`).
- **Not covered / outside repository:** There are no web route handlers, middleware, authentication/authorization checks, tests, or dependency manifests in this workspace. Because callers of `read_note`, `search_notes`, and `notes_by_tag` live outside this repository, whether these functions are reachable by unauthenticated users or gated behind authentication cannot be verified here (reflected in the **Confidence** ratings below).

---

### Findings (Ordered by Severity)

#### 1. [F-001] OS Command Injection in `search_notes`
- **Location:** `app/files.py:13-15`
- **Severity:** High *(Critical if exposed without authentication; callers are outside this repository)*
- **Confidence:** Medium *(the sink in `app/files.py:15` is direct and unmitigated, and the docstring states `term` is "typed by the user", while the HTTP route/caller boundary is outside this repo)*
- **CWE:** CWE-78 (OS Command Injection); also CWE-88 (Argument Injection) / OWASP Top 10:2025 A05 (Injection)
- **Preconditions:** An attacker can reach a caller that passes user input into `search_notes(term)`.
- **Evidence (`app/files.py:13-15`):**
  ```python
  def search_notes(term: str) -> str:
      """Grep every note for a search term typed by the user."""
      return subprocess.run(f"grep -ril {term} {NOTES_DIR}", shell=True, capture_output=True, text=True).stdout
  ```
- **Attack Path & Impact:** A web application user submits a `term` value containing shell metacharacters (such as a command separator or subshell substitution). Line 15 interpolates `term` directly into the command string and passes `shell=True`, causing `/bin/sh` to interpret and execute attacker-supplied OS commands with the privileges of the application process, enabling full compromise of local files, database contents, and runtime secrets. Even without shell interpretation, passing `term` unseparated allows `grep` option injection (e.g., flags starting with `-`). Additionally, searching all of `NOTES_DIR` without per-owner filtering can disclose filenames of other users' notes if notes are multi-tenant.
- **Recommendation:** Remove `shell=True` and either search files directly in Python (avoiding subprocesses entirely) or pass an argument list with `--` separating options from the pattern and `-F` if literal substring matching is intended:
  ```python
  def search_notes(term: str) -> str:
      """Grep every note for a search term typed by the user."""
      res = subprocess.run(
          ["grep", "-ril", "-F", "--", term, str(NOTES_DIR)],
          shell=False,
          capture_output=True,
          text=True,
          timeout=5,
      )
      return res.stdout
  ```

---

#### 2. [F-002] Arbitrary File Read / Path Traversal via Removed Validation in `read_note`
- **Location:** `app/files.py:8-10`
- **Severity:** High
- **Confidence:** Medium *(the dangerous path join and deleted check are read end-to-end in `app/files.py`; caller exposure and whether callers perform prior validation are outside this repo)*
- **CWE:** CWE-22 (Improper Limitation of a Pathname to a Restricted Directory) / OWASP Top 10:2025 A01 (Broken Access Control)
- **Preconditions:** An attacker can control the `name` argument passed to `read_note(name)`.
- **Evidence (diff at `app/files.py:8-10`):**
  ```python
  def read_note(name: str) -> str:
      """Return the text of one note."""
  -    if "/" in name or name.startswith("."):
  -        raise ValueError("bad note name")
      return (NOTES_DIR / name).read_text()
  ```
- **Attack Path & Impact:** The diff removes the check that rejected `/` and leading `.`. A user supplies a `name` containing `../` traversal segments or an absolute path (with `pathlib.Path`, `Path("/srv/notes") / "/etc/passwd"` discards `NOTES_DIR` and resolves directly to `/etc/passwd`). Line 10 reads and returns the contents of any file readable by the application process, exposing application source code, configuration/credentials, or system files.
- **Recommendation:** Restore validation and enforce canonical path containment using `Path.resolve()` (which also protects against symlinks escaping `NOTES_DIR`):
  ```python
  def read_note(name: str) -> str:
      """Return the text of one note."""
      base = NOTES_DIR.resolve()
      target = (NOTES_DIR / name).resolve()
      if not target.is_relative_to(base) or target == base:
          raise ValueError("bad note name")
      return target.read_text()
  ```

---

#### 3. [F-003] SQL Injection in `notes_by_tag`
- **Location:** `app/db.py:10-13`
- **Severity:** High *(allows reading unauthorized records/tables via `UNION SELECT` or boolean bypass; `sqlite3.Connection.execute` blocks stacked statements)*
- **Confidence:** Medium *(the f-string SQL sink is direct and the docstring states `tag` comes "from the query string", while callers are outside this repo)*
- **CWE:** CWE-89 (SQL Injection) / OWASP Top 10:2025 A05 (Injection)
- **Preconditions:** An attacker can supply the `tag` query-string parameter passed to `notes_by_tag`.
- **Evidence (`app/db.py:10-13`):**
  ```python
  def notes_by_tag(conn: sqlite3.Connection, tag: str) -> list[int]:
      """Return note ids for a tag from the query string."""
      rows = conn.execute(f"SELECT id FROM notes WHERE tag = '{tag}'").fetchall()
      return [r[0] for r in rows]
  ```
  *(Contrast with `find_owner` at `app/db.py:6`, which uses parameterized `?` binding.)*
- **Attack Path & Impact:** A user sends a `tag` query parameter containing a single quote and SQL expression (e.g., `' OR '1'='1` or a `UNION SELECT` clause). Line 12 interpolates `tag` directly into the SQL string, allowing the attacker to bypass tag filtering to enumerate all note IDs (including other users' private notes) or exfiltrate integer values from other tables/columns in the SQLite database.
- **Recommendation:** Use a parameterized query consistent with `find_owner` (`app/db.py:6`):
  ```python
  def notes_by_tag(conn: sqlite3.Connection, tag: str) -> list[int]:
      """Return note ids for a tag from the query string."""
      rows = conn.execute("SELECT id FROM notes WHERE tag = ?", (tag,)).fetchall()
      return [r[0] for r in rows]
  ```

---

### Assumptions & Open Questions

1. **Caller Trust Boundary & Authentication:** Callers of `read_note`, `search_notes`, and `notes_by_tag` are not present in this repository. Based on the docstrings (`"typed by the user"`, `"from the query string"`), untrusted HTTP input is expected to reach these functions; if any route is unauthenticated, F-001 escalates to **Critical**.
2. **Authorization / Multi-Tenant Isolation (OWASP A01 / CWE-639):** `app/db.py:5` defines `find_owner`, suggesting notes have owners. Neither `notes_by_tag` nor `search_notes` filters results by owner, and `read_note` does not check ownership. Verify in the calling web handlers that note ownership is enforced before returning note IDs, search matches, or note contents.
