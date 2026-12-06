# sanmi-dict

[sanmi](https://github.com/cympfh/sanmi)（Windows 用の IME）のための、自分用の単語表です。

## 中身

`words.tsv` が単語表のすべてです。1 行に 1 語で、列は TAB で区切ります。

```
読み(ひらがな)<TAB>表記[<TAB>コスト[<TAB>メモ]]
```

- `#` で始まる行はコメントです。空行は無視します。
- 読みはひらがな（と長音符 `ー`）だけにします。表記は前後に空白を付けません。
- コストは 0 から 32767 の整数で、小さいほど先に出ます。書かなければ 5000 です。sanmi は、この語をほかの辞書の語とコストで混ぜて並べます。
- 3 列目を空にして 4 列目にメモを書くこともできます。メモは辞書に入りません。人が読むための欄です。
- (読み, 表記) の順に並べます。同じ項目は 2 つ書きません。

## 使い方（sanmi 側）

sanmi の設定画面の「辞書を更新」を押すと、最新のリリースにある `sanmi-dict.dict` を `%APPDATA%\sanmi` にダウンロードします。「sanmi-dict を使う」のチェックを外すか、`config.toml` の `[dict] sanmi_dict = false` にすると使いません。

ユーザー辞書（Ctrl+R で登録した単語）と学習した語は、この辞書より先に出ます。

## 語を足す

1. `words.tsv` に行を足し、`python3 scripts/validate.py` で形式を確かめます。
2. プルリクエストを作ります。CI が形式を確かめ、辞書を作れることを確かめます。
3. main に入ると、CI が `sanmi-dict.dict` を作ってリリースします（版は日付。同じ日に 2 回目なら `.2` が付きます）。

### Ctrl+R で登録した語をまとめて足す

sanmi の設定画面「ユーザー辞書」の「書き出し」は、日本語の語をこの `words.tsv` と同じ形式（UTF-8、改行は LF、(読み, 表記) の順。コストは書かないので、足すと 5000 になります）で出します。「クリップボードにコピー」は、その行だけをコピーします。`words.tsv` に貼ったあとは、並び順を直す必要があるので、次のスクリプトに通すか、`python3 scripts/validate.py` で確かめて並べ直してください。

ユーザー辞書そのもの（`%APPDATA%\sanmi\user_dict.tsv`）や、設定画面の書き出しファイルは、`scripts/promote-user-dict` で `words.tsv` に移せます。

```
python3 scripts/promote-user-dict --dry-run   # 足す語だけ表示する
python3 scripts/promote-user-dict             # words.tsv に足して並べ直す
python3 scripts/promote-user-dict path/to/sanmi-user-words.tsv
```

- 日本語の語だけを取り出し、`words.tsv` にまだない語を足します。足した語のコストは `--cost`（初期値 5000）です。
- 読みがひらがなでない語は、形式に合わないので足しません。
- 書いたあとは `git diff` で確かめて、プルリクエストにします。

## ビルドとリリース

- `.github/workflows/ci.yml` が、sanmi のリポジトリ（main）の `sanmi-dictgen` で `words.tsv` から `sanmi-dict.dict` を作ります。品詞 ID は、最新の sanmi のリリースの `sanmi.dict` に合わせます。
- リリースには次のファイルを置きます。
  - `sanmi-dict.dict`: 辞書。
  - `sanmi-dict.dict.sha256`: チェックサム。「辞書を更新」が確かめます。
  - `manifest.json`: 名前、版、SHA-256、大きさ、項目数。
  - `LICENSE`
- 手元で作るには、sanmi のリポジトリで `cargo build --release -p sanmi-dictgen` をしてから、次を実行します。

  ```
  sanmi-dictgen --ja-words -i words.tsv --main sanmi.dict --meta version=YYYYMMDD -o sanmi-dict.dict
  ```

## ライセンス

[CC0 1.0](LICENSE)（パブリックドメイン）です。
