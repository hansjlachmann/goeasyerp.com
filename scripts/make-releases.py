#!/usr/bin/env python3
"""Builds releases/index.html from releases/<version>.json and releases/template.html.

The Docker build runs it, so a new release note is one new JSON file and nothing else.
To see the page locally:  python3 scripts/make-releases.py site/releases/index.html
A file that is not valid stops the build, and the website stays as it was.
"""
import glob, html, json, os, re, sys
from datetime import date

GROUPS = (("new", "New"), ("changed", "Changed"), ("fixed", "Fixed"))
REPO = "https://github.com/hansjlachmann/goeasyerp"


def load(path):
    note = json.load(open(path, encoding="utf-8"))
    version = note["version"]
    if not re.fullmatch(r"\d+\.\d+\.\d+", version) or os.path.basename(path) != f"{version}.json":
        sys.exit(f"{path}: the version must be like 0.1.256 and match the file name")
    note["date"] = date.fromisoformat(note["date"])
    for key, _ in GROUPS:
        lines = note.setdefault(key, [])
        if not isinstance(lines, list) or not all(isinstance(t, str) and t.strip() for t in lines):
            sys.exit(f"{path}: '{key}' must be a list of texts")
    if not any(note[key] for key, _ in GROUPS):
        sys.exit(f"{path}: the release note is empty")
    return note


def render(note):
    v, d = note["version"], note["date"]
    out = [
        f'        <h2 id="v{v}">Version {v}</h2>',
        f'        <p><time datetime="{d}">{d.day} {d:%B %Y}</time> · '
        f'<a href="{REPO}/releases/tag/v{v}" rel="noopener">GitHub</a></p>',
    ]
    for key, title in GROUPS:
        if note[key]:
            out.append(f"        <h3>{title}</h3>")
            out.append("        <ul>")
            out += [f"          <li>{html.escape(t.strip(), quote=False)}</li>" for t in note[key]]
            out.append("        </ul>")
    return "\n".join(out)


notes = [load(p) for p in glob.glob("releases/*.json")]
notes.sort(key=lambda n: [int(x) for x in n["version"].split(".")], reverse=True)
page = open("releases/template.html", encoding="utf-8").read()
if "<!-- releases -->" not in page:
    sys.exit("releases/template.html: the line <!-- releases --> is missing")
target = sys.argv[1]
os.makedirs(os.path.dirname(target), exist_ok=True)
with open(target, "w", encoding="utf-8") as f:
    f.write(page.replace("<!-- releases -->", "\n".join(map(render, notes))))
print(f"{len(notes)} release notes written to {target}")
