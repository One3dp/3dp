#!/usr/bin/env python3
"""Merge domestic + international weekly reports into weekly.html.

Cards follow the domestic structure; international entries are shortened
(body <= ~100 chars, <=3 point chips). Sources: live raw files from the
repo (so either weekly job can rebuild the merged page), falling back
to local copies.
"""
import html
import os
import re
import urllib.request

WS = os.path.expanduser("~/workspace/3dprint-workstation/")
RAW = "https://raw.githubusercontent.com/One3dp/3dp/main/"


def load(name):
    try:
        return urllib.request.urlopen(RAW + name, timeout=25).read().decode("utf-8", "ignore")
    except Exception:
        return open(WS + name, encoding="utf-8").read()


def sections(page):
    """Return (style, [section_html...]) split at h2.sec, stopping at method/footer."""
    style = re.search(r"<style>(.*?)</style>", page, re.S).group(1)
    start = page.find('<h2 class="sec"')
    end = len(page)
    for marker in ('class="method"', "<footer"):
        i = page.find(marker, start)
        if i != -1:
            end = min(end, i)
    body = page[start:end]
    # drop trailing closing divs that belonged to .wrap
    body = re.sub(r"(</div>\s*)+$", "", body.strip())
    parts = re.split(r'(?=<h2 class="sec">)', body)
    return style, [p.strip() for p in parts if p.strip()]


def text(fragment):
    return html.unescape(re.sub(r"<[^>]+>", "", fragment)).strip()


def shorten(s, limit):
    s = re.sub(r"\s+", " ", s).strip()
    if len(s) <= limit:
        return s
    cut = s[:limit]
    for sep in ("。", "；", "，", "、"):
        i = cut.rfind(sep)
        if i > limit * 0.55:
            return cut[: i + 1]
    return cut.rstrip() + "…"


def esc(s):
    return html.escape(s, quote=False)


def transform_intl_card(block):
    img = re.search(r'<div class="imgbox">(.*?)</div>', block, re.S)
    img_html = img.group(1).strip() if img else ""
    # placeholder imgbox without img: keep as-is
    tag_m = re.search(r'<span class="ctag">(.*?)</span>', block, re.S)
    tag = text(tag_m.group(1)) if tag_m else "资讯"
    tag = re.sub(r"^[^\w\u4e00-\u9fff]+", "", tag)
    if "·" in tag:
        tag = tag.split("·")[-1].strip()
    title_m = re.search(r'<div class="ctitle"><a href="([^"]+)"[^>]*>(.*?)</a>', block, re.S)
    href, title = (title_m.group(1), text(title_m.group(2))) if title_m else ("#", "")
    date_m = re.search(r'<div class="cdate">(.*?)</div>', block, re.S)
    date = text(date_m.group(1)) if date_m else ""
    body_m = re.search(r'<div class="cbody">(.*?)</div>', block, re.S)
    body = shorten(text(body_m.group(1)), 100) if body_m else ""
    points = [shorten(text(li), 40) for li in re.findall(r"<li>(.*?)</li>", block, re.S)][:3]
    chips = "".join(f'<span class="chip">{esc(p)}</span>' for p in points)
    tag_html = f'<span class="tag">{esc(tag)}</span>' if "<img" in img_html else ""
    return (
        '  <div class="card">\n'
        f'    <div class="imgbox">{img_html}{tag_html}</div>\n'
        '    <div class="body">\n'
        f'      <div class="date">📅 {esc(date)}</div>\n'
        f'      <h3>{esc(title)}</h3>\n'
        f'      <p>{esc(body)}</p>\n'
        f'      <div class="pts">{chips}</div>\n'
        f'      <a class="src" href="{href}" target="_blank" rel="noopener">来源 ↗</a>\n'
        "    </div>\n  </div>"
    )


def transform_intl_mcard(block):
    img = re.search(r'<div class="mimg">(.*?)</div>', block, re.S)
    img_html = img.group(1).strip() if img else ""
    img_html = img_html.replace("<img ", '<img class="mimg-src" ', 1)
    rank_m = re.search(r'<div class="mrank">(.*?)</div>', block, re.S)
    rank = text(rank_m.group(1)) if rank_m else ""
    title_m = re.search(r'<div class="mtitle"><a href="([^"]+)"[^>]*>(.*?)</a>', block, re.S)
    if not title_m:  # Printables style may differ; keep block unchanged
        return block
    href, title = title_m.group(1), text(title_m.group(2))
    meta_m = re.search(r'<div class="mmeta">(.*?)</div>', block, re.S)
    meta = text(meta_m.group(1)) if meta_m else ""
    author = meta.split("·")[0].strip()
    stats = re.findall(r"<span>(.*?)</span>", block, re.S)
    stats_html = "".join(f"<span>{esc(text(s))}</span>" for s in stats)
    return (
        '  <div class="mcard">\n'
        f'    <div class="mimg">{img_html}<span class="mrank">{esc(rank)}</span></div>\n'
        '    <div class="mbody">\n'
        f'      <h4><a href="{href}" target="_blank" rel="noopener">{esc(title)}</a></h4>\n'
        f'      <div class="mstats">{stats_html}</div>\n'
        f'      <div class="mauthor">{esc(author)}</div>\n'
        "    </div>\n  </div>"
    )


MEDALS = ["🥇", "🥈", "🥉"]


def transform_intl_vcard(block, idx):
    img = re.search(r'<div class="vimg">(.*?)</div>', block, re.S)
    img_html = img.group(1).strip() if img else ""
    title_m = re.search(r'<div class="vtitle"><a href="([^"]+)"[^>]*>(.*?)</a>', block, re.S)
    if not title_m:
        return block
    href, title = title_m.group(1), text(title_m.group(2))
    meta_m = re.search(r'<div class="vmeta">(.*?)</div>', block, re.S)
    meta = text(meta_m.group(1)) if meta_m else ""
    medal = MEDALS[idx] if idx < 3 else ""
    return (
        '  <div class="vcard">\n'
        f"    {img_html}\n"
        '    <div class="info">\n'
        f'      <div class="t">{medal}{esc(title)}</div>\n'
        f'      <div class="meta">{esc(meta)}</div>\n'
        f'      <a href="{href}" target="_blank" rel="noopener">观看 ↗</a>\n'
        "    </div>\n  </div>"
    )


def split_blocks(section, cls):
    """Split section into (prefix, [blocks], suffix) around divs of class cls."""
    starts = [m.start() for m in re.finditer(rf'<div class="{cls}">', section)]
    if not starts:
        return section, [], ""
    prefix = section[: starts[0]]
    blocks = []
    for i, s in enumerate(starts):
        e = starts[i + 1] if i + 1 < len(starts) else len(section)
        blocks.append(section[s:e].strip())
    # suffix: trailing closers after last block's own close are ambiguous;
    # keep blocks as-is and drop nothing: last block may include grid close.
    return prefix, blocks, ""


def balance(section):
    diff = section.count("<div") - section.count("</div>")
    if diff > 0:
        section += "</div>" * diff
    elif diff < 0:
        for _ in range(-diff):
            section = re.sub(r"</div>\s*$", "", section)
    return section


def transform_intl_section(section):
    # 2026-12-12+: intl cards already use the domestic structure
    # (card/body, mcard/mbody, vcard/info) and short entries; keep as-is.
    if 'class="body"' in section or 'class="mbody"' in section or 'class="info"' in section:
        return section
    # grid3 -> domestic grid classes by content type
    if 'class="mcard"' in section:
        section = section.replace('class="grid3"', 'class="mcard-grid"')
        prefix, blocks, _ = split_blocks(section, "mcard")
        return prefix + "\n".join(transform_intl_mcard(b) for b in blocks) + "\n</div>"
    if 'class="vcard"' in section:
        section = section.replace('class="grid3"', 'class="video-list"')
        prefix, blocks, _ = split_blocks(section, "vcard")
        return prefix + "\n".join(transform_intl_vcard(b, i) for i, b in enumerate(blocks)) + "\n</div>"
    if 'class="card"' in section:
        section = section.replace('class="grid3"', 'class="grid"')
        prefix, blocks, _ = split_blocks(section, "card")
        return prefix + "\n".join(transform_intl_card(b) for b in blocks) + "\n</div>"
    return section


NAV = """<nav class="topnav">
  <div class="inner">
    <a class="logo" href="index.html"><span class="mark">⬡</span>一言智造</a>
    <div class="navtabs">
      <a href="weekly.html" class="active">每周热点</a>
      <a href="weekly-trends.html">每周趋势</a>
      <a href="blog.html">一言3D汇</a>
      <a href="new3dp.html">新机速测</a>
      <a href="index.html#tools">打印工具</a>
      <a href="index.html#resources">资源中心</a>
      <a href="index.html#community">社区交流</a>
    </div>
    <div class="nav-right">
      <button class="tbtn t-light on" data-t="light" title="浅色模式" aria-label="浅色模式"></button>
      <button class="tbtn t-dark" data-t="dark" title="深色模式" aria-label="深色模式"></button>
    </div>
  </div>
</nav>"""

FAVICON = (
    '<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' '
    "viewBox='0 0 32 32'%3E%3Crect width='32' height='32' fill='%23141414'/%3E"
    "%3Cpath d='M16 6l9 5v10l-9 5-9-5V11z' fill='none' stroke='%23e64b23' stroke-width='2'/%3E%3C/svg%3E\">"
)


def main():
    daily = load("daily-report.html")
    intl = load("intl-report.html")
    style, d_secs = sections(daily)
    d_secs = [balance(s) for s in d_secs]
    _, i_secs = sections(intl)
    i_secs = [balance(transform_intl_section(s)) for s in i_secs]
    m = re.search(r"(\d{4})-(\d{2})-(\d{2})", intl.split("</title>")[0])
    if m:
        from datetime import date, timedelta
        end = date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        window = f"{(end - timedelta(days=7)).isoformat()} ~ {end.isoformat()}"
    else:
        window = "近一周"
    d_count = sum(daily.count(f'class="{c}"') for c in ("card", "mcard", "vcard"))
    i_count = sum(intl.count(f'class="{c}"') for c in ("card", "mcard", "vcard"))
    page = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>每周热点 · 3D打印工作台</title>
<style>{style}</style>
{FAVICON}
<link rel="stylesheet" href="assets/site.css">
</head>
<body data-theme="light">
{NAV}
<div class="wrap">
<header class="hero">
  <h1>每周热点</h1>
  <div class="sub">覆盖窗口：{window}（近一周）· 家用 / 消费级 3D 打印 · 每周六更新 · 北京时间 UTC+8 · 国内与国际分开看</div>
  <div class="statbar"><div class="stat"><b>{d_count}</b><span>国内条目（动态 · 模型榜 · 视频）</span></div><div class="stat"><b>{i_count}</b><span>国际条目（资讯 · 模型榜 · 视频）</span></div></div>
  <div class="btns"><a class="pbtn" href="index.html">← 返回工作站</a></div>
</header>

<h2 class="sec"><span class="no">国</span>国内每周热点</h2>
<div class="lead">国内媒体与厂商动态、MakerWorld 国内区模型榜，以及 B站、抖音、小红书热门视频。</div>
{chr(10).join(d_secs)}

<h2 class="sec"><span class="no">际</span>国际每周热点</h2>
<div class="lead">海外家用 3D 打印资讯、MakerWorld 国际区与 Printables 模型榜，以及 YouTube、TikTok 热门视频。</div>
{chr(10).join(i_secs)}

<footer>
每周热点 · 国内与国际分开更新 · 由 一言智造One3DP 每周六生成，配图存入站点本地</footer>
</div>
<div class="pv-bar" style="text-align:center;color:#8a919c;font-size:12px;margin:16px auto 8px;line-height:1.8;">
  <span id="busuanzi_container_site_pv">本站总访问量 <span id="busuanzi_value_site_pv">-</span> 次 · 今日访客 <span id="busuanzi_value_site_uv">-</span> 人</span>
</div>
<script async src="https://busuanzi.ibruce.info/busuanzi/2.3/busuanzi.pure.mini.js"></script>
<script>
(function(){{
var THEME_KEY='one3dp_theme';
function applyTheme(t){{
  document.body.dataset.theme=t;
  document.querySelectorAll('.tbtn').forEach(function(b){{b.classList.toggle('on',b.dataset.t===t);}});
  try{{localStorage.setItem(THEME_KEY,t);}}catch(e){{}}
}}
document.querySelectorAll('.tbtn').forEach(function(b){{b.addEventListener('click',function(){{applyTheme(b.dataset.t);}});}});
try{{var sv=localStorage.getItem(THEME_KEY);if(sv)applyTheme(sv);}}catch(e){{}}
}})();
</script>
<script src="assets/site.js"></script>
</body>
</html>
"""
    out = WS + "weekly.html"
    open(out, "w", encoding="utf-8").write(page)
    print(f"weekly.html written: {len(page)} bytes, domestic {d_count}, intl {i_count}, "
          f"cards {page.count('class=\"card\"')}, mcards {page.count('class=\"mcard\"')}, vcards {page.count('class=\"vcard\"')}")


if __name__ == "__main__":
    main()
