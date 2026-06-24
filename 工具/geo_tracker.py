#!/usr/bin/env python3
"""
geo_tracker.py — AI 搜索引用分析器 v0.1
=========================================
输入电商关键词，自动调用 Perplexity API 搜索，
提取 AI 引用中的域名和品牌，生成分析报告。

用法:
    python geo_tracker.py                          # 使用内置示例关键词
    python geo_tracker.py -f keywords.csv          # 从 CSV 文件读取关键词
    python geo_tracker.py -k "蓝牙耳机推荐" "显卡选购"  # 命令行直接输入

前置条件:
    pip install requests

API Key 获取:
    1. 访问 https://perplexity.ai → Settings → API
    2. 注册即可获得 $5 免费额度（约 5000 次搜索）
    3. 将 Key 设置为环境变量: export PPLX_API_KEY="your-key"
"""

import csv
import json
import os
import sys
import time
from collections import Counter
from datetime import datetime
from urllib.parse import urlparse

import requests

# ── 配置 ─────────────────────────────────────────────

PPLX_API_KEY = os.environ.get("PPLX_API_KEY", "")
PPLX_ENDPOINT = "https://api.perplexity.ai/chat/completions"
MODEL = "sonar"  # 性价比最高，$1/M tokens
OUTPUT_DIR = "geo_reports"
RATE_LIMIT_DELAY = 3  # 每次请求间隔秒数

# 电商场景默认关键词
DEFAULT_KEYWORDS = [
    "跑步蓝牙耳机推荐 2025",
    "程序员机械键盘哪个牌子好",
    "儿童安全座椅怎么选",
    "性价比高的投影仪推荐",
    "手机稳定器测评对比",
]


# ── 核心函数 ─────────────────────────────────────────

def search_perplexity(query: str, model: str = MODEL) -> dict | None:
    """
    调用 Perplexity API 搜索，返回带引用的完整响应。

    Args:
        query: 搜索关键词
        model: 模型名称 (sonar / sonar-pro)

    Returns:
        API 响应 JSON，失败返回 None
    """
    if not PPLX_API_KEY:
        print("[错误] 请设置环境变量 PPLX_API_KEY")
        print("  获取 Key: https://perplexity.ai → Settings → API")
        sys.exit(1)

    headers = {
        "Authorization": f"Bearer {PPLX_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": (
                    "你是一个公正的产品评测助手。请给出具体品牌和型号推荐，"
                    "并引用可靠来源。"
                ),
            },
            {
                "role": "user",
                "content": query,
            },
        ],
        "return_citations": True,
        "temperature": 0.1,  # 低温度 → 更稳定、可复现的引用
        "search_domain_filter": None,  # 不过滤域名，观察全貌
    }

    try:
        resp = requests.post(PPLX_ENDPOINT, headers=headers, json=payload, timeout=30)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.Timeout:
        print(f"  [超时] 关键词 '{query}' 请求超时")
        return None
    except requests.exceptions.HTTPError as e:
        print(f"  [HTTP错误] 关键词 '{query}': {e}")
        if resp.status_code == 401:
            print("  → API Key 无效，请检查 PPLX_API_KEY")
            sys.exit(1)
        return None
    except requests.exceptions.RequestException as e:
        print(f"  [网络错误] 关键词 '{query}': {e}")
        return None


def extract_citations(result: dict) -> list[dict]:
    """从 API 响应中提取引用列表，标准化字段。"""
    citations = result.get("citations", [])
    parsed = []
    for i, c in enumerate(citations):
        url = c.get("url", "")
        domain = "未知域名"
        if url:
            try:
                domain = urlparse(url).netloc.replace("www.", "")
            except Exception:
                domain = url
        parsed.append(
            {
                "rank": i + 1,  # 引用排序位置（近似）
                "url": url,
                "domain": domain,
                "title": c.get("title", ""),
            }
        )
    return parsed


def analyze_results(keyword_results: dict) -> dict:
    """
    对所有关键词的引用结果做统计分析。

    Returns:
        {
            "summary": { "total_citations": int, "unique_domains": int },
            "top_domains": [(domain, count), ...],
            "keyword_details": [{keyword, citations, top_domain}, ...],
        }
    """
    all_domains = []
    keyword_details = []

    for keyword, citations in keyword_results.items():
        domains = [c["domain"] for c in citations]
        top = Counter(domains).most_common(3)
        keyword_details.append(
            {
                "keyword": keyword,
                "citation_count": len(citations),
                "domains": domains,
                "top_domains": top,
            }
        )
        all_domains.extend(domains)

    domain_counter = Counter(all_domains)

    return {
        "summary": {
            "total_keywords": len(keyword_results),
            "total_citations": len(all_domains),
            "unique_domains": len(domain_counter),
        },
        "top_domains": domain_counter.most_common(20),
        "keyword_details": keyword_details,
    }


# ── 输出 ─────────────────────────────────────────────


def print_report(analysis: dict) -> None:
    """在终端打印格式化的分析报告。"""
    sep = "=" * 62
    s = analysis["summary"]

    print(f"\n{sep}")
    print("  GEO 引用分析报告")
    print(f"  生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print(f"  分析关键词: {s['total_keywords']} 个")
    print(f"  总引用数: {s['total_citations']} 条")
    print(f"  涉及独立域名: {s['unique_domains']} 个")
    print(sep)

    # 高频域名 TOP 15
    print("\n  📊 被 AI 引用最多的域名 TOP 15:\n")
    print(f"  {'排名':<5}{'域名':<35}{'引用次数':<10}{'占比'}")
    print(f"  {'─' * 4:<5}{'─' * 34:<35}{'─' * 9:<10}{'─' * 6}")

    for rank, (domain, count) in enumerate(analysis["top_domains"][:15], 1):
        pct = f"{count / s['total_citations'] * 100:.1f}%"
        bar = "█" * min(count, 30)
        print(f"  {rank:<5}{domain:<35}{count:<10}{pct:<6} {bar}")

    # 逐关键词详情
    print(f"\n{sep}")
    print("  🔍 逐关键词引用详情:\n")
    for detail in analysis["keyword_details"]:
        print(f"  [{detail['keyword']}]")
        print(f"  引用数: {detail['citation_count']} 条")
        if detail["top_domains"]:
            print(f"  TOP 3 被引用域名:")
            for domain, count in detail["top_domains"]:
                print(f"    - {domain} ({count} 次)")
        print()

    print(sep)


def export_csv(analysis: dict, filename: str = None) -> str:
    """导出 CSV 报告，返回文件路径。"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M")
        filename = f"geo_report_{timestamp}.csv"
    filepath = os.path.join(OUTPUT_DIR, filename)

    with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)

        # 表 1: 域名汇总
        writer.writerow(["=== 域名汇总 ==="])
        writer.writerow(["排名", "域名", "引用次数", "占比"])
        total = analysis["summary"]["total_citations"] or 1
        for rank, (domain, count) in enumerate(analysis["top_domains"], 1):
            writer.writerow([rank, domain, count, f"{count / total * 100:.1f}%"])

        writer.writerow([])

        # 表 2: 关键词详情
        writer.writerow(["=== 关键词详情 ==="])
        writer.writerow(["关键词", "引用数", "TOP1域名", "TOP2域名", "TOP3域名"])
        for detail in analysis["keyword_details"]:
            tops = [f"{d}({c}次)" for d, c in detail["top_domains"]]
            while len(tops) < 3:
                tops.append("-")
            writer.writerow(
                [detail["keyword"], detail["citation_count"]] + tops
            )

    return filepath


def export_json(analysis: dict, filename: str = None) -> str:
    """导出完整 JSON 数据，供后续分析使用。"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M")
        filename = f"geo_data_{timestamp}.json"
    filepath = os.path.join(OUTPUT_DIR, filename)

    # 转换为可序列化格式
    serializable = {
        "meta": {
            "generated_at": datetime.now().isoformat(),
            "model": MODEL,
        },
        "summary": analysis["summary"],
        "top_domains": [
            {"domain": d, "citations": c, "rank": i}
            for i, (d, c) in enumerate(analysis["top_domains"], 1)
        ],
        "keyword_details": analysis["keyword_details"],
    }

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(serializable, f, ensure_ascii=False, indent=2)

    return filepath


# ── 主流程 ─────────────────────────────────────────────


def run(keywords: list[str]) -> None:
    """主流程：搜索 → 解析 → 分析 → 输出。"""
    print(f"\n  GEO Tracker v0.1 — AI 搜索引用分析器")
    print(f"  模型: {MODEL} | 关键词数: {len(keywords)}")
    print(f"  注意: 每次请求间隔 {RATE_LIMIT_DELAY}s，请耐心等待\n")

    keyword_results = {}
    errors = []

    for i, kw in enumerate(keywords, 1):
        print(f"  [{i}/{len(keywords)}] 搜索: {kw} ...", end=" ", flush=True)
        start = time.time()

        result = search_perplexity(kw)
        elapsed = time.time() - start

        if result is None:
            print(f"❌ 失败 ({elapsed:.1f}s)")
            errors.append(kw)
            keyword_results[kw] = []
        else:
            citations = extract_citations(result)
            keyword_results[kw] = citations
            print(f"✓ 引用 {len(citations)} 条 ({elapsed:.1f}s)")

        # 限速，避免被 API 限制
        if i < len(keywords):
            time.sleep(RATE_LIMIT_DELAY)

    if not keyword_results:
        print("\n  [错误] 所有关键词搜索均失败，请检查 API Key 和网络")
        return

    # 分析
    analysis = analyze_results(keyword_results)

    # 输出
    print_report(analysis)

    csv_path = export_csv(analysis)
    json_path = export_json(analysis)

    print(f"\n  📁 报告已保存:")
    print(f"     CSV: {csv_path}")
    print(f"     JSON: {json_path}")

    if errors:
        print(f"\n  ⚠  {len(errors)} 个关键词搜索失败: {', '.join(errors)}")

    # 核心洞察
    print(f"\n  💡 核心洞察:")
    top3 = analysis["top_domains"][:3]
    print(f"     本批次 AI 搜索结果中，以下域名最常被引用:")
    for domain, count in top3:
        print(f"       - {domain} ({count} 次)")
    if len(keyword_results) > 1:
        # 找在所有关键词中都出现的域名
        all_domain_sets = [
            set(detail["domains"])
            for detail in analysis["keyword_details"]
            if detail["domains"]
        ]
        if len(all_domain_sets) > 1:
            common = all_domain_sets[0].intersection(*all_domain_sets[1:])
            if common:
                print(f"\n      🔥 跨关键词通用引用域名: {', '.join(list(common)[:5])}")


def load_keywords_from_csv(filepath: str) -> list[str]:
    """从 CSV 文件第一列读取关键词列表。"""
    keywords = []
    with open(filepath, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        for row in reader:
            if row and row[0].strip():
                keywords.append(row[0].strip())
    return keywords


# ── 入口 ─────────────────────────────────────────────

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="GEO Tracker — AI 搜索引用分析器",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python geo_tracker.py
  python geo_tracker.py -k "蓝牙耳机推荐" "显卡对比"
  python geo_tracker.py -f my_keywords.csv
  python geo_tracker.py -m sonar-pro -k "电竞椅推荐"
        """,
    )
    parser.add_argument(
        "-k", "--keywords", nargs="+", help="要搜索的关键词（空格分隔）"
    )
    parser.add_argument(
        "-f", "--file", help="包含关键词的 CSV 文件（读取第一列）"
    )
    parser.add_argument(
        "-m", "--model", default=MODEL, help=f"Perplexity 模型 (默认: {MODEL})"
    )

    args = parser.parse_args()

    # 确定关键词来源
    if args.keywords:
        keywords = args.keywords
    elif args.file:
        keywords = load_keywords_from_csv(args.file)
        if not keywords:
            print(f"[错误] 文件 {args.file} 中没有找到有效关键词")
            sys.exit(1)
    else:
        keywords = DEFAULT_KEYWORDS
        print(f"[提示] 未指定关键词，使用默认电商关键词列表")

    # 更新全局模型
    MODEL = args.model

    run(keywords)
