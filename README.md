# 組合せゲーム・パズル（CGP）プロジェクト

元サイトのHTML・資料を引き継いで運用するための、GitHub Pages用ファイル一式である。公開されるトップページは `docs/index.html` であり、元サイトのページ構成・表示形式を基本的に維持している。

- 元サイト: <https://www.alg.cei.uec.ac.jp/itohiro/Games/index.html>
- 元データの取得日: 2026年12月4日
- 公開方式: GitHub Pages、`main` ブランチの `/docs`
- 配布ZIP: `CGP_GitHub_Pages_2026-12-04.zip`
- 展開後のリポジトリルート: `CGP_GitHub_Pages/`
- 想定リポジトリ名: `CGP`
- 想定公開URL: `https://OWNER.github.io/CGP/`（`OWNER` は個人またはOrganizationのアカウント名に置き換える）

今回のZIPは公開用である。以前の `CGP_archive_2026-12-04.zip` は、元HTML・取得記録等を含む保存用として別に保管できる。

## ファイルの配置

| 場所 | 用途 |
|---|---|
| `docs/index.html` | 公開サイトのトップページ |
| `docs/Game*.html`、`docs/OR*.html` | 元サイトから引き継いだ各研究集会等のページ |
| `docs/050912/` 等 | 各回のPDF・PowerPoint等。元のファイル名・階層を維持 |
| `docs/_external/` | 元ページからリンクされていた外部資料の保存分 |
| `docs/unavailable/` | 実体を取得できなかった2件の発表資料についての案内 |
| `docs/.nojekyll` | 既存HTML・資料をそのまま公開するための設定 |
| `maintenance/` | 元HTMLと移行記録。Pagesの公開対象には含めない |
| `tools/check_site.py` | サイト内の参照等を検査する補助スクリプト（Python標準ライブラリのみ） |
| `README.md` | 初回公開手順 |
| `MAINTENANCE.md` | 日常更新・引継ぎの手順 |

`docs/` の外にある管理用ファイルは、今回のPages設定ではウェブサイトとして公開されない。公開リポジトリ上では閲覧できる。

## 初回公開の手順

### 1. 管理するアカウントを決める

個人アカウントでも公開できる。今後も担当者交代がある場合は、CGP用のOrganizationを作り、その配下で管理すると引継ぎやすい。Organizationを使う場合は、継続して管理できる人を2名以上ownerにする。[1]

以下では、その個人またはOrganization名を `OWNER` と表記する。

### 2. GitHubに空の公開リポジトリを作る

GitHubの［New repository］で次を設定する。

| 項目 | 設定 |
|---|---|
| Owner | 手順1で決めた個人またはOrganization |
| Repository name | `CGP` |
| Visibility | `Public` |
| READMEの追加 | オフ（同梱のREADMEを使う） |
| .gitignoreの追加 | なし（同梱ファイルを使う） |
| License | この手順では追加しない |

GitHub FreeでPagesを使う場合は、公開リポジトリにする。[2] リポジトリ名を別の名前にする場合は、以下のコマンド・公開URLの `CGP` もその名前に置き換える。

### 3. ZIPを展開し、ファイルを登録する

ZIPをすべて展開する。`README.md` と `docs/` が直下にある `CGP_GitHub_Pages/` を、リポジトリのルートとして扱う。

約214 MBのZIPファイル自体をリポジトリへアップロードせず、展開したファイル一式を登録する。通常のGitリポジトリでは100 MiBを超える単一ファイルを登録できないが、今回の各資料はその上限内である。[3]

#### Gitコマンドを使う方法

Gitが利用でき、GitHubへの認証を設定済みの環境で、`README.md` と `docs/` があるフォルダへ移動して実行する。WindowsではGit BashまたはPowerShellで実行できる。

```sh
git init -b main
git add .
git commit -m "Migrate CGP website"
git remote add origin https://github.com/OWNER/CGP.git
git push -u origin main
```

`OWNER` は実際のアカウント名に置き換える。上のコマンドは、新しく展開した、まだGitリポジトリではないフォルダを想定している。

#### GitHub Desktopを使う方法

1. GitHub Desktopの［File］→［Clone repository］から、手順2で作成した `OWNER/CGP` を複製する。
2. 展開したZIPの**中身**を、複製先のリポジトリ直下へコピーする。コピー後に `CGP/docs/index.html` が存在する配置とする。
3. GitHub Desktopで追加ファイルを確認し、Summaryを入力してcommitする。ブランチ名は `main` とする。
4. ［Publish branch］または［Push origin］でGitHubへ送る。

ローカルで既にGitリポジトリを作成している場合は、［File］→［Add local repository］でそのフォルダを追加できる。[4]

**配置の確認:** GitHubのリポジトリトップで `README.md` と `docs/` が見える状態にする。ZIPの外側のフォルダごと追加して、`CGP_GitHub_Pages/docs/` や `docs/docs/` のような余分な階層を作らない。`docs/.nojekyll` も登録されていることを確認する。

### 4. GitHub Pagesを有効にする

リポジトリの［Settings］→［Pages］を開き、次を設定する。[5]

| 項目 | 設定 |
|---|---|
| Build and deployment → Source | `Deploy from a branch` |
| Branch | `main` |
| Folder | `/docs` |

［Save］を押す。独自のビルド処理やActionsワークフローを追加する必要はない。GitHub側の公開処理はActionsで実行される。

### 5. 公開結果を確認する

［Actions］でPagesの公開処理の完了を確認し、［Settings］→［Pages］の［Visit site］を開く。反映には数分かかることがある。[2]

公開先は通常 `https://OWNER.github.io/CGP/` となる。最終的なURLは［Visit site］で確認する。リポジトリ名を `CGP` とした場合は、リンクにもその表記を使い、任意に `/cgp/` へ変更しない。

確認する項目は以下である。

- 元サイトと同じトップページが表示される。
- 各研究集会のページへ移動できる。
- 各ページの「HP」リンクで新サイトのトップへ戻れる。
- PDF・PPT・PPTXを開く、またはダウンロードできる。
- `_external/` 内の補完資料も取得できる。
- 元ファイルが取得できなかった箇所に、適切な案内が表示される。

### 6. 既存サイトから新URLへ案内する

公開結果を確認した後、個人Google SitesのCGP案内から新URLへリンクする。`sites.google.com/view/a-nagao/CGP/` をGitHub Pagesで直接配信する構成ではない。

元サイトにも移転先への案内を置く場合は、伊藤先生に新URLと案内文を伝える。旧URLからのHTTPリダイレクトを設定できるかどうかは、旧サーバーの管理方法による。

## 元サイトからの主な変更

- HTMLをUTF-8へ統一し、取得済み資料へのリンクを新サイト内の相対リンクへ変更した。
- HTML本文・既存のページ名・配布資料のファイル名・表示形式を基本的に維持した。
- 閲覧の入口を元のトップページとし、保存用アーカイブの案内ポータルを公開の入口にしない構成とした。
- 取得できなかった元リンクは、下記の保存状況が分かるように調整した。
- 第5回の14番資料リンクで、閉じ括弧だけが別発表へ移動する既存の誤リンクを修正した。
- Google Slidesへの元リンクは維持し、取得時点のPDF・PPTX出力への補助リンクを追加した。GitHub上の修正版PDFは同梱ファイルへのリンクとした。
- `docs/.nojekyll` により、Jekyllによる自動変換を行わずに公開する。[2]

## 取得できなかった元ファイル

| 元リンク | 移行後の扱い |
|---|---|
| `100301/100301-14.pptx` | 第5回「Poset Game の周期に関する考察」。資料を取得できず、`docs/unavailable/` 内の説明ページへ案内 |
| `140228/140228-10.pptx` | 第9回「三角取りの多項式時間解法とNP完全性の研究」。資料を取得できず、`docs/unavailable/` 内の説明ページへ案内 |
| `170306/170306-08.pdf` | 第12回の同じ発表について取得できた `170306-08.pptx` を参照。元PDFの回収ではなく別形式 |
| `CGP1803 program-v2.pdf` | PDFへのリンクを「PDF版はリンク切れ」という非リンクの注記へ変更。同じページにプログラム本文・各発表概要がある |

## HTMLとMarkdownの扱い

公開ページは `docs/` 内のHTMLを直接編集する。MDはREADME等の管理文書に使えるが、この構成では `.md` を置くだけでウェブページ用HTMLへ自動変換されるわけではない。

公開ページもMarkdownで管理する場合は、MarkdownからHTMLを生成する仕組みを別途導入する。その変更は、今回の移行・表示形式の維持には必要ない。

日常更新と引継ぎについては [MAINTENANCE.md](MAINTENANCE.md) を参照する。

## 公式資料

確認日: 2026年12月4日

1. [Maintaining ownership continuity for your organization](https://docs.github.com/en/organizations/managing-peoples-access-to-your-organization-with-roles/maintaining-ownership-continuity-for-your-organization)
2. [Creating a GitHub Pages site](https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site)
3. [About large files on GitHub](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)
4. [Adding a repository from your local computer to GitHub Desktop](https://docs.github.com/en/desktop/adding-and-cloning-repositories/adding-a-repository-from-your-local-computer-to-github-desktop)
5. [Configuring a publishing source for your GitHub Pages site](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
