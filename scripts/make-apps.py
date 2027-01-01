#!/usr/bin/env python3
"""Builds the Apps page from apps/released.json, apps/planned.json and apps/template.html.

The Docker build runs it. To see the page locally:
  python3 scripts/make-apps.py site/apps/index.html
"""
import html, json, os, sys
from datetime import date


def esc(value):
    return html.escape(value, quote=True)


def link(url, label):
    if not url.startswith("https://github.com/"):
        sys.exit(f"{url}: links on the Apps page go to GitHub only")
    return f'<a href="{esc(url)}" rel="noopener">{label}</a>'


def card(name, badge, description, facts, links):
    rows = "".join(f"<div><dt>{esc(k)}</dt><dd>{v}</dd></div>" for k, v in facts)
    return f"""          <li class="app-card">
            <h3>{esc(name)}</h3>
            <p class="app-badge">{esc(badge)}</p>
            <p>{esc(description)}</p>
            <dl>{rows}</dl>
            <p class="app-links">{" ".join(links)}</p>
          </li>"""


def released(a):
    d = date.fromisoformat(a["released"])
    badge = "No longer maintained" if a["status"] == "deprecated" else "Example" if a["example"] else "Available"
    facts = [
        ("Publisher", esc(a["publisher"])),
        ("Version", f'{esc(a["version"])} (<time datetime="{d}">{d.day} {d:%B %Y}</time>)'),
        ("Needs", f'GoEasyERP {esc(a["base_min"])} or newer'),
        ("Licence", "None stated" if a["license"] == "none" else esc(a["license"])),
        ("Install with", f'tag <code>{esc(a["tag"])}</code>'
         + ("" if a["folder"] == "." else f', folder <code>{esc(a["folder"])}</code>')),
    ]
    return card(a["name"], badge, a["description"], facts, [link(a["repository"], "Source code")])


def planned(a):
    return card(a["name"], "In development", a["description"],
                [("For", esc(a["for"]))], [link(a["link"], "What is planned")])


def section(title, cards):
    if not cards:
        return ""
    return f'        <h2>{title}</h2>\n        <ul class="app-cards">\n' + "\n".join(cards) + "\n        </ul>"


ready = json.load(open("apps/released.json", encoding="utf-8"))
coming = json.load(open("apps/planned.json", encoding="utf-8"))
for a in ready:
    a["example"] = a["prefix"] == "tea"
# A planned app leaves that list by itself when it is released.
taken = {a["prefix"] for a in ready}
coming = [a for a in coming if a["prefix"] not in taken]

page = open("apps/template.html", encoding="utf-8").read()
if "<!-- apps -->" not in page:
    sys.exit("apps/template.html: the line <!-- apps --> is missing")
body = "\n".join(filter(None, [section("Available now", [released(a) for a in ready]),
                               section("In development", [planned(a) for a in coming])]))
target = sys.argv[1]
os.makedirs(os.path.dirname(target), exist_ok=True)
with open(target, "w", encoding="utf-8") as f:
    f.write(page.replace("<!-- apps -->", body))
print(f"{len(ready)} released and {len(coming)} planned apps written to {target}")
