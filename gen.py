#!/usr/bin/env python3
"""Generate the hk4price /cmhk plan overview page from hk-telecom-seo CMHK data."""
import json, re, html, pathlib

SRC = pathlib.Path('/home/one/.hermes-cmhk/cache/scratch/hk-telecom-seo/data/cmhk/mobile-plans.json')
OUT = pathlib.Path('/home/one/.hermes-cmhk/cache/scratch/hk4price-cmhk/index.html')

plans = json.loads(SRC.read_text(encoding='utf-8'))
plans.sort(key=lambda p: p.get('sortOrder', 99))

GROUPS = [
    ('slash', '青年／學生 Slash', '18–29 歲本人登記，或家長代 6–17 歲子女登記', lambda p: p['id'].startswith('cmhk-slash')),
    ('extreme', '大眾 5G 計劃', '香港身份證／往來港澳通行證／護照登記，24 個月約', lambda p: p['id'].startswith('cmhk-ext-')),
    ('gba', '一咭兩地', '中港共用數據', lambda p: '2place' in p['id']),
    ('priv', '5.5G 全球通 Privilege', '中港共用＋環球數據，含手機禮券', lambda p: 'priv' in p['id']),
]

def gb(text):
    m = re.search(r'(\d+)\s*GB', text or '')
    return int(m.group(1)) if m else None

def per_gb(p):
    g = gb(p.get('dataLocal', ''))
    if not g:
        return None
    return p['monthlyFee'] / g

def strip_label(text, *labels):
    t = text or ''
    for l in labels:
        if t.startswith(l):
            t = t[len(l):].lstrip()
    return t

def esc(s):
    return html.escape(s or '')

def card(p):
    avg = re.search(r'平均月費 \$(\d+)', p.get('highlights', ''))
    per = per_gb(p)
    hl = [h for h in p.get('highlights', '').split('｜') if h]
    return f'''
    <article class="card{' hot' if p.get('isRecommended') else ''}">
      <header class="card-h">
        <h3>{esc(p['planName'])}</h3>
        <div class="price"><span class="cur">HK$</span><b>{p['monthlyFee']}</b><span class="per">/月</span></div>
        <div class="sub">
          <span>{p['contractMonths']} 個月約</span>
          {f'<span class="avg">平均 ${avg.group(1)}／月</span>' if avg else ''}
          {f'<span class="pgb">${per:.2f}／GB</span>' if per else ''}
        </div>
      </header>
      <dl class="spec">
        <div><dt>本地數據</dt><dd>{esc(strip_label(p.get('dataLocal',''), '本地數據', '中港共用數據'))}</dd></div>
        <div><dt>內地澳門</dt><dd>{esc(strip_label(p.get('dataGba',''), '內地澳門'))}</dd></div>
        <div><dt>通話</dt><dd>{esc(p.get('voiceMins',''))}</dd></div>
      </dl>
      <ul class="hl">
        {''.join(f'<li>{esc(h)}</li>' for h in hl)}
      </ul>
      {f'<p class="perk">{esc(p["hiddenPerk"])}</p>' if p.get('hiddenPerk') else ''}
    </article>'''

body = []
for key, title, note, pred in GROUPS:
    items = [p for p in plans if pred(p)]
    if not items:
        continue
    body.append(f'<section class="grp" id="{key}"><div class="grp-h"><h2>{title}</h2><p>{note}</p></div><div class="grid">{"".join(card(p) for p in items)}</div></section>')

HTML = f'''<!DOCTYPE html>
<html lang="zh-HK">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
<title>CMHK 5G 計劃一覽｜2026 年 12 月最新月費・數據・優惠｜hk4price</title>
<meta name="description" content="中國移動香港（CMHK）2026 年 12 月 5G 計劃總覽：Slash 青年學生 60／100／200GB、5G極致 50／100／200／300GB、一咭兩地、5.5G Privilege。列出月費、平均月費、每 GB 成本、內地澳門數據及上台優惠。" />
<style>
:root{{
  --paper:#F6F8FC; --ink:#262729; --ink-70:rgba(38,39,41,.72); --ink-55:rgba(38,39,41,.6);
  --line:rgba(38,39,41,.14); --blue:#2F80F4; --blue-ink:#1553BE; --deep:#0E1B33;
  --sans:"Noto Sans TC","PingFang TC","Microsoft JhengHei",system-ui,sans-serif;
}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--paper);color:var(--ink);font-family:var(--sans);line-height:1.6;-webkit-font-smoothing:antialiased}}
.wrap{{max-width:1180px;margin:0 auto;padding:0 clamp(1rem,4vw,2.5rem)}}
header.top{{background:var(--deep);color:#fff;padding:clamp(2rem,6vw,3.5rem) 0 clamp(1.5rem,4vw,2.5rem)}}
header.top .kicker{{color:#3DE9F8;font-size:.8rem;letter-spacing:.14em;text-transform:uppercase;margin:0 0 .6rem}}
header.top h1{{font-size:clamp(1.6rem,4.2vw,2.6rem);margin:0 0 .7rem;font-weight:700;letter-spacing:-.01em}}
header.top p{{margin:0;color:rgba(255,255,255,.78);max-width:46rem;font-size:.95rem}}
nav.jump{{display:flex;gap:.5rem;flex-wrap:wrap;padding:1rem 0}}
nav.jump a{{font-size:.85rem;text-decoration:none;color:var(--blue-ink);background:#fff;border:1px solid var(--line);border-radius:999px;padding:.35rem .85rem}}
section.grp{{padding:clamp(1.75rem,4vw,2.75rem) 0;border-top:1px solid var(--line)}}
.grp-h h2{{margin:0;font-size:clamp(1.15rem,2.4vw,1.5rem)}}
.grp-h p{{margin:.3rem 0 0;color:var(--ink-55);font-size:.88rem}}
.grid{{display:grid;gap:1rem;grid-template-columns:repeat(auto-fill,minmax(min(100%,19rem),1fr));margin-top:1.25rem}}
.card{{background:#fff;border:1px solid var(--line);border-radius:14px;padding:1.1rem 1.15rem;display:flex;flex-direction:column;gap:.85rem}}
.card.hot{{border-color:var(--blue);box-shadow:0 6px 24px rgba(47,128,244,.12)}}
.card-h h3{{margin:0;font-size:1rem;font-weight:650;line-height:1.4}}
.price{{display:flex;align-items:baseline;gap:.15rem;margin-top:.35rem}}
.price .cur{{font-size:.8rem;color:var(--ink-55)}}
.price b{{font-size:1.85rem;letter-spacing:-.02em}}
.price .per{{font-size:.8rem;color:var(--ink-55)}}
.sub{{display:flex;gap:.45rem;flex-wrap:wrap;margin-top:.4rem}}
.sub span{{font-size:.72rem;padding:.15rem .5rem;border-radius:6px;background:rgba(47,128,244,.08);color:var(--blue-ink)}}
.sub .avg{{background:rgba(14,27,51,.06);color:var(--ink-70)}}
.sub .pgb{{background:rgba(14,27,51,.06);color:var(--ink-70)}}
.spec{{margin:0;display:grid;gap:.4rem;font-size:.83rem}}
.spec div{{display:grid;grid-template-columns:4.2rem 1fr;gap:.5rem}}
.spec dt{{color:var(--ink-55);margin:0}}
.spec dd{{margin:0;color:var(--ink-70)}}
ul.hl{{margin:0;padding-left:1rem;font-size:.8rem;color:var(--ink-70)}}
ul.hl li{{margin:.18rem 0}}
.perk{{margin:0;font-size:.78rem;color:var(--ink-55);border-top:1px dashed var(--line);padding-top:.6rem}}
footer{{background:var(--deep);color:rgba(255,255,255,.8);padding:2rem 0;font-size:.82rem;margin-top:2rem}}
footer a{{color:#3DE9F8;text-decoration:none}}
.cta{{display:inline-block;margin-top:.8rem;background:var(--blue);color:#fff;text-decoration:none;padding:.7rem 1.2rem;border-radius:999px;font-weight:600;font-size:.9rem}}
.note{{font-size:.78rem;color:var(--ink-55);padding:1rem 0 0}}
</style>
</head>
<body>
<header class="top"><div class="wrap">
  <p class="kicker">hk4price · 中國移動香港</p>
  <h1>CMHK 5G 計劃一覽（2026 年 12 月）</h1>
  <p>全部計劃整理自 CMHK 2026 年 12 月最新價目：月費、合約期、本地及內地澳門數據、上台優惠、平均月費同每 GB 成本。第三方整理，並非 CMHK 官方網站。</p>
</div></header>
<div class="wrap">
  <nav class="jump">
    <a href="#slash">青年／學生</a><a href="#extreme">大眾 5G</a><a href="#gba">一咭兩地</a><a href="#priv">Privilege</a>
  </nav>
  {''.join(body)}
  <p class="note">平均月費＝（月費 × 已繳月數 − 一次性獎賞）÷ 合約月數，按各計劃「免 1 個月／6 個月」或積分券計。每 GB 成本＝月費 ÷ 計劃本地數據總量，僅供比較，未計贈送數據。優惠期以 CMHK 公佈為準（現行至 2026/12/31）。</p>
</div>
<footer><div class="wrap">
  <strong>想知最新隱藏優惠／攜號轉台安排？</strong>
  <p>WhatsApp 查詢：<a href="https://wa.link/cmhk">wa.link/cmhk</a>　電話：9092 9995</p>
  <a class="cta" href="https://wa.link/cmhk">WhatsApp 查詢</a>
  <p style="margin-top:1.2rem;opacity:.6">資料整理：hk4price｜更新日期：2026-12-01</p>
</div></footer>
</body>
</html>
'''
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(HTML, encoding='utf-8')
print('written', OUT, len(HTML), 'bytes;', len(plans), 'plans')
