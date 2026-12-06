#!/usr/bin/env python3
"""words.tsv の形式を確かめる.

- 空行と # で始まる行は読み飛ばす
- 各行は 言語 TAB 読み TAB 表記 [TAB コスト [TAB メモ]]
- 言語は ja / zh / en
- 読みの規則は言語ごと:
    ja  ひらがな (と長音符 ー) だけ
    zh  声調なしのピンイン. 小文字の a-z だけ (空白なし)
    en  打つキー. 小文字で, 空白と制御文字なし, 64 文字まで
- コストは 0 から 32767 の整数 (空でもよい)
- 表記の前後に空白がない (255 バイトまで)
- (言語, 読み, 表記) の順に並んでいる
- 同じ (言語, 読み, 表記) が二度出ない

使い方: scripts/validate.py [words.tsv]
"""
import sys

PATH = sys.argv[1] if len(sys.argv) > 1 else "words.tsv"
LANGS = ("ja", "zh", "en")


def reading_problem(lang, s):
    """読みが lang の規則に合わないときの理由 (合うなら None)."""
    if lang == "ja":
        if s and all("\u3041" <= c <= "\u3096" or c == "ー" for c in s):
            return None
        return "ja の読みはひらがな (と ー) だけにしてください"
    if lang == "zh":
        if s and all("a" <= c <= "z" for c in s):
            return None
        return "zh の読みは声調なしのピンイン (小文字の a-z だけ, 空白なし) にしてください"
    if (
        s
        and len(s) <= 64
        and not any(c.isspace() or ord(c) < 0x20 or c.isupper() for c in s)
    ):
        return None
    return "en の読みは打つキー (小文字, 空白なし, 64 文字まで) にしてください"


def main():
    errors = []
    prev = None
    count = 0
    counts = {l: 0 for l in LANGS}
    with open(PATH, encoding="utf-8") as f:
        text = f.read()
    if "\r" in text:
        errors.append("改行は LF にしてください")
    for n, line in enumerate(text.split("\n"), 1):
        line = line.rstrip("\r")
        if not line.strip() or line.startswith("#"):
            continue
        cols = line.split("\t")
        if len(cols) < 3 or len(cols) > 5:
            errors.append(
                f"{PATH}:{n}: 言語 TAB 読み TAB 表記 [TAB コスト [TAB メモ]] の形にしてください"
            )
            continue
        lang, reading, word = cols[0], cols[1], cols[2]
        cost = cols[3].strip() if len(cols) > 3 else ""
        if lang not in LANGS:
            errors.append(f"{PATH}:{n}: 言語は ja / zh / en のどれかにしてください: {lang!r}")
            continue
        if cost and not (cost.isascii() and cost.isdigit() and int(cost) <= 32767):
            errors.append(f"{PATH}:{n}: コストは 0 から 32767 の整数にしてください: {cost!r}")
        why = reading_problem(lang, reading)
        if why:
            errors.append(f"{PATH}:{n}: {why}: {reading!r}")
        if not word or word != word.strip():
            errors.append(f"{PATH}:{n}: 表記が空か、前後に空白があります: {word!r}")
        elif len(word.encode("utf-8")) > 255:
            errors.append(f"{PATH}:{n}: 表記が長すぎます (255 バイトまで): {word!r}")
        key = (lang, reading, word)
        if prev is not None:
            if key == prev:
                errors.append(f"{PATH}:{n}: 同じ項目が二度あります: {lang}\t{reading}\t{word}")
            elif key < prev:
                errors.append(
                    f"{PATH}:{n}: 並び順が違います ({lang} {reading} {word} が {prev[0]} {prev[1]} {prev[2]} の後にあります)"
                )
        prev = key
        count += 1
        counts[lang] += 1
    for e in errors:
        print(e, file=sys.stderr)
    if errors:
        sys.exit(1)
    detail = ", ".join(f"{l} {counts[l]}" for l in LANGS)
    print(f"{PATH}: {count} 項目 ({detail}), 問題なし")


main()
