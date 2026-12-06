# sanmi-dict

[sanmi](https://github.com/cympfh/sanmi)（Windows 用の IME）のための、自分用の単語表です。Mozc の辞書にも、sanmi の追加辞書（SudachiDict）にもない語だけを、手で書き足していきます。

## 中身

- `words.tsv` が単語表のすべてです。1 行に 1 語で、列は TAB で区切ります。

  ```
  読み(ひらがな)<TAB>表記[<TAB>メモ]
  ```

  - `#` で始まる行はコメントです。空行は無視します。
  - 読みはひらがな（と長音符 `ー`）だけにします。表記は前後に空白を付けません。
  - 3 列目のメモは辞書に入りません。人が読むための欄です。
  - (読み, 表記) の順に並べます。同じ項目は 2 つ書きません。
- 「Mozc か SudachiDict にすでにある語」は置きません。CI が `sanmi-dictgen --ja-words-check --strict` で調べ、あれば失敗します。

## 使い方（sanmi 側）

sanmi の設定画面の「辞書を更新」を押すと、最新のリリースにある `sanmi-dict.dict` を `%APPDATA%\sanmi` にダウンロードします。「sanmi-dict を使う」のチェックを外すか、`config.toml` の `[dict] sanmi_dict = false` にすると使いません。

この辞書の語は、同じ読みのほかの候補（Mozc、追加辞書）よりかならず後ろに出ます。普通の語を押しのけません。ほかに候補がない読みでは、この辞書の語がそのまま変換結果になります。ユーザー辞書（Ctrl+R で登録した単語）と、学習した語は、それより先に出ます。

## 語を足す

1. `words.tsv` に行を足し、`python3 scripts/validate.py` で形式を確かめます。
2. プルリクエストを作ります。CI が形式と「すでにある語でないこと」を調べます。
3. main に入ると、CI が `sanmi-dict.dict` を作ってリリースします（版は日付。同じ日に 2 回目なら `.2` が付きます）。

### Ctrl+R で登録した語をまとめて足す

sanmi のユーザー辞書（`%APPDATA%\sanmi\user_dict.tsv`）にためた語は、`scripts/promote-user-dict` で `words.tsv` に移せます。

```
python3 scripts/promote-user-dict --dry-run   # 足す語だけ表示する
python3 scripts/promote-user-dict             # words.tsv に足して並べ直す
```

- 日本語（`j`）の語だけを取り出します。
- 読みがひらがなでない語と、すでに `words.tsv` にある語、Mozc / SudachiDict がすでに持っている語は外します。
- 持っているかどうかの確認には、sanmi の `sanmi-dictgen`（sanmi のリポジトリで `cargo build --release -p sanmi-dictgen`）と、インストール済みの `sanmi.dict`、`sanmi-ja-extra.dict` を使います。場所は `--dictgen`、`--main`、`--extra`（または環境変数 `SANMI_DICTGEN`、`SANMI_MAIN_DICT`、`SANMI_EXTRA_DICT`）で渡します。`--main` の初期値は `C:\Program Files\sanmi\sanmi.dict` です。確認しないで足すときは `--no-check` を付けます。
- 書いたあとは `git diff` で確かめて、プルリクエストにします。

## ビルドとリリース

- `.github/workflows/ci.yml` が、sanmi のリポジトリ（main）を取ってきて、Mozc の辞書と追加辞書を作り、`sanmi-dictgen --ja-words` で `words.tsv` から `sanmi-dict.dict` を作ります。
- リリースには次のファイルを置きます。
  - `sanmi-dict.dict`: 辞書。形式は sanmi の追加辞書と同じです。
  - `sanmi-dict.dict.sha256`: チェックサム。「辞書を更新」が確かめます。
  - `manifest.json`: 名前、版、SHA-256、大きさ、項目数。
  - `LICENSE`
- 辞書は sanmi の `sanmi.dict` の品詞 ID に合わせて作ります。合わない `sanmi.dict` では使われません。

## ライセンス

[CC0 1.0](LICENSE)（パブリックドメイン）です。取り込んだ外部のデータはありません。
