#!/usr/bin/env python3
"""Check a GitHub Pages folder without network access (Python 3.9+).

By default, inspect ../docs relative to this script. Original attachment hashes
are checked only with --check-baseline, so routine additions remain possible.
HTML URL attributes are checked; CSS/JavaScript strings are not interpreted.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit


FILE_LIMIT = 100 * 1024 * 1024
SITE_LIMIT = 1_000_000_000
HTML_SUFFIXES = {".html", ".htm"}
URL_ATTRIBUTES = {"href", "src", "background", "action", "formaction",
                  "poster", "cite", "longdesc", "xlink:href"}


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.anchors = set()
        self.links = []
        self.charsets = []
        self.base_href = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.anchors.add(attrs["id"])
        if tag in {"a", "map"} and attrs.get("name"):
            self.anchors.add(attrs["name"])
        if tag == "meta":
            if attrs.get("charset"):
                self.charsets.append(attrs["charset"].strip().lower())
            if (attrs.get("http-equiv") or "").lower() == "content-type":
                match = re.search(r"charset\s*=\s*['\"]?([^\s;'\"]+)",
                                  attrs.get("content") or "", re.I)
                if match:
                    self.charsets.append(match.group(1).lower())
        if tag == "base" and attrs.get("href") is not None:
            if self.base_href is None:
                self.base_href = attrs["href"]
            return
        for attribute, value in attrs.items():
            if value is not None and (attribute in URL_ATTRIBUTES or
                                      (tag == "object" and attribute == "data")):
                self.links.append({"url": value, "attribute": attribute,
                                   "line": self.getpos()[0]})

    handle_startendtag = handle_starttag


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def check_site(root, check_baseline=False, manifest=None):
    root = Path(root).resolve()
    report = {
        "checked_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "network_access": False,
        "checks": {"files": 0, "bytes": 0, "html_pages": 0,
                   "local_links": 0, "html_anchors": 0,
                   "external_or_nonlocal_links": 0,
                   "root_relative_links_unverified": 0,
                   "baseline_files": 0},
        "errors": [], "warnings": [],
    }

    def issue(level, code, page, message, **details):
        report[level].append({"code": code, "page": page,
                              "message": message, **details})

    if not root.is_dir():
        issue("errors", "missing_public_folder", "docs", "公開フォルダがありません。")
        report["passed"] = False
        return report

    marker = root / ".nojekyll"
    if not marker.is_file():
        issue("errors", "missing_nojekyll", ".nojekyll", ".nojekyll がありません。")
    elif marker.stat().st_size:
        issue("errors", "nonempty_nojekyll", ".nojekyll", ".nojekyll は空ファイルにしてください。")

    files = {}
    pages = {}
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root).as_posix()
        if path.is_symlink():
            issue("errors", "symlink_in_branch_site", relative,
                  "ブランチ公開用フォルダではシンボリックリンクを通常のファイルに置き換えてください。")
            continue
        if not path.is_file():
            continue
        files[relative] = path
        size = path.stat().st_size
        report["checks"]["files"] += 1
        report["checks"]["bytes"] += size
        if size > FILE_LIMIT:
            issue("errors", "file_too_large", relative, "100 MiBを超えるファイルです。", bytes=size)
        if path.suffix.lower() not in HTML_SUFFIXES:
            continue
        report["checks"]["html_pages"] += 1
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            issue("errors", "not_utf8", relative, "HTMLをUTF-8で読み込めません。")
            continue
        except OSError as exc:
            issue("errors", "html_read_failed", relative, "HTMLを読み込めません。", error=type(exc).__name__)
            continue
        parser = PageParser()
        try:
            parser.feed(text)
            parser.close()
        except Exception as exc:
            issue("errors", "html_parse_failed", relative, "HTMLの解析に失敗しました。", error=type(exc).__name__)
            continue
        pages[relative] = parser
        if not parser.charsets:
            issue("errors", "missing_charset", relative, "HTMLにUTF-8の文字コード宣言がありません。")
        elif any(c not in {"utf-8", "utf8"} for c in parser.charsets):
            issue("errors", "wrong_charset", relative, "UTF-8以外の文字コード宣言があります。", declarations=parser.charsets)
    if report["checks"]["bytes"] > SITE_LIMIT:
        issue("errors", "site_too_large", ".", "公開フォルダが1 GBを超えています。", bytes=report["checks"]["bytes"])
    if "index.html" not in files:
        issue("errors", "missing_index", "index.html", "公開トップの index.html がありません。")

    for relative, page in pages.items():
        source = files[relative]
        for link in page.links:
            raw = link["url"].strip()
            if not raw:
                raw = "#"
            effective = raw
            if page.base_href is not None:
                try:
                    effective = urljoin(page.base_href.strip(), raw)
                except ValueError:
                    issue("errors", "invalid_base_url", relative, "base要素のURLを解釈できません。", line=link["line"])
                    continue
            details = {"url": link["url"], "line": link["line"], "attribute": link["attribute"]}
            try:
                parsed = urlsplit(effective)
                if parsed.scheme in {"http", "https"}:
                    if not parsed.hostname:
                        raise ValueError("missing hostname")
                    _ = parsed.port  # Validate malformed/non-numeric ports too.
                path_text = unquote(parsed.path, encoding="utf-8", errors="strict").replace("\\", "/")
                fragment = unquote(parsed.fragment, encoding="utf-8", errors="strict")
            except (ValueError, UnicodeError):
                issue("errors", "malformed_url", relative, "URLの形式または文字コードを解釈できません。", **details)
                continue
            if parsed.scheme or parsed.netloc:
                report["checks"]["external_or_nonlocal_links"] += 1
                continue
            if path_text.startswith("/"):
                report["checks"]["root_relative_links_unverified"] += 1
                issue("warnings", "root_relative_url", relative,
                      "先頭/のURLはリポジトリ配下ではなくホスト直下を参照します。本番URLを確認してください。", **details)
                continue
            try:
                target = ((source.parent / path_text) if path_text else source).resolve()
            except (OSError, ValueError):
                issue("errors", "invalid_local_path", relative, "ローカル参照先のパスが不正です。", **details)
                continue
            if not target.is_relative_to(root):
                issue("errors", "outside_public_folder", relative, "参照先が公開フォルダの外です。", **details)
                continue
            if target.is_dir():
                indexes = [target / "index.html", target / "index.htm"]
                target = next((candidate for candidate in indexes if candidate.is_file()), indexes[0])
            report["checks"]["local_links"] += 1
            try:
                exists = target.is_file()
            except (OSError, ValueError):
                exists = False
            if not exists:
                issue("errors", "missing_local_target", relative, "ローカル参照先がありません。", **details)
                continue
            target_relative = target.relative_to(root).as_posix()
            if fragment and target.suffix.lower() in HTML_SUFFIXES:
                report["checks"]["html_anchors"] += 1
                target_page = pages.get(target_relative)
                if target_page is not None and fragment not in target_page.anchors:
                    issue("errors", "missing_html_anchor", relative, "HTMLの参照先アンカーがありません。", target=target_relative, **details)

    if check_baseline:
        manifest = Path(manifest) if manifest else root.parent / "maintenance/attachment_manifest.json"
        try:
            baseline = json.loads(manifest.read_text(encoding="utf-8-sig"))
            entries = baseline["files"]
            if not isinstance(entries, list):
                raise ValueError("files must be a list")
        except (OSError, ValueError, KeyError, TypeError):
            issue("errors", "invalid_baseline_manifest", "maintenance/attachment_manifest.json", "資料の基準一覧を読み込めません。")
            entries = []
        seen = set()
        for entry in entries:
            try:
                relative = entry["path"]
                expected_size = entry["bytes"]
                expected_hash = entry["sha256"]
                if not isinstance(relative, str) or not isinstance(expected_size, int) or expected_size < 0:
                    raise ValueError("invalid path or size")
                if not isinstance(expected_hash, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", expected_hash):
                    raise ValueError("invalid SHA256")
                target = (root / relative).resolve()
                if Path(relative).is_absolute() or not target.is_relative_to(root) or relative in seen:
                    raise ValueError("unsafe or duplicate path")
                seen.add(relative)
            except (KeyError, ValueError, TypeError, OSError):
                issue("errors", "invalid_baseline_entry", "maintenance/attachment_manifest.json", "資料の基準一覧に不正な行があります。")
                continue
            report["checks"]["baseline_files"] += 1
            if not target.is_file():
                issue("errors", "missing_baseline_attachment", relative, "初期保存済みの資料がありません。")
                continue
            if target.stat().st_size != expected_size or sha256_file(target).lower() != expected_hash.lower():
                issue("errors", "baseline_mismatch", relative, "資料のサイズまたはSHA-256が初期保存時と異なります。")
    report["passed"] = not report["errors"]
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description="CGP公開フォルダのリンク・文字コード等を検査します（ネットワーク接続なし）。")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1] / "docs",
                        help="公開フォルダ（既定: このスクリプトの../docs）")
    parser.add_argument("--check-baseline", action="store_true", help="初期資料のサイズとSHA-256も照合")
    parser.add_argument("--manifest", type=Path, help="資料の基準一覧JSON（--check-baseline用）")
    parser.add_argument("--json", dest="json_path", type=Path, help="検査結果JSONの保存先")
    args = parser.parse_args(argv)
    report = check_site(args.root, args.check_baseline, args.manifest)
    if args.json_path:
        try:
            args.json_path.parent.mkdir(parents=True, exist_ok=True)
            args.json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        except OSError:
            print("検査結果JSONを保存できませんでした。", file=sys.stderr)
            return 1
    checks = report["checks"]
    print(f"{'PASS' if report['passed'] else 'FAIL'}: HTML {checks['html_pages']}件、ローカルリンク {checks['local_links']}件、アンカー {checks['html_anchors']}件")
    print(f"ファイル {checks['files']}件、合計 {checks['bytes']:,} bytes、エラー {len(report['errors'])}件、警告 {len(report['warnings'])}件")
    if args.check_baseline:
        print(f"初期資料照合: {checks['baseline_files']}件")
    for level, label in (("errors", "ERROR"), ("warnings", "WARNING")):
        for entry in report[level]:
            location = entry["page"] + (f":{entry['line']}" if entry.get("line") else "")
            print(f"{label} {location}: {entry['message']}" + (f" [{entry['url']}]" if "url" in entry else ""))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
