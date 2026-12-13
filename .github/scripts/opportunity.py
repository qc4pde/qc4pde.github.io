"""Apply an approved opportunity suggestion to the Opportunities page.

Run by .github/workflows/opportunity.yml when an issue labelled `opportunity`
gets the `approved` label. Only people with triage or write access to the
repository can add labels, so the label itself is the approval.

The script reads the issue form, adds, changes or removes the matching entry
in _data/opportunities.yml, commits the edit to main, asks GitHub Pages to
rebuild, and comments on the issue with a link to the commit before closing
it. If the form can't be used as is, it comments with the reason and changes
nothing. Standard library only.

Local test, without git or GitHub:
    python3 .github/scripts/opportunity.py --dry-run issue-body.md
"""

import datetime
import json
import os
import re
import subprocess
import sys
from pathlib import Path

DATA = Path("_data/opportunities.yml")
FIELD_ORDER = ["title", "org", "type", "level", "url", "deadline", "cycle", "description"]

# Issue-form labels (see .github/ISSUE_TEMPLATE/opportunity-request.yml).
FORM = {
    "kind": "Kind of request",
    "title": "Program or position name",
    "org": "Organization",
    "type": "Type",
    "level": "Who can apply",
    "url": "Official program or application page",
    "deadline": 'Application deadline (YYYY-MM-DD), or "rolling"',
    "cycle": "Timing notes",
    "description": "Short description",
}
TYPES = {
    "Internship": ("internship", "Internships"),
    "Fellowship": ("fellowship", "Fellowships"),
    "Postdoc": ("postdoc", "Postdocs"),
    "School or training": ("school", "Schools"),
}
HEADER = re.compile(r"^# -+ (.+?) -+\s*$")


class FormError(Exception):
    """The suggestion can't be applied; the message is shown on the issue."""


# ---------- Reading the issue form ----------

def parse_form(body: str) -> dict[str, str]:
    """Return {form label: answer} from an issue-form body."""
    sections: dict[str, list[str]] = {}
    current = None
    for line in body.replace("\r\n", "\n").splitlines():
        if line.startswith("### "):
            current = line[4:].strip()
            sections[current] = []
        elif current is not None:
            sections[current].append(line)
    answers = {}
    for label, lines in sections.items():
        text = " ".join(l.strip() for l in lines if l.strip())
        answers[label] = "" if text == "_No response_" else text
    return answers


def read_suggestion(body: str) -> dict[str, str]:
    """Map the form to entry fields and check them."""
    raw = parse_form(body)
    s = {key: raw.get(label, "").strip() for key, label in FORM.items()}
    s["kind"] = s["kind"] or "Add"
    if s["kind"] not in ("Add", "Change", "Remove"):
        raise FormError(f"Unknown kind of request: {s['kind']!r}.")
    if not s["title"]:
        raise FormError("The program or position name is empty.")
    if s["type"]:
        if s["type"] not in TYPES:
            raise FormError(f"Unknown type: {s['type']!r}.")
        s["type"] = TYPES[s["type"]][0]
    if s["url"] and not re.match(r"^https?://\S+$", s["url"]):
        raise FormError(f"The link must be a full web address starting with https:// (got {s['url']!r}).")
    deadline = s["deadline"]
    s["rolling"] = deadline.lower() == "rolling"
    if s["rolling"]:
        s["deadline"] = ""
        s["cycle"] = s["cycle"] or "Rolling applications."
    elif deadline:
        try:
            datetime.date.fromisoformat(deadline)
        except ValueError:
            raise FormError(f"The deadline must be YYYY-MM-DD or \"rolling\" (got {deadline!r}).")
    if s["kind"] == "Add":
        missing = [FORM[k] for k in ("org", "type", "url") if not s[k]]
        if missing:
            raise FormError("To add an opportunity, fill in: " + ", ".join(missing) + ".")
    return s


# ---------- Editing the data file ----------

def quote(value: str) -> str:
    """Write a value as a YAML double-quoted string."""
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def unquote(value: str) -> str:
    """Read a single-line YAML scalar as written in this file."""
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] == '"':
        return value[1:-1].replace('\\"', '"').replace("\\\\", "\\")
    if len(value) >= 2 and value[0] == value[-1] == "'":
        return value[1:-1].replace("''", "'")
    return value


def render(entry: dict[str, str]) -> list[str]:
    """Lines for one entry, in the file's field order."""
    lines = []
    for key in FIELD_ORDER:
        if not entry.get(key):
            continue
        value = entry[key] if key == "type" else quote(entry[key])
        lines.append(("- " if not lines else "  ") + f"{key}: {value}")
    return lines


def find_entry(lines: list[str], title: str) -> tuple[int, int, dict[str, str]] | None:
    """Return (start, end, fields) of the entry with this title, ignoring case.
    fields also holds each key's original line under "<key>__line"."""
    i = 0
    while i < len(lines):
        if lines[i].startswith("- title:"):
            start, fields = i, {}
            j = i
            while j < len(lines) and (j == i or lines[j].startswith("  ")):
                key, _, value = lines[j][2:].partition(":")
                fields[key.strip()] = unquote(value)
                fields[key.strip() + "__line"] = lines[j]
                j += 1
            if fields.get("title", "").casefold() == title.casefold():
                return start, j, fields
            i = j
        else:
            i += 1
    return None


def insert_point(lines: list[str], type_key: str) -> tuple[int, bool]:
    """Index at the end of this type's section, and whether the section exists."""
    wanted = next(h for k, h in TYPES.values() if k == type_key)
    start = None
    for i, line in enumerate(lines):
        m = HEADER.match(line)
        if m and m.group(1).strip() == wanted:
            start = i
        elif m and start is not None:
            end = i
            while end > start and not lines[end - 1].strip():
                end -= 1
            return end, True
    if start is not None:
        end = len(lines)
        while end > start and not lines[end - 1].strip():
            end -= 1
        return end, True
    return len(lines), False


def apply(text: str, s: dict[str, str]) -> tuple[str, str]:
    """Return the new file text and a one-line summary of the change."""
    lines = text.splitlines()
    found = find_entry(lines, s["title"])
    if s["kind"] == "Add":
        if found:
            raise FormError(f"{s['title']!r} is already listed. Use a Change request to update it.")
        entry = {k: s[k] for k in FIELD_ORDER}
        pos, exists = insert_point(lines, s["type"])
        block = [""] + render(entry)
        if not exists:
            header = next(h for k, h in TYPES.values() if k == s["type"])
            block = ["", f"# ---------- {header} ----------"] + block
        lines[pos:pos] = block
        summary = f"Add {s['title']}"
    else:
        if not found:
            raise FormError(f"No entry named {s['title']!r} is listed. Check the name against the Opportunities page.")
        start, end, fields = found
        if s["kind"] == "Remove":
            del lines[start:end]
            if start < len(lines) and start > 0 and not lines[start].strip() and not lines[start - 1].strip():
                del lines[start]
            summary = f"Remove {fields['title']}"
        else:
            new_lines = []
            for key in FIELD_ORDER:
                prefix = "- " if not new_lines else "  "
                if key == "deadline" and s["rolling"]:
                    continue
                if key != "title" and s.get(key) and s[key] != fields.get(key):
                    value = s[key] if key == "type" else quote(s[key])
                    new_lines.append(f"{prefix}{key}: {value}")
                elif key in fields:
                    new_lines.append(prefix + fields[key + "__line"][2:])
            lines[start:end] = new_lines
            summary = f"Update {fields['title']}"
    return "\n".join(lines) + "\n", summary


# ---------- GitHub ----------

def run(*args: str) -> str:
    return subprocess.run(args, check=True, capture_output=True, text=True).stdout.strip()


def comment(number: int, text: str) -> None:
    run("gh", "issue", "comment", str(number), "--body", text)


def main() -> int:
    if len(sys.argv) == 3 and sys.argv[1] == "--dry-run":
        s = read_suggestion(Path(sys.argv[2]).read_text())
        new, summary = apply(DATA.read_text(), s)
        sys.stdout.write(new)
        print(f"\n# {summary}", file=sys.stderr)
        return 0

    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
    issue = event["issue"]
    number, sender = issue["number"], event["sender"]["login"]
    try:
        s = read_suggestion(issue.get("body") or "")
        new, summary = apply(DATA.read_text(), s)
    except FormError as err:
        comment(number, f"@{sender}, I couldn't turn this suggestion into a change: {err}\n\n"
                        "Edit the issue, then remove and re-add the `approved` label.")
        return 1

    DATA.write_text(new)
    title = f"Opportunities: {summary}"
    run("git", "config", "user.name", "github-actions[bot]")
    run("git", "config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com")
    run("git", "add", str(DATA))
    run("git", "commit", "-m", f"{title}\n\nFrom #{number}, approved by @{sender}.")
    for attempt in range(3):
        try:
            run("git", "push", "origin", "HEAD:main")
            break
        except subprocess.CalledProcessError:
            if attempt == 2:
                raise
            run("git", "pull", "--rebase", "origin", "main")
    sha = run("git", "rev-parse", "HEAD")
    repo = os.environ["GITHUB_REPOSITORY"]

    # Pushes made with the workflow token may not start a Pages build.
    try:
        run("gh", "api", "--method", "POST", f"repos/{repo}/pages/builds")
        rebuild = "The Opportunities page updates in a few minutes."
    except subprocess.CalledProcessError:
        rebuild = "The Opportunities page updates with the next push to main."

    comment(number, f"Approved by @{sender}. {summary}: "
                    f"https://github.com/{repo}/commit/{sha}\n\n{rebuild}")
    run("gh", "issue", "close", str(number), "--reason", "completed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
