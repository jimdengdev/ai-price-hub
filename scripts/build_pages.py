#!/usr/bin/env python3
"""从 data/free-tiers.json 生成静态 SEO 平台页 free/<slug>.html 与 sitemap.xml。

用法：python3 scripts/build_pages.py [--base https://jimdengdev.github.io/ai-price-hub]
改数据后重跑即可；页面为纯静态，搜索引擎可直接收录。
"""
import argparse
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CSS = """body{margin:0;font-family:system-ui,-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;background:#0b1020;color:#eef2ff}
.wrap{max-width:820px;margin:auto;padding:32px 18px 60px;line-height:1.8}
a{color:#7cc4ff}.card{background:#141b31;border:1px solid #263154;border-radius:16px;padding:20px}
.tag{color:#6ee7a8;font-weight:700}.mut{color:#9aa7c7}"""

PAGE = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{vendor} 免费额度多少？{title}说明（{checked} 核对）</title>
<meta name="description" content="{vendor} 免费额度：{quota}。条件与限制：{conditions}。核对日期 {checked}，以官方页面为准。">
<style>{css}</style></head><body><div class="wrap">
<p><a href="../index.html">← AI API 价格与免费额度查询</a></p>
<h1>{vendor} 免费额度</h1>
<div class="card">
<p><b>{title}</b></p>
<p>免费额度：<span class="tag">{quota}</span></p>
<p>条件与限制：{conditions}</p>
<p class="mut">核对日期：{checked}。免费政策变化快，请以官方页面为准。</p>
{official}
</div>
<h2>其他平台免费额度</h2>
<p>{others}</p>
</div></body></html>
"""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="https://jimdengdev.github.io/ai-price-hub")
    args = ap.parse_args()
    base = args.base.rstrip("/")

    data = json.loads((ROOT / "data" / "free-tiers.json").read_text(encoding="utf-8"))
    tiers = data["free_tiers"]
    out = ROOT / "free"
    out.mkdir(exist_ok=True)

    urls = [f"{base}/"]
    for f in tiers:
        slug = f["slug"]
        others = " · ".join(
            f'<a href="{html.escape(o["slug"])}.html">{html.escape(o["vendor"])} 免费额度</a>'
            for o in tiers if o["slug"] != slug
        )
        official = (
            f'<p><a href="{html.escape(f["url"])}">官方页面 →</a></p>' if f.get("url") else ""
        )
        page = PAGE.format(
            vendor=html.escape(f["vendor"]), title=html.escape(f["title"]),
            quota=html.escape(f["quota"]), conditions=html.escape(f["conditions"]),
            checked=html.escape(f["checked"]), css=CSS, others=others, official=official,
        )
        (out / f"{slug}.html").write_text(page, encoding="utf-8")
        urls.append(f"{base}/free/{slug}.html")

    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        sitemap.append(f"  <url><loc>{html.escape(u)}</loc><lastmod>{data['updated']}</lastmod></url>")
    sitemap.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(sitemap) + "\n", encoding="utf-8")
    print(f"生成 {len(tiers)} 个平台页到 free/，sitemap 共 {len(urls)} 条 URL")


if __name__ == "__main__":
    main()
