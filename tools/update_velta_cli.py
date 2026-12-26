#!/usr/bin/env python3
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

REPO = "pbuzdin/velta"
UA = "scoop-bucket-velta-cli-updater"
TAG_RE = re.compile(r"cli-v(\d+)\.(\d+)\.(\d+)")
SHA_RE = re.compile(r"[0-9a-f]{64}")


def api_headers():
    h = {"User-Agent": UA, "Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN"):
        h["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    return h


def get_text(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
        return r.read().decode("utf-8")


def latest_stable():
    url = f"https://api.github.com/repos/{REPO}/releases?per_page=30"
    with urllib.request.urlopen(urllib.request.Request(url, headers=api_headers()), timeout=30) as r:
        releases = json.load(r)
    best = None
    for rel in releases:
        if rel.get("draft"):
            continue
        m = TAG_RE.fullmatch(rel.get("tag_name", ""))
        if not m:
            continue
        key = tuple(int(g) for g in m.groups())
        if best is None or key > best[0]:
            best = (key, rel)
    return best[1] if best else None


rel = latest_stable()
if not rel:
    sys.exit("no stable cli-vX.Y.Z release found")

tag = rel["tag_name"]
ver = tag[len("cli-v"):]
sums_url = next(
    (a["browser_download_url"] for a in rel["assets"] if a["name"] == "SHA256SUMS-packages.txt"),
    None,
)
if not sums_url:
    print(f"{tag} has no SHA256SUMS-packages.txt yet; skipping")
    sys.exit(0)

sums = {}
for line in get_text(sums_url).splitlines():
    parts = line.split()
    if len(parts) == 2:
        sums[parts[1].lstrip("*")] = parts[0]

zip_name = f"velta-{ver}-windows-x86_64.zip"
sha = sums.get(zip_name, "")
if not SHA_RE.fullmatch(sha):
    sys.exit(f"missing hash for {zip_name} in SHA256SUMS-packages.txt")

manifest = {
    "version": ver,
    "description": "Minimal, secure CLI and TUI for Velta",
    "homepage": "https://github.com/pbuzdin/velta",
    "license": "GPL-3.0-only",
    "url": f"https://github.com/pbuzdin/velta/releases/download/{tag}/{zip_name}",
    "hash": sha,
    "bin": "velta.exe",
}
out = Path("bucket/velta-cli.json")
out.parent.mkdir(parents=True, exist_ok=True)
data = (json.dumps(manifest, indent=4) + "\n").encode("utf-8")
if not out.exists() or out.read_bytes() != data:
    out.write_bytes(data)
    print(f"wrote {out} for {ver}")
else:
    print(f"manifest already at {ver}")
