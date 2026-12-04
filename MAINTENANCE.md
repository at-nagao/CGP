# CGPサイトの更新・引継ぎ

公開元は `main` ブランチの `docs/` である。ウェブページを更新する場合は、このフォルダ内のHTMLと資料を変更する。

## 通常の更新

### 開催案内の修正

トップページは `docs/index.html`、各回の詳細は `docs/Game*.html` にある。UTF-8で保存し、更新前後で文字化けがないことを確認する。

GitHubのファイル編集画面でもHTMLを編集できる。[1] ローカルで編集する場合は、変更後にcommit・pushする。

```sh
git pull --ff-only
```

上のコマンドで最新の変更を取得してから編集し、編集後に次を実行する。

```sh
git status
git add docs/
git commit -m "Update CGP meeting information"
git push
```

公開元へpushするとPagesの公開処理が実行される。[2] ［Actions］で完了を確認し、公開URLで結果を確認する。

### 新しい研究集会のページを追加する

近い形式の既存HTMLを複製して、新しいファイル名を付ける。日付・会場・発表情報・申込リンク等を更新し、`docs/index.html` からリンクする。

例として、`docs/Game270220.html` を作成する場合のトップページからのリンクは次の形になる。

```html
<a href="Game270220.html">プログラム</a>
```

新しいページの「HP」リンクには、次を使う。

```html
<a href="index.html">HP</a>
```

### 資料を追加する

元サイトと同様に、開催日等に対応するフォルダへ置くと整理しやすい。例えば `docs/270220/270220-01.pdf` を追加した場合、`docs/Game270220.html` からは次のように参照する。

```html
<a href="270220/270220-01.pdf">発表資料（PDF）</a>
```

ファイル名とURLの大文字・小文字は一致させる。既存ファイル名を変更する場合は、そのファイルを参照するすべてのHTMLのリンクも更新する。

`/270220/270220-01.pdf` のように先頭に `/` を付けると、プロジェクトサイトの `/CGP/` を外れた参照になる。通常は現在のページからの相対リンクを使う。

## 公開前後の確認

HTMLはローカルのブラウザーで開いて表示を確認できる。リポジトリのルートで次を実行すると、同梱のスクリプトでサイト内の参照等を検査できる。

```sh
python tools/check_site.py
```

この検査は外部サイトのリンク先の状態を保証するものではない。表示の確認には、リポジトリのルートで次を実行してHTTP経由で閲覧する方法も使える。

```sh
python -m http.server 8000 --directory docs
```

その場合は <http://localhost:8000/> を開く。Windowsで `python` が使えない場合は、インストール環境に応じて `py -3` を使う。

ローカルで正常に見えても、公開URLではプロジェクト名のパスが付くため、公開後にも次を確認する。

1. トップページ・変更したページ・画像の表示。
2. 変更した資料リンクの閲覧またはダウンロード。
3. 「HP」リンクとページ内アンカー。
4. UTF-8での日本語・数式記号の表示。

## この構成で維持する設定

| 設定 | 理由 |
|---|---|
| Pages: `main` / `/docs` | 公開対象をページ・資料のフォルダに限定する |
| `docs/.nojekyll` | 元HTMLと `_external/` 等を直接公開する |
| UTF-8 | ページ間の文字コードを統一する |
| サイト内の相対リンク | 個人・Organization・リポジトリ名の変更時の修正を減らす |

`.nojekyll` は空のファイルでよい。公開元から削除しない。[3]

この構成ではMarkdownの自動HTML変換を行わない。公開ページをMDから生成するように変更する場合は、生成処理と公開設定を合わせて見直す。

## 元ファイルを追加で入手できた場合

| 元ファイル | 対応 |
|---|---|
| `100301/100301-14.pptx` | `docs/100301/` へ配置し、`Game100301.html` の該当資料リンクを直す |
| `140228/140228-10.pptx` | `docs/140228/` へ配置し、`Game140228.html` の該当資料リンクを直す |
| `170306/170306-08.pdf` | 必要ならPPTXに加えてPDFのリンクを置く。現在取得できているPPTXを誤って削除しない |
| `CGP1803 program-v2.pdf` | `docs/` へ配置し、`Game180306.html` の「PDF版はリンク切れ」という注記をPDFへのリンクに置き換える |

入手したファイルの形式とリンク表示を一致させる。PDFへのリンクをPPTXに変更する場合は、リンクの表示も「PPTX」にする。

## 管理者を交代する場合

1. 次の管理者をGitHubのリポジトリまたはOrganizationへ追加し、必要な管理権限を付ける。
2. Organizationを使う場合は、ownerが2名以上残る状態を維持する。[4]
3. 公開元が `main` / `/docs` であること、公開URL、通常の更新手順を伝える。
4. 本文・資料が同じリポジトリにあることと、未取得資料の一覧を伝える。
5. 個人Google Sitesや旧サイトの移転案内を更新する必要がある場合は、その担当者も確認する。

Organization名やリポジトリ名を変えると、標準のPages URLも変わる可能性がある。引継ぎのためだけに改名する必要はない。改名する場合は、公開URLと外部からの案内リンクを確認する。

## 公式資料

確認日: 2026年12月4日

1. [Editing files](https://docs.github.com/en/repositories/working-with-files/managing-files/editing-files)
2. [Configuring a publishing source for your GitHub Pages site](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
3. [Creating a GitHub Pages site](https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site)
4. [Maintaining ownership continuity for your organization](https://docs.github.com/en/organizations/managing-peoples-access-to-your-organization-with-roles/maintaining-ownership-continuity-for-your-organization)
