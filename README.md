# sanmi-dict

[sanmi](https://github.com/cympfh/sanmi)（Windows 用の IME）のための、自分用の単語表です。

## 中身

`words.tsv` が単語表のすべてです。日本語・中国語・英語の語が 1 つのファイルに入っています。1 行に 1 語で、列は TAB で区切ります。

```
言語<TAB>読み<TAB>表記[<TAB>コスト[<TAB>メモ]]
```

- `#` で始まる行はコメントです。空行は無視します。
- 言語は `ja`（日本語）、`zh`（中国語）、`en`（英語）のどれかです。
- 読みは言語ごとに決まっています。
  - `ja`: ひらがな（と長音符 `ー`）だけ。
  - `zh`: 声調なしのピンイン。小文字の `a-z` だけで、空白は入れません（`zhongguo`）。
  - `en`: 打つキー。小文字で、空白は入れません（`btw` で `by the way`）。
- 表記は前後に空白を付けません。
- コストは 0 から 32767 の整数で、小さいほど先に出ます。書かなければ 5000 です。sanmi は、日本語と中国語の語を、ほかの辞書の語とコストで混ぜて並べます。英語の語は、打った綴りとユーザー辞書の語の次に出て、綴りの補正を受けず、スマート変換（Space）でも登録した英単語として扱われます。
- 4 列目を空にして 5 列目にメモを書くこともできます。メモは辞書に入りません。人が読むための欄です。
- (言語, 読み, 表記) の順に並べます（言語は `en`、`ja`、`zh` の順）。同じ項目は 2 つ書きません。

以前の形式（言語の列がなく、日本語だけの `読み<TAB>表記[<TAB>コスト[<TAB>メモ]]`）の行は、辞書のビルダーと `scripts/promote-user-dict` が今でも日本語の行として読みますが、`scripts/validate.py` は新しい形式だけを通します。

## 使い方（sanmi 側）

sanmi の設定画面の「辞書を更新」を押すと、最新のリリースにある `sanmi-dict.dict`（日本語）、`sanmi-dict-zh.dict`（中国語）、`sanmi-dict-en.dict`（英語）を `%APPDATA%\sanmi` にダウンロードします。「sanmi-dict を使う」のチェックを外すか、`config.toml` の `[dict] sanmi_dict = false` にすると、3 つとも使いません。

ユーザー辞書（Ctrl+R で登録した単語）と学習した語は、この辞書より先に出ます。

sanmi v0.7.0 より前の版は、`sanmi-dict.dict`（日本語）だけを使います。そのファイルの形式は変えていません。

## 語を足す

1. `words.tsv` に行を足し、`python3 scripts/validate.py` で形式を確かめます。
2. プルリクエストを作ります。CI が形式を確かめ、辞書を作れることを確かめます。
3. main に入ると、CI が 3 つの辞書を作ってリリースします（版は日付。同じ日に 2 回目なら `.2` が付きます）。

### Ctrl+R で登録した語をまとめて足す

sanmi の設定画面「ユーザー辞書」の「書き出し」は、日本語・中国語・英語の語を、この `words.tsv` と同じ形式（UTF-8、改行は LF、(言語, 読み, 表記) の順。コストは書かないので、足すと 5000 になります）の 1 つのファイルで出します。「クリップボードにコピー」は、その行だけをコピーします。`words.tsv` に貼ったあとは、`python3 scripts/validate.py` で確かめて並べ直してください。次のスクリプトに通せば、並べ直しまでします。

ユーザー辞書そのもの（`%APPDATA%\sanmi\user_dict.tsv`）や、設定画面の書き出しファイルは、`scripts/promote-user-dict` で `words.tsv` に移せます。

```
python3 scripts/promote-user-dict --dry-run   # 足す語だけ表示する
python3 scripts/promote-user-dict             # words.tsv に足して並べ直す
python3 scripts/promote-user-dict path/to/sanmi-user-words.tsv
python3 scripts/promote-user-dict --lang ja,en  # 言語を選ぶ
```

- 日本語・中国語・英語の語を取り出し、`words.tsv` にまだない語を足します（`--lang` で言語を選べます）。足した語のコストは `--cost`（初期値 5000）です。
- 読みは言語の決まりに直します（カタカナはひらがなに、中国語は小文字の `a-z` だけに、英語は小文字に）。直せない語は、形式に合わないので足しません。
- 書いたあとは `git diff` で確かめて、プルリクエストにします。

## ビルドとリリース

- `.github/workflows/ci.yml` が、sanmi のリポジトリ（main）の `sanmi-dictgen` で `words.tsv` から 3 つの辞書を作ります。日本語の品詞 ID は、最新の sanmi のリリースの `sanmi.dict` に合わせます（中国語と英語は品詞 ID を使いません）。
- リリースには次のファイルを置きます。
  - `sanmi-dict.dict`（日本語）、`sanmi-dict-zh.dict`（中国語）、`sanmi-dict-en.dict`（英語）: 辞書。
  - それぞれの `.sha256`: チェックサム。「辞書を更新」が確かめます。
  - `manifest.json`: 版と、ファイルごとの名前、言語、SHA-256、大きさ、項目数。先頭の `name` / `sha256` / `size` / `entries` は日本語のファイルのものです。
  - `LICENSE`
- 手元で作るには、sanmi のリポジトリで `cargo build --release -p sanmi-dictgen` をしてから、次を実行します。`-o` の隣に `sanmi-dict-zh.dict` と `sanmi-dict-en.dict` も書き出します。

  ```
  sanmi-dictgen --words -i words.tsv --main sanmi.dict --meta version=YYYYMMDD -o sanmi-dict.dict
  ```

## ライセンス

[CC0 1.0](LICENSE)（パブリックドメイン）です。
