#!/usr/bin/env python3
"""Writes apps/released.json from a checkout of github.com/hansjlachmann/goeasyerp-apps.

Name and publisher come from each app's own application.yaml, at the commit in the app list.
The workflow update-apps.yml runs it daily. By hand (needs PyYAML):
  git clone https://github.com/hansjlachmann/goeasyerp-apps /tmp/apps
  python3 scripts/fetch-apps.py /tmp/apps
Anything unexpected stops it, and the website keeps the list it has.
"""
import glob, json, os, re, sys, urllib.request
import yaml

LIMIT = 64 * 1024


def check(path, name, value, pattern):
    if not isinstance(value, str) or not re.fullmatch(pattern, value):
        sys.exit(f"{path}: '{name}' is missing or not valid")
    return value


def text(path, name, value, longest):
    if not isinstance(value, str) or not 0 < len(value.strip()) <= longest:
        sys.exit(f"{path}: '{name}' must be a text of 1 to {longest} characters")
    return value.strip()


def load(path):
    app = yaml.safe_load(open(path, encoding="utf-8"))
    if app.get("status") == "withdrawn":
        return None
    release = next((r for r in app.get("releases") or [] if not r.get("withdrawn")), None)
    if release is None:
        return None
    app_id = check(path, "id", app.get("id"), r"[0-9a-f-]{36}")
    repo = check(path, "repository", app.get("repository"), r"https://github\.com/[\w-]+/[\w-][\w.-]*")
    folder = app.get("folder") or "."
    if folder != ".":
        check(path, "folder", folder, r"[\w-]+(/[\w-]+)*")
    commit = check(path, "commit", release.get("commit"), r"[0-9a-f]{40}")
    version = check(path, "version", str(release.get("version")), r"\d+\.\d+\.\d+")

    file = "application.yaml" if folder == "." else f"{folder}/application.yaml"
    url = f"{repo.replace('https://github.com/', 'https://raw.githubusercontent.com/')}/{commit}/{file}"
    with urllib.request.urlopen(url, timeout=30) as answer:
        body = answer.read(LIMIT + 1)
    if len(body) > LIMIT:
        sys.exit(f"{url}: the file is too large")
    manifest = yaml.safe_load(body)["application"]
    if manifest.get("id") != app_id or str(manifest.get("version")) != version:
        sys.exit(f"{url}: the id or the version is not the one in the app list")

    return {
        "name": text(url, "name", manifest.get("name"), 80),
        "publisher": text(url, "publisher", manifest.get("publisher"), 80),
        "prefix": check(url, "prefix", manifest.get("prefix"), r"[a-z][a-z0-9]*"),
        "description": text(path, "description", app["description"]["en-US"], 300),
        "category": check(path, "category", app.get("category"), r"[a-z-]+"),
        "license": text(path, "license", app.get("license"), 40),
        "status": check(path, "status", app.get("status"), "active|deprecated"),
        "repository": repo,
        "folder": folder,
        "version": version,
        "tag": check(path, "tag", release.get("tag"), r"[\w.-]+"),
        "base_min": check(path, "base_min", str(release.get("base_min")), r"\d+\.\d+\.\d+"),
        "released": check(path, "released", str(release.get("released")), r"\d{4}-\d\d-\d\d"),
    }


paths = sorted(glob.glob(os.path.join(sys.argv[1], "apps", "*.yaml")))
if not paths:
    sys.exit("no apps found: is this a checkout of goeasyerp-apps?")
apps = sorted(filter(None, map(load, paths)), key=lambda a: a["name"].lower())
with open("apps/released.json", "w", encoding="utf-8") as f:
    json.dump(apps, f, ensure_ascii=False, indent=2)
    f.write("\n")
print(f"{len(apps)} released apps written to apps/released.json")
