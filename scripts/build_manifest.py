#!/usr/bin/env python3
"""Generate data/manifest.json: sha256 + size for every staged data
file (allowlist from scripts/stage_site.py). Run after data changes;
the checker recomputes hashes and fails on mismatch."""
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import stage_site  # noqa: E402


def staged_data_files():
    files = list(stage_site.DATA_FILES)
    atlas = os.path.join(ROOT, stage_site.ATLAS_DIR)
    files += [f"{stage_site.ATLAS_DIR}/{n}"
              for n in sorted(os.listdir(atlas))
              if os.path.isfile(os.path.join(atlas, n))
              and not any(x in n for x in
                          stage_site.EXCLUDED_SUBSTRINGS)]
    with open(os.path.join(ROOT, "data/registry.json"),
              encoding="utf-8") as fh:
        registry = json.load(fh)
    for ind in registry["indicators"]:
        if ind["series_file"] not in files:
            files.append(ind["series_file"])
    return sorted(set(files) - {"data/manifest.json"})


def main():
    entries = []
    for rel in staged_data_files():
        path = os.path.join(ROOT, rel)
        data = open(path, "rb").read()
        entries.append({"path": rel, "bytes": len(data),
                        "sha256": hashlib.sha256(data).hexdigest()})
    manifest = {"generated": "2026-12-26", "version": "1.0.0",
                "note": "sha256 of staged data files; regenerate with "
                        "scripts/build_manifest.py after data changes",
                "files": entries}
    with open(os.path.join(ROOT, "data/manifest.json"), "w",
              encoding="utf-8") as fh:
        fh.write(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n")
    print(f"manifest: {len(entries)} files")


if __name__ == "__main__":
    main()
