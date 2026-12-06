#!/usr/bin/env python3
"""公開する辞書の manifest.json を書く.

使い方: scripts/manifest.py VERSION DICT_FILE WORDS_TSV > manifest.json
"""
import hashlib
import json
import os
import sys

version, dict_path, words_path = sys.argv[1:4]
data = open(dict_path, "rb").read()
entries = 0
for line in open(words_path, encoding="utf-8"):
    if line.strip() and not line.startswith("#"):
        entries += 1
json.dump(
    {
        "name": os.path.basename(dict_path),
        "version": version,
        "sha256": hashlib.sha256(data).hexdigest(),
        "size": len(data),
        "entries": entries,
        "license": "CC0-1.0",
    },
    sys.stdout,
    ensure_ascii=False,
    indent=2,
)
print()
