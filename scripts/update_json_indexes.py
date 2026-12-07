#!/usr/bin/env python3
"""Refresh file listings in repository index.json manifests."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]


def refresh_manifests(value: Any) -> bool:
    """Refresh each manifest-like object's files list, preserving its URL style."""
    changed = False

    if isinstance(value, dict):
        location = value.get("location")
        files = value.get("files")
        if isinstance(location, str) and isinstance(files, list):
            directory = (ROOT / location.lstrip("/")).resolve()
            if directory == ROOT or ROOT in directory.parents:
                existing_locations = [
                    item.get("location")
                    for item in files
                    if isinstance(item, dict) and isinstance(item.get("location"), str)
                ]
                absolute_urls = any(item.startswith("/") for item in existing_locations)
                entries = []
                if directory.is_dir():
                    for path in sorted(directory.iterdir(), key=lambda item: item.name.casefold()):
                        if not path.is_file() or path.name == "index.json":
                            continue
                        file_location = path.name
                        if absolute_urls:
                            base = location.rstrip("/")
                            file_location = f"{base}/{path.name}" if base else f"/{path.name}"
                        entries.append({"name": path.name, "location": file_location})

                if files != entries:
                    value["files"] = entries
                    changed = True

        for child in value.values():
            changed = refresh_manifests(child) or changed

    elif isinstance(value, list):
        for child in value:
            changed = refresh_manifests(child) or changed

    return changed


def main() -> None:
    manifests = sorted(ROOT.rglob("index.json"))
    for manifest in manifests:
        data = json.loads(manifest.read_text(encoding="utf-8"))
        if refresh_manifests(data):
            manifest.write_text(
                json.dumps(data, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            print(f"Updated {manifest.relative_to(ROOT)}")
        else:
            print(f"Already current: {manifest.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
