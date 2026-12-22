#!/usr/bin/env python3
"""Check the upstream Foxberry palette and apply updates to this JetBrains port.

The upstream source of truth is the latest GitHub release of miskiewiczm/foxberry.
For every release we compare the palette files (PALETTE.md and the two VS Code theme
JSONs) with the snapshot in .github/upstream. When something changed we:

  * store the new upstream snapshot in .github/upstream,
  * bump version references in build.gradle.kts, plugin.xml, README.md (including the
    Foxberry version badge) and generate.py,
  * propagate colors that can be mapped to an upstream theme key (see color_map.json),
  * write workflow outputs so the caller can regenerate, build and publish a release.

Colors that are JetBrains-specific derivatives (scale light/dark anchors, editor
backgrounds, diff highlights, ...) are intentionally left alone.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]
UPSTREAM = "miskiewiczm/foxberry"
API_RELEASE = f"https://api.github.com/repos/{UPSTREAM}/releases/latest"
RAW = "https://raw.githubusercontent.com/{repo}/{ref}/{path}"
PALETTE_FILES = [
    "docs/PALETTE.md",
    "themes/vscode/themes/foxberry-color-theme.json",
    "themes/vscode/themes/foxberry-contrast-color-theme.json",
]
COLOR_FILES = PALETTE_FILES[1:]
THEME_LIGHT = "foxberry-color-theme.json"
THEME_CONTRAST = "foxberry-contrast-color-theme.json"

STATE = ROOT / ".github/upstream-state.json"
SNAPSHOT = ROOT / ".github/upstream"
COLOR_MAP = ROOT / ".github/scripts/color_map.json"
GEN = ROOT / ".scratch/generate.py"
BUILD = ROOT / "build.gradle.kts"
PLUGIN = ROOT / "src/main/resources/META-INF/plugin.xml"
README = ROOT / "README.md"

HEADERS = {
    "User-Agent": "foxberry-jetbrains-upstream-sync",
    "Accept": "application/vnd.github+json",
}


def headers():
    result = dict(HEADERS)
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        result["Authorization"] = f"Bearer {token}"
    return result


def fetch(url):
    last_error = None
    for attempt in range(4):
        try:
            with urlopen(Request(url, headers=headers()), timeout=30) as response:
                return response.read()
        except Exception as exc:  # transient network/proxy failures
            last_error = exc
            if attempt < 3:
                time.sleep(1 + attempt)
    raise last_error


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def upstream_snapshot(tag):
    hashes, blobs = {}, {}
    for path in PALETTE_FILES:
        data = fetch(RAW.format(repo=UPSTREAM, ref=tag, path=path))
        hashes[path] = sha256(data)
        blobs[Path(path).name] = data
    return hashes, blobs


def load_state():
    return json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else None


def current_version():
    match = re.search(r'^version\s*=\s*"([^"]+)"', BUILD.read_text(encoding="utf-8"), re.M)
    return match.group(1) if match else None


def resolve_color(theme, locator):
    value = None
    if locator.startswith("colors:"):
        value = theme.get("colors", {}).get(locator.split(":", 1)[1])
    elif locator.startswith("token:"):
        name = locator.split(":", 1)[1]
        for token in theme.get("tokenColors", []):
            key = token.get("name") or str(token.get("scope"))[:60]
            if key == name:
                settings = token.get("settings", {})
                value = settings.get("foreground") or settings.get("background")
                break
    if isinstance(value, str) and re.match(r"^#[0-9A-Fa-f]{6}", value):
        return value[:7].upper()
    return None


def apply_colors(source, blobs):
    entries = json.loads(COLOR_MAP.read_text(encoding="utf-8"))
    themes = {
        THEME_LIGHT: json.loads(blobs[THEME_LIGHT].decode("utf-8")),
        THEME_CONTRAST: json.loads(blobs[THEME_CONTRAST].decode("utf-8")),
    }
    replacements = {}
    for entry in entries:
        old = entry.get("from")
        filename = entry.get("file")
        if not filename:
            continue
        new = resolve_color(themes[filename], entry["locator"])
        if not new:
            print(f"warning: no upstream value for {old} ({filename} {entry['locator']})", file=sys.stderr)
            continue
        if new != old:
            if old in replacements and replacements[old] != new:
                raise SystemExit(f"conflicting upstream colors for {old}: {replacements[old]} vs {new}")
            replacements[old] = new

    def substitute(match):
        base = match.group(0)[:7].upper()
        alpha = match.group(0)[7:]
        return replacements.get(base, base) + alpha

    return re.sub(r"#[0-9A-Fa-f]{6}(?:[0-9A-Fa-f]{2})?", substitute, source), len(replacements)


def update_versions(version, palette_changed):
    old = current_version()
    if not old:
        raise SystemExit("cannot read current version from build.gradle.kts")

    build = BUILD.read_text(encoding="utf-8")
    build = re.sub(r'^version\s*=\s*"[^"]+"', f'version = "{version}"', build, count=1, flags=re.M)
    BUILD.write_text(build, encoding="utf-8")

    plugin = PLUGIN.read_text(encoding="utf-8")
    plugin = plugin.replace(f"<version>{old}</version>", f"<version>{version}</version>")
    if old != version:
        kind = "palette and syntax colors updated" if palette_changed else "version sync, palette unchanged"
        note = f"      <li><b>{version}</b> — Synced with upstream Foxberry v{version} ({kind}).</li>\n"
        plugin, count = re.subn(r"(<change-notes><!\[CDATA\[\s*<ul>\s*)", lambda m: m.group(1) + note, plugin, count=1)
        if count != 1:
            raise SystemExit("cannot locate change-notes list in plugin.xml")
    PLUGIN.write_text(plugin, encoding="utf-8")

    readme = README.read_text(encoding="utf-8")
    readme_replacements = [
        (f"[![Foxberry v{old}]", f"[![Foxberry v{version}]"),
        (f"badge/Foxberry-v{old}-", f"badge/Foxberry-v{version}-"),
        (f"{UPSTREAM}/releases/tag/v{old}", f"{UPSTREAM}/releases/tag/v{version}"),
        (f"foxberry-jetbrains-{old}.zip", f"foxberry-jetbrains-{version}.zip"),
    ]
    for old_text, new_text in readme_replacements:
        if old_text not in readme:
            raise SystemExit(f"cannot locate {old_text} in README.md")
        readme = readme.replace(old_text, new_text)
    README.write_text(readme, encoding="utf-8")

    gen = GEN.read_text(encoding="utf-8")
    gen = gen.replace(f"palette (v{old}).", f"palette (v{version}).")
    GEN.write_text(gen, encoding="utf-8")


def emit(**outputs):
    lines = "".join(f"{key}={value}\n" for key, value in outputs.items())
    target = os.environ.get("GITHUB_OUTPUT")
    if target:
        with open(target, "a", encoding="utf-8") as handle:
            handle.write(lines)
    else:
        print("WORKFLOW OUTPUTS:")
        print(lines, end="")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check-only", action="store_true", help="report changes without writing files")
    parser.add_argument("--init", action="store_true", help="write the initial upstream state and snapshot")
    args = parser.parse_args()

    release = json.loads(fetch(API_RELEASE).decode("utf-8"))
    tag = release["tag_name"]
    version = tag.lstrip("v")
    hashes, blobs = upstream_snapshot(tag)
    state = load_state()

    if args.init:
        STATE.write_text(
            json.dumps({"upstream": UPSTREAM, "tag": tag, "version": version, "hashes": hashes},
                       indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        SNAPSHOT.mkdir(parents=True, exist_ok=True)
        for name, data in blobs.items():
            (SNAPSHOT / name).write_bytes(data)
        emit(changed="false", version=version, tag=tag)
        print(f"initialized upstream state at {tag}")
        return

    unchanged = state and state.get("tag") == tag and state.get("hashes") == hashes
    if unchanged:
        emit(changed="false", version=version, tag=tag)
        print(f"upstream unchanged: {tag}")
        return

    if args.check_only:
        emit(changed="true", version=version, tag=tag)
        print(f"upstream changed: {state.get('tag') if state else 'none'} -> {tag}")
        return

    palette_changed = not state or any(
        state.get("hashes", {}).get(path) != hashes[path] for path in COLOR_FILES
    )

    SNAPSHOT.mkdir(parents=True, exist_ok=True)
    for name, data in blobs.items():
        (SNAPSHOT / name).write_bytes(data)
    STATE.write_text(
        json.dumps({"upstream": UPSTREAM, "tag": tag, "version": version, "hashes": hashes},
                   indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    source, color_count = apply_colors(GEN.read_text(encoding="utf-8"), blobs)
    GEN.write_text(source, encoding="utf-8")
    update_versions(version, palette_changed)

    emit(changed="true", version=version, tag=tag,
         palette_changed=str(palette_changed).lower(), colors_updated=color_count)
    print(f"applied upstream {tag}: palette_changed={palette_changed}, colors_updated={color_count}")


if __name__ == "__main__":
    main()
