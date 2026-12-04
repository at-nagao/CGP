# CGPサイト移行記録

作成日: 2026-12-04  
元サイト: https://www.alg.cei.uec.ac.jp/itohiro/Games/index.html  
公開元: `main` ブランチの `docs/`

## 公開ページの方針

元サイトのHTML20ページを運用サイトとして移行した。トップページは元の`index.html`である。
アーカイブ用ポータル、Google Sites貼り付け用データ、現地パスを含むログは公開用`docs/`に含めていない。
元のファイル名、見出し構造、色、フォント指定、余白の指定、アンカーを保持した。
文字コードはCP932からUTF-8へ変換した。DOCTYPE・CSS・viewportは追加せず、元の表示モードを維持した。

`maintenance/original_html/`は取得時のHTMLバイト列である。公開元ではないが、公開リポジトリ内では参照可能である。
実際の更新対象は`docs/`のHTMLである。

## 内容上の最小修正

1. 第5回の14番発表：欠損PPTXを`unavailable/100301-14.html`へ案内し、ラベルにリンク切れを明記。閉じ括弧だけが別発表資料へリンクする元の編集ミスも修正。
2. 第9回の10番発表：欠損PPTXを`unavailable/140228-10.html`へ案内し、ラベルにリンク切れを明記。
3. 第11回の修正版PDF：取得した同一ファイルを`_external/three_wise_men_corrected.pdf`で配信し、「外部サイト」の注記を削除。
4. 第12回の8番発表：欠損PDFのリンクと表記を、取得済みの同じ発表のPPTXに変更。PDF自体の回収を意味しない。
5. 第12回のGoogle Slides：元のGoogle Slidesリンクを保持。2026年12月4日に出力したPDF/PPTXへのリンクを追加。発表当日の版と同一であるとは限らない。
6. 第13回プログラム：取得不能なPDFリンクを「PDF版はリンク切れ」の非リンク注記に変更。同じページにあるプログラム本文・各発表概要は保持。

その他の本文は変更していない。開催案内、申込フォーム、世話人一覧、連絡先は元の内容を維持している。
関連会議・会場・外部フォーム・外部プログラム等のURLは原則として維持した。
旧サイト内のHTML・保存済み資料へのリンクを相対URLに変更し、個人またはOrganizationのプロジェクトURL配下で利用できるようにした。

## 確認・記録

- `html_changes.json`: HTMLの文字列変更、属性変更、原本・公開版のハッシュ。
- `attachment_manifest.json`, `attachment_manifest.csv`: 配布資料153件（画像1件を含む）の初期サイズ・SHA-256・元URL。
- `python tools/check_site.py`: 日常のリンク・配置チェック。
- `python tools/check_site.py --check-baseline`: 初回移行時の資料ハッシュも照合。資料を更新した後は初期版との差分が検出される。
- `validation.json`: 作成時のリンク・文字コード・初期ハッシュ検査。
- `markup_validation.json`: 元HTMLと公開用HTMLのソース比較。文字コード・リンク・記録済みの内容修正以外を維持していることを確認。

元サイト全体の取得記録とGoogle Sites向け変換データは、先に作成した`CGP_archive_2026-12-04.zip`に含まれている。
今回の公開用パッケージと元の保存用ZIPは用途が異なる。
