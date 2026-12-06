#!/usr/bin/env python3
"""words.tsv の形式を確かめる.

- 空行と # で始まる行は読み飛ばす
- 各行は 読み TAB 表記 [TAB コスト [TAB メモ]]
- コストは 0 から 32767 の整数 (空でもよい)
- 読みはひらがな (と長音符 ー) だけ
- 表記の前後に空白がない
- (読み, 表記) の順に並んでいる
- 同じ (読み, 表記) が二度出ない

使い方: scripts/validate.py [words.tsv]
"""
import sys

PATH = sys.argv[1] if len(sys.argv) > 1 else "words.tsv"


def is_hiragana(s):
    return bool(s) and all("\u3041" <= c <= "\u3096" or c == "ー" for c in s)


def main():
    errors = []
    prev = None
    count = 0
    with open(PATH, encoding="utf-8") as f:
        text = f.read()
    if "\r" in text:
        errors.append("改行は LF にしてください")
    for n, line in enumerate(text.split("\n"), 1):
        line = line.rstrip("\r")
        if not line.strip() or line.startswith("#"):
            continue
        cols = line.split("\t")
        if len(cols) < 2 or len(cols) > 4:
            errors.append(f"{PATH}:{n}: 読み TAB 表記 [TAB コスト [TAB メモ]] の形にしてください")
            continue
        reading, word = cols[0], cols[1]
        cost = cols[2].strip() if len(cols) > 2 else ""
        if cost and not (cost.isascii() and cost.isdigit() and int(cost) <= 32767):
            errors.append(f"{PATH}:{n}: コストは 0 から 32767 の整数にしてください: {cost!r}")
        if not is_hiragana(reading):
            errors.append(f"{PATH}:{n}: 読みはひらがなだけにしてください: {reading!r}")
        if not word or word != word.strip():
            errors.append(f"{PATH}:{n}: 表記が空か、前後に空白があります: {word!r}")
        key = (reading, word)
        if prev is not None:
            if key == prev:
                errors.append(f"{PATH}:{n}: 同じ項目が二度あります: {reading}\t{word}")
            elif key < prev:
                errors.append(f"{PATH}:{n}: 並び順が違います ({reading} {word} が {prev[0]} {prev[1]} の後にあります)")
        prev = key
        count += 1
    for e in errors:
        print(e, file=sys.stderr)
    if errors:
        sys.exit(1)
    print(f"{PATH}: {count} 項目, 問題なし")


main()
