#!/usr/bin/env python3
"""从 data/free-tiers.json 生成静态 SEO 平台页 free/<slug>.html 与 sitemap.xml。

用法：python3 scripts/build_pages.py [--base https://jimdengdev.github.io/ai-price-hub]
改数据后重跑即可；页面为纯静态，搜索引擎可直接收录。
"""
import argparse
import datetime
import email.utils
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

def build_expiring_and_feed(base, tiers, updated):
    acts_data = json.loads((ROOT / "data" / "activities.json").read_text(encoding="utf-8"))
    acts = acts_data["activities"]
    today = datetime.date.today()
    def days(end):
        return (datetime.date.fromisoformat(end) - today).days
    soon_acts = sorted([a for a in acts if 0 <= days(a["end"]) <= 30], key=lambda a: a["end"])
    soon_tiers = [f for f in tiers if f.get("expires") and 0 <= days(f["expires"]) <= 30]
    note_tiers = [f for f in tiers if not f.get("expires") and f.get("expires_note")]
    def act_card(a):
        official = f' · <a href="{html.escape(a["url"])}">官方来源</a>' if a.get("url") else ""
        return (f'<div class="card"><p><b>{html.escape(a["vendor"])} · {html.escape(a["title"])}</b> '
                f'<span class="tag">剩 {days(a["end"])} 天（{html.escape(a["end"])} 截止）</span></p>'
                f'<p>{html.escape(a["quota"])}</p><p>{html.escape(a["conditions"])}</p>'
                f'<p class="mut">核对：{html.escape(a["checked"])}{official}</p></div>')
    def tier_card(f):
        when = f'到期 {f["expires"]}（剩 {days(f["expires"])} 天）' if f.get("expires") else f["expires_note"]
        official = f' · <a href="{html.escape(f["url"])}">官方来源</a>' if f.get("url") else ""
        return (f'<div class="card"><p><b>{html.escape(f["vendor"])} · {html.escape(f["title"])}</b> '
                f'<span class="tag">{html.escape(when)}</span></p><p>{html.escape(f["quota"])}</p>'
                f'<p class="mut">核对：{html.escape(f["checked"])}{official} · '
                f'<a href="free/{html.escape(f["slug"])}.html">详情</a></p></div>')
    body = "".join(act_card(a) for a in soon_acts) or '<div class="card">30 天内没有到期的活动。</div>'
    body += "".join(tier_card(f) for f in soon_tiers)
    if note_tiers:
        body += "<h2>领取后限时有效（无固定到期日）</h2>" + "".join(tier_card(f) for f in note_tiers)
    page = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>30 天内到期的 AI 免费额度与厂商活动（{updated} 更新）</title>
<meta name="description" content="未来 30 天内截止的 AI 厂商活动与免费额度清单：截止日、领取条件、核对日期与官方来源，过期不候。">
<link rel="alternate" type="application/rss+xml" title="AI 免费额度与活动更新" href="feed.xml">
<style>{CSS}.card{{margin:12px 0}}</style></head><body><div class="wrap">
<p><a href="index.html">← AI API 价格与免费额度查询</a> · <a href="feed.xml">📡 RSS 订阅</a></p>
<h1>⏰ 30 天内到期清单</h1>
<p class="mut">数据更新于 {updated}，按截止日排序；每条标核对日期与官方来源，以官方页面为准。</p>
{body}
</div></body></html>
"""
    (ROOT / "expiring.html").write_text(page, encoding="utf-8")
    # RSS：活动 + 免费额度，按核对日期倒序
    items = []
    for a in acts:
        items.append((a["checked"], f'【活动】{a["vendor"]}：{a["title"]}',
                      a.get("url") or f"{base}/expiring.html",
                      f'{a["quota"]}；{a["conditions"]}；截止 {a["end"]}（核对 {a["checked"]}）'))
    for f in tiers:
        items.append((f["checked"], f'【免费额度】{f["vendor"]}：{f["title"]}',
                      f'{base}/free/{f["slug"]}.html',
                      f'{f["quota"]}；{f["conditions"]}（核对 {f["checked"]}）'))
    items.sort(reverse=True)
    rss = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<rss version="2.0"><channel>',
           '<title>AI API 价格与免费额度更新</title>',
           f'<link>{base}/</link>',
           '<description>厂商活动与免费额度核对更新，面向中文开发者</description>',
           f'<lastBuildDate>{email.utils.format_datetime(datetime.datetime.now(datetime.timezone.utc))}</lastBuildDate>']
    for checked, title, link, desc in items:
        pub = email.utils.format_datetime(
            datetime.datetime.fromisoformat(checked).replace(tzinfo=datetime.timezone.utc))
        rss.append(f'<item><title>{html.escape(title)}</title><link>{html.escape(link)}</link>'
                   f'<guid>{html.escape(link)}#{checked}</guid><pubDate>{pub}</pubDate>'
                   f'<description>{html.escape(desc)}</description></item>')
    rss.append('</channel></rss>')
    (ROOT / "feed.xml").write_text("\n".join(rss) + "\n", encoding="utf-8")
    print(f"生成 expiring.html（30 天内活动 {len(soon_acts)} 条）与 feed.xml（{len(items)} 条）")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="https://jimdengdev.github.io/ai-price-hub")
    args = ap.parse_args()
    base = args.base.rstrip("/")

    data = json.loads((ROOT / "data" / "free-tiers.json").read_text(encoding="utf-8"))
    tiers = data["free_tiers"]
    out = ROOT / "free"
    out.mkdir(exist_ok=True)

    urls = [f"{base}/", f"{base}/expiring.html"]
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
    build_expiring_and_feed(base, tiers, data["updated"])
    print(f"生成 {len(tiers)} 个平台页到 free/，sitemap 共 {len(urls)} 条 URL")


if __name__ == "__main__":
    main()
