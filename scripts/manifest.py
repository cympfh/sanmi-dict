#!/usr/bin/env python3
"""公開する辞書の manifest.json を書く.

使い方: scripts/manifest.py VERSION OUT_DIR WORDS_TSV > manifest.json

OUT_DIR の sanmi-dict.dict (日本語), sanmi-dict-zh.dict (中国語),
sanmi-dict-en.dict (英語) を並べる. 先頭の name / sha256 / size / entries は
日本語のファイルのもの (以前の manifest.json と同じ読み方ができる).
"""
import hashlib
import json
import os
import sys

version, out_dir, words_path = sys.argv[1:4]
FILES = (
    ("ja", "sanmi-dict.dict"),
    ("zh", "sanmi-dict-zh.dict"),
    ("en", "sanmi-dict-en.dict"),
)

counts = {"ja": 0, "zh": 0, "en": 0}
for line in open(words_path, encoding="utf-8"):
    line = line.rstrip("\r\n")
    if line.strip() and not line.startswith("#"):
        counts[line.split("\t", 1)[0]] += 1

files = []
for lang, name in FILES:
    data = open(os.path.join(out_dir, name), "rb").read()
    files.append(
        {
            "name": name,
            "lang": lang,
            "sha256": hashlib.sha256(data).hexdigest(),
            "size": len(data),
            "entries": counts[lang],
        }
    )
ja = files[0]
json.dump(
    {
        "name": ja["name"],
        "version": version,
        "sha256": ja["sha256"],
        "size": ja["size"],
        "entries": ja["entries"],
        "total_entries": sum(counts.values()),
        "files": files,
        "license": "CC0-1.0",
    },
    sys.stdout,
    ensure_ascii=False,
    indent=2,
)
print()
