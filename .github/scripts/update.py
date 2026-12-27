#!/usr/bin/env python3
"""Point the Umbrel package at the newest stable PancakeSlicer image.

The stable version is the x.y.z tag that has the same digest as `latest` on Docker Hub.
Changes nothing if the package is already up to date.
"""
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

IMAGE = "zimengxiong/pancakeslicer"
APP = Path(__file__).resolve().parents[2] / "pancake-slicer"
COMPOSE = APP / "docker-compose.yml"
MANIFEST = APP / "umbrel-app.yml"


def hub(path):
    url = f"https://hub.docker.com/v2/repositories/{IMAGE}/tags{path}"
    with urllib.request.urlopen(url, timeout=30) as response:
        return json.load(response)


def key(version):
    return tuple(map(int, version.split(".")))


def replace(text, pattern, new):
    text, count = re.subn(pattern, lambda _: new, text, flags=re.M)
    if count != 1:
        sys.exit(f"Expected exactly one match for {pattern!r}, found {count}")
    return text


def output(name, value):
    print(f"{name}={value}")
    if "GITHUB_OUTPUT" in os.environ:
        with open(os.environ["GITHUB_OUTPUT"], "a") as file:
            file.write(f"{name}={value}\n")


compose, manifest = COMPOSE.read_text(), MANIFEST.read_text()
# A suffix such as 0.6.0-1 marks a change to the package only.
current = re.search(r'^version: "(\d+\.\d+\.\d+)(?:-\d+)?"$', manifest, re.M).group(1)

latest = hub("/latest")
digest = latest["digest"]
if not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
    sys.exit(f"Unexpected digest {digest!r}")

tags = [t for t in hub("?page_size=100&ordering=last_updated")["results"] if t.get("digest") == digest]
versions = [t["name"] for t in tags if re.fullmatch(r"\d+\.\d+\.\d+", t["name"])]
if not versions:
    sys.exit("No version tag matches `latest`; a release may be in progress. The next run tries again.")
version = max(versions, key=key)

if f"{IMAGE}:{version}@{digest}" in compose and version == current:
    print(f"Already up to date ({current})")
    output("changed", "false")
    sys.exit()
if key(version) < key(current):
    sys.exit(f"Upstream `latest` ({version}) is older than the packaged version ({current})")

missing = {"amd64", "arm64"} - {i["architecture"] for i in latest["images"]}
if missing:
    sys.exit(f"{version} has no image for: {', '.join(sorted(missing))}")

notes = (
    f"Updates PancakeSlicer to version {version}. "
    f"See what's new: https://github.com/ZimengXiong/PancakeSlicer/releases/tag/v{version}"
)
COMPOSE.write_text(replace(compose, rf"(?<=image: ){IMAGE}:\S+$", f"{IMAGE}:{version}@{digest}"))
manifest = replace(manifest, r"^version: .*$", f'version: "{version}"')
manifest = replace(manifest, r"^releaseNotes: .*$", f"releaseNotes: {json.dumps(notes)}")
MANIFEST.write_text(manifest)
output("changed", "true")
output("version", version)
