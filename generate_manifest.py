#!/usr/bin/env python3

import json
import hashlib
from pathlib import Path
from datetime import date
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent
REPO = "netgee-k/xlayers-soundfonts"
BRANCH = "mt5"

def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def category(path):
    parts = path.relative_to(ROOT).parts

    if len(parts) >= 3 and parts[0] == "Imported-ZanderJaz":
        return parts[2].lower()

    if len(parts) >= 2:
        return parts[0].lower().replace(" ", "-")

    return "general"

soundfonts = []

for path in sorted(ROOT.rglob("*")):
    if not path.is_file() or path.suffix.lower() not in (".sf2", ".sf3"):
        continue

    relative = path.relative_to(ROOT).as_posix()
    encoded = "/".join(quote(part) for part in relative.split("/"))

    soundfonts.append({
        "id": hashlib.sha256(relative.encode()).hexdigest()[:16],
        "name": path.stem.replace("%20", " ").replace("_", " "),
        "filename": path.name,
        "path": relative,
        "author": "See original source",
        "size_bytes": path.stat().st_size,
        "sha256": sha256(path),
        "url": f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/{encoded}",
        "category": category(path),
        "license": "See original source; redistribution rights not verified"
    })

manifest = {
    "version": 1,
    "updated": date.today().isoformat(),
    "repository": f"https://github.com/{REPO}",
    "branch": BRANCH,
    "soundfonts": soundfonts
}

output = ROOT / "sf2-manifest.json"
output.write_text(json.dumps(manifest, indent=2) + "\n")

print(f"Generated {output}")
print(f"Total SoundFonts: {len(soundfonts)}")
print(f"Total size: {sum(s['size_bytes'] for s in soundfonts) / 1024 / 1024:.2f} MB")
