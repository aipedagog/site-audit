#!/usr/bin/env python3
"""
render_audit.py — собирает HTML-разбор сайта на рабочий стол.

Вход: JSON (его готовит Claude-председатель после совета). Формат:
  {
    "url": "https://...",
    "generated_at": "14.06.2026 22:30",
    "audience": "кому адресован сайт (опционально)",
    "verdict": "общий вердикт в 1-2 предложения",
    "understood": "что советники поняли про продукт со страницы (тест ясности)",
    "confidence": "высокая / средняя / низкая + почему",
    "strong": ["сильная сторона", ...],
    "weak":   ["слабое место / сомнение", ...],
    "changes":["конкретная правка в порядке приоритета", ...],
    "by_advisor": [
      {"name": "Claude (председатель)", "take": "..."},
      {"name": "GPT-5.5 (codex)",       "take": "..."},
      {"name": "Qwen",                  "take": "..."}
    ]
  }

Запуск:
  python3 render_audit.py audit.json
  python3 render_audit.py audit.json --out "~/Desktop/Аудит.html"
"""
import argparse
import html
import json
import os
import re
from datetime import datetime


def esc(s):
    return html.escape(str(s or ""))


def li_list(items, cls=""):
    if not items:
        return '<p class="empty">—</p>'
    lis = "".join(f"<li>{esc(x)}</li>" for x in items)
    return f'<ul class="{cls}">{lis}</ul>'


def changes_list(items):
    if not items:
        return '<p class="empty">—</p>'
    out = []
    for i, x in enumerate(items, 1):
        out.append(f'<div class="change"><span class="cn">{i}</span><span>{esc(x)}</span></div>')
    return "".join(out)


def advisors(items):
    if not items:
        return ""
    cards = []
    for a in items:
        cards.append(f"""
      <div class="adv">
        <div class="adv-name">{esc(a.get('name'))}</div>
        <div class="adv-take">{esc(a.get('take'))}</div>
      </div>""")
    return f'<div class="adv-grid">{"".join(cards)}</div>'


def render(d):
    url = esc(d.get("url"))
    host = re.sub(r"^https?://", "", d.get("url", "")).rstrip("/")
    generated = esc(d.get("generated_at") or datetime.now().strftime("%d.%m.%Y %H:%M"))
    audience = esc(d.get("audience"))
    aud_html = f'<div class="aud">Целевой покупатель: {audience}</div>' if audience else ""
    return f"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Аудит сайта · {esc(host)}</title>
<style>
  :root{{--bg:#0e1424;--card:#16203a;--ink:#eaf1fb;--muted:#9fb1cc;--teal:#22d3ee;--teal2:#38bdf8;
        --green:#34d399;--amber:#fbbf24;--line:rgba(255,255,255,.08)}}
  *{{box-sizing:border-box}}
  body{{margin:0;background:linear-gradient(160deg,#0b1020,#0e1424 40%);color:var(--ink);
       font-family:"Manrope",-apple-system,"Segoe UI",system-ui,sans-serif;line-height:1.65;font-size:18px}}
  .wrap{{max-width:800px;margin:0 auto;padding:46px 22px 90px}}
  .kicker{{color:var(--teal);font-weight:700;letter-spacing:.12em;text-transform:uppercase;font-size:13px}}
  h1{{font-size:32px;letter-spacing:-.02em;margin:10px 0 6px}}
  h1 a{{color:var(--teal2);text-decoration:none}}
  .meta{{color:var(--muted);font-size:14px;margin-bottom:8px}}
  .aud{{color:var(--muted);font-size:15px;margin-bottom:18px}}
  .verdict{{background:rgba(52,211,153,.08);border:1px solid rgba(52,211,153,.28);border-radius:16px;
           padding:18px 20px;margin:18px 0;font-size:19px}}
  .conf{{font-size:15px;color:var(--muted);margin-top:8px}}
  h2{{font-size:15px;letter-spacing:.08em;text-transform:uppercase;margin:38px 0 14px}}
  h2.s{{color:var(--green)}} h2.w{{color:var(--amber)}} h2.c{{color:var(--teal2)}} h2.u{{color:var(--muted)}}
  .box{{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px 22px}}
  ul{{margin:0;padding-left:22px}} li{{margin:8px 0}}
  .understood{{font-size:17px;color:#dce6f5}}
  .change{{display:flex;gap:14px;align-items:flex-start;background:var(--card);border:1px solid var(--line);
          border-left:3px solid var(--teal2);border-radius:14px;padding:14px 18px;margin:10px 0}}
  .change .cn{{flex:0 0 auto;width:30px;height:30px;border-radius:50%;background:rgba(56,189,248,.16);
              color:var(--teal2);font-weight:800;display:flex;align-items:center;justify-content:center}}
  .adv-grid{{display:grid;gap:12px}}
  .adv{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 18px}}
  .adv-name{{font-weight:800;color:var(--teal2);font-size:15px;margin-bottom:4px}}
  .adv-take{{color:#dce6f5;font-size:16px}}
  .empty{{color:var(--muted)}}
  .foot{{margin-top:40px;color:var(--muted);font-size:14px;text-align:center;
        border-top:1px solid var(--line);padding-top:20px}}
</style>
</head>
<body>
<div class="wrap">
  <div class="kicker">Аудит сайта · совет ИИ</div>
  <h1><a href="{url}" target="_blank">{esc(host)}</a></h1>
  <div class="meta">{generated} · мнения: Claude + GPT-5.5 + Qwen</div>
  {aud_html}

  <div class="verdict">
    {esc(d.get('verdict'))}
    <div class="conf">Уверенность: {esc(d.get('confidence'))}</div>
  </div>

  <h2 class="u">Что считалось со страницы</h2>
  <div class="box understood">{esc(d.get('understood'))}</div>

  <h2 class="s">Сильные стороны</h2>
  <div class="box">{li_list(d.get('strong'))}</div>

  <h2 class="w">Слабые места и сомнения</h2>
  <div class="box">{li_list(d.get('weak'))}</div>

  <h2 class="c">Что поправить в первую очередь</h2>
  {changes_list(d.get('changes'))}

  <h2 class="u">По советникам</h2>
  {advisors(d.get('by_advisor'))}

  <div class="foot">Собрано скиллом site-audit · решения за вами</div>
</div>
</body>
</html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("--out")
    args = ap.parse_args()
    with open(os.path.expanduser(args.input)) as f:
        d = json.load(f)
    out = args.out
    if not out:
        host = re.sub(r"^https?://", "", d.get("url", "site")).rstrip("/").split("/")[0]
        stamp = datetime.now().strftime("%Y-%m-%d")
        out = os.path.expanduser(f"~/Desktop/Аудит {host} {stamp}.html")
    out = os.path.expanduser(out)
    with open(out, "w") as f:
        f.write(render(d))
    print(out)


if __name__ == "__main__":
    main()
