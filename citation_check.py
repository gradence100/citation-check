#!/usr/bin/env python3
"""Citation Check - 轻量的断言与来源完整性检查工具。

特点:
- 零额外依赖，纯 Python3 标准库
- 输入 Markdown/纯文本文件
- 自动找出可疑断言、数据点、引用缺失
- 输出可复查的来源检查清单
- 支持单文件或整个目录批量扫描
- 支持生成 HTML 可读性报告
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import List, Dict, Any

SUSPICIOUS_PHRASES = [
    # Chinese patterns
    r"研究表明",
    r"数据显示",
    r"统计发现",
    r"根据调查",
    r"业界公认",
    r"众所周知",
    r"大量实验证明",
    r"最新研究",
    r"权威数据",
    r"有研究指出",
    r"据报道",
    r"据统计",
    r"研究发现",
    # English patterns
    r"(?i)\bstu(?:dies|y)\s+(?:show|find|suggest|indicate|reveal)",
    r"(?i)\bresearch\s+(?:shows|indicates|suggests|finds|reveals)",
    r"(?i)\baccording\s+to\s+(?:research|studies|data|reports|surveys|experts)",
    r"(?i)\bdata\s+(?:shows|suggests|indicates|reveals)",
    r"(?i)\bstatistics\s+show",
    r"(?i)\bits\s+is\s+well\s+known",
    r"(?i)\bits\s+is\s+widely\s+(?:known|accepted|believed)",
    r"(?i)\bexperts\s+(?:say|claim|believe|suggest|argue)",
    r"(?i)\bsurvey\s+(?:shows|finds|indicates|reveals|suggests)",
    r"(?i)\bfindings\s+(?:suggest|indicate|show|reveal)",
    r"(?i)\bevidence\s+(?:suggests|indicates|shows|points)",
]

DATA_PATTERNS = [
    # Common number patterns (any language)
    r"\b\d+(?:\.\d+)?%\b",
    # Chinese patterns
    r"\b\d+(?:\.\d+)?\s*亿\b",
    r"\b\d+(?:\.\d+)?\s*万\b",
    r"\b达到\s*\d+(?:\.\d+)?",
    r"\b超过\s*\d+(?:\.\d+)?",
    # English patterns
    r"(?i)\(?:over|more\s+than|greater\s+than|less\s+than|fewer\s+than)\s+\d+(?:\.\d+)?",
    r"\b\d+(?:\.\d+)?\s*(?:percent|%)\b",
]

CITATION_COMPLETE_PATTERNS = [
    re.compile(r"\[.+\]\s*\(https?://.+\)"),
    re.compile(r"https?://[^\s)]+"),
    re.compile(r"\(.*\d{4}.*\)"),
    re.compile(r"\[\d+\]"),
]

NO_SOURCE_HINTS = [
    "没有给出来源",
    "未注明出处",
    "缺乏引用",
    "无参考链接",
    "找不到对应的引用",
]

DEFAULT_EXTENSIONS = {".md", ".txt", ".rst"}


def load_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def find_lines(text: str) -> List[Dict[str, Any]]:
    lines = text.splitlines()
    results = []
    for idx, raw_line in enumerate(lines, start=1):
        line = raw_line.strip()
        if not line:
            continue
        results.append({"line_no": idx, "text": line, "raw": raw_line})
    return results


def any_pattern_hit(patterns: List[str], text: str) -> List[str]:
    hits = []
    for p in patterns:
        found = re.findall(p, text)
        if found:
            hits.extend(found)
    return hits


def has_citation_support(text: str) -> bool:
    for pat in CITATION_COMPLETE_PATTERNS:
        if pat.search(text):
            return True
    return False


def analyze_file(path: Path) -> Dict[str, Any]:
    text = load_text(path)
    line_items = find_lines(text)
    issues = []
    for item in line_items:
        line_no = item["line_no"]
        line_text = item["text"]
        suspicious_hits = any_pattern_hit(SUSPICIOUS_PHRASES, line_text)
        data_hits = any_pattern_hit(DATA_PATTERNS, line_text)
        if (suspicious_hits or data_hits) and not has_citation_support(line_text):
            hints = []
            if suspicious_hits:
                hints.append(f"可疑断言词: {', '.join(suspicious_hits)}")
            if data_hits:
                hints.append(f"数据点: {', '.join(data_hits)}")
            hints.append("缺乏引用 / missing citation")
            issues.append({
                "line": line_no,
                "snippet": line_text[:120],
                "level": "warn",
                "messages": hints
            })
    return {
        "file": str(path),
        "total_lines": len(line_items),
        "issues_count": len(issues),
        "issues": issues
    }


def analyze_path(path: Path, extensions=None) -> List[Dict[str, Any]]:
    if extensions is None:
        extensions = DEFAULT_EXTENSIONS
    results = []
    if path.is_file():
        results.append(analyze_file(path))
    elif path.is_dir():
        for root, _, files in os.walk(path):
            for name in files:
                p = Path(root) / name
                if p.suffix.lower() in extensions:
                    results.append(analyze_file(p))
    return results


def build_html_report(results: List[Dict[str, Any]], out_path: Path) -> None:
    total_issues = sum(r["issues_count"] for r in results)
    html_parts = [
        "<!DOCTYPE html><html lang='zh-CN'><head><meta charset='utf-8'><title>Citation Check Report</title>",
        "<style>body{font-family:system-ui,sans-serif;max-width:960px;margin:2rem auto;padding:0 1rem;} h1{color:#2c3e50;}",
        ".summary{background:#f8f9fa;padding:1rem;border-radius:8px;margin-bottom:2rem;}",
        ".file-block{margin-bottom:1.5rem;border:1px solid #e9ecef;border-radius:8px;overflow:hidden;}",
        ".file-header{background:#e3f2fd;padding:0.75rem;font-weight:bold;}",
        ".issue-item{padding:0.75rem 1rem;border-bottom:1px solid #eee;}",
        ".level-warn{color:#d35400;font-weight:bold;}",
        "pre{background:#f8f9fa;padding:0.5rem;border-radius:4px;overflow-x:auto;}</style></head><body>",
        "<h1>Citation Check 来源检查报告</h1>",
        f"<div class='summary'><p>扫描文件数: {len(results)}  |  可疑来源缺失项总数: {total_issues}</p></div>"
    ]
    for res in results:
        html_parts.append(f"<div class='file-block'><div class='file-header'>📄 {Path(res['file']).name}</div>")
        if res["issues"]:
            for issue in res["issues"]:
                html_parts.append(f"<div class='issue-item'><span class='level-warn'>WARN 第 {issue['line']} 行</span>")
                html_parts.append(f"<pre>{issue['snippet']}</pre>")
                for msg in issue["messages"]:
                    html_parts.append(f"<p>→ {msg}</p>")
                html_parts.append("</div>")
        else:
            html_parts.append("<div class='issue-item'><p style='color:#27ae60;'>✅ 未发现明显缺来源的断言或数据点。</p></div>")
        html_parts.append("</div>")
    html_parts.append("</body></html>")
    out_path.write_text("".join(html_parts), encoding="utf-8")
    print(f"HTML 报告已生成: {out_path}")


def print_report(result: Dict[str, Any]) -> None:
    print(f"Citation Check - {Path(result['file']).name}")
    print(f"总行数: {result['total_lines']}  可疑来源缺失项: {result['issues_count']}")
    print("=" * 60)
    for issue in result["issues"]:
        print(f"[WARN] 第 {issue['line']} 行")
        print(f"  内容片段: {issue['snippet']}")
        for msg in issue["messages"]:
            print(f"  -> {msg}")
        print()
    print("=" * 60)
    if result["issues_count"] == 0:
        print("✅ 未发现明显缺来源的断言或数据点。")


def main():
    parser = argparse.ArgumentParser(description="轻量断言与来源完整性检查工具")
    parser.add_argument("target", help="目标 Markdown 或文本文件/目录")
    parser.add_argument("--json", action="store_true", help="输出 JSON 格式")
    parser.add_argument("--html", help="输出 HTML 报告路径")
    args = parser.parse_args()
    target = Path(args.target)
    if not target.exists():
        print(f"错误: 文件不存在 {target}", file=sys.stderr)
        sys.exit(1)
    results = analyze_path(target)
    if args.html:
        build_html_report(results, Path(args.html))
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    elif not args.html:
        for r in results:
            print_report(r)

if __name__ == "__main__":
    main()
