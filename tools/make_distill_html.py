# -*- coding: utf-8 -*-
"""Generate single-file HTML from distill markdown files."""
import re, sys, io
import markdown

BASE = r"D:\Book\history&&eco\置身事内\置身事内.distill"
OUT = r"D:\Book\history&&eco\置身事内\置身事内.distill.html"
TITLE = "置身事内 · 蒸馏版"
AUTHOR = "兰小欢"

def md(text):
    return markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])

def read(name):
    return io.open(BASE + "\\" + name, encoding="utf-8").read()

overview = read("00-overview.md")
core = read("01-core.md")
chapters = read("02-chapters.md")
glossary = read("03-glossary.md")
methods = read("04-methods.md")

# Split chapters into collapsible sections on '## ' headings
parts = re.split(r"(?m)^(## .+)$", chapters)
chapter_html = ""
toc = []
for i in range(1, len(parts), 2):
    head = parts[i].strip()
    body = parts[i+1] if i+1 < len(parts) else ""
    # first heading line e.g. "## 第一章 ..."
    m = re.match(r"##\s+(.+)", head)
    name = m.group(1).strip() if m else head
    anchor = f"ch-{i//2}"
    toc.append((anchor, name))
    chapter_html += (
        f'<details class="ch" id="{anchor}">'
        f'<summary>{md(head)}</summary>'
        f'<div class="ch-body">{md(body)}</div></details>'
    )

toc_links = "".join(f'<li><a href="#{a}">{n}</a></li>' for a, n in toc)

glossary_table = md(glossary)
# extract just the table for searchable version
rows = re.findall(r"(?m)^\|(.+)\|$", glossary)
terms = []
for r in rows:
    cells = [c.strip() for c in r.strip("|").split("|")]
    if len(cells) >= 2 and cells[0] not in ("术语", "---") and not set(cells[0]) <= set("-: "):
        terms.append(cells[:2])
term_rows = "".join(
    f'<tr data-term="{t[0]}{t[1] if len(t)>1 else ""}"><td class="term">{t[0]}</td><td>{t[1]}</td></tr>'
    for t in terms
)

html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{TITLE}</title>
<style>
:root {{ --ink:#1a1a2e; --accent:#8a5a2b; --bg:#f7f4ef; --card:#fff; --line:#e3ddd0; }}
* {{ box-sizing:border-box; }}
body {{ font-family:"Source Han Serif SC","Noto Serif SC","Songti SC",serif; color:var(--ink); background:var(--bg); margin:0; line-height:1.85; }}
.wrap {{ max-width:880px; margin:0 auto; padding:0 20px 80px; }}
.cover {{ background:linear-gradient(135deg,#2b2118,#4a3524); color:#f3e9d7; padding:56px 20px 44px; text-align:center; }}
.cover h1 {{ font-size:2.1rem; margin:0 0 8px; letter-spacing:.08em; }}
.cover .sub {{ opacity:.85; font-size:1rem; }}
.cover .meta {{ margin-top:18px; font-size:.85rem; opacity:.7; }}
nav.toc {{ background:var(--card); border:1px solid var(--line); border-radius:10px; padding:20px 26px; margin:28px 0; }}
nav.toc h2 {{ margin:0 0 10px; font-size:1.05rem; }}
nav.toc ol {{ margin:0; padding-left:20px; columns:2; column-gap:32px; }}
nav.toc a {{ color:var(--accent); text-decoration:none; }}
nav.toc a:hover {{ text-decoration:underline; }}
section.h2 {{ margin:44px 0 18px; padding-bottom:8px; border-bottom:2px solid var(--accent); font-size:1.4rem; }}
h3 {{ font-size:1.12rem; margin:26px 0 10px; }}
h4 {{ font-size:1rem; margin:20px 0 8px; color:#3d3226; }}
p {{ margin:10px 0; }}
ul,ol {{ padding-left:24px; }}
li {{ margin:4px 0; }}
blockquote {{ border-left:3px solid var(--accent); margin:14px 0; padding:6px 16px; background:#faf6ee; color:#4a3f30; }}
code {{ background:#efe9dd; padding:1px 6px; border-radius:4px; font-size:.9em; }}
pre {{ background:#26221c; color:#e8dfc9; padding:16px; border-radius:8px; overflow-x:auto; }}
pre code {{ background:none; color:inherit; padding:0; }}
hr {{ border:none; border-top:1px solid var(--line); margin:30px 0; }}
.core-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:14px; margin:18px 0; }}
.core-card {{ background:var(--card); border:1px solid var(--line); border-left:4px solid var(--accent); border-radius:8px; padding:14px 18px; }}
.core-card h4 {{ margin:0 0 6px; color:var(--accent); }}
.core-card p {{ margin:0; font-size:.95rem; }}
details.ch {{ background:var(--card); border:1px solid var(--line); border-radius:10px; margin:14px 0; }}
details.ch summary {{ cursor:pointer; padding:14px 20px; font-weight:600; font-size:1.08rem; list-style:none; }}
details.ch summary::before {{ content:"▸ "; color:var(--accent); }}
details.ch[open] summary::before {{ content:"▾ "; }}
details.ch summary:hover {{ background:#faf6ee; border-radius:10px; }}
.ch-body {{ padding:0 22px 18px; border-top:1px dashed var(--line); }}
.ch-body h2 {{ display:none; }}
.gsearch {{ width:100%; padding:10px 14px; font-size:1rem; border:1px solid var(--line); border-radius:8px; margin:14px 0; font-family:inherit; }}
table.gloss {{ width:100%; border-collapse:collapse; background:var(--card); font-size:.92rem; }}
table.gloss td {{ border:1px solid var(--line); padding:8px 12px; vertical-align:top; }}
table.gloss td.term {{ font-weight:600; width:22%; white-space:nowrap; }}
tr.hide {{ display:none; }}
.method-card {{ background:var(--card); border:1px solid var(--line); border-radius:10px; padding:18px 22px; margin:14px 0; }}
.method-card h3 {{ margin-top:0; color:var(--accent); }}
footer {{ margin-top:60px; padding-top:20px; border-top:1px solid var(--line); font-size:.8rem; color:#8a7f6d; text-align:center; }}
@media (max-width:640px) {{ nav.toc ol {{ columns:1; }} .cover h1 {{ font-size:1.6rem; }} }}
</style>
</head>
<body>
<div class="cover">
  <h1>{TITLE}</h1>
  <div class="sub">{AUTHOR} · 经济学 / 中国改革 · 单文件蒸馏版</div>
  <div class="meta">上篇微观机制 × 下篇宏观现象 · 全书一条主线：地方政府如何推动工业化与城市化，以及代价是什么</div>
</div>
<div class="wrap">

<h2 class="h2" id="overview">全书概览</h2>
{md(overview)}

<h2 class="h2" id="toc">目录</h2>
<nav class="toc"><ol>{toc_links}</ol></nav>

<h2 class="h2" id="core">核心观点</h2>
{md(core)}

<h2 class="h2" id="chapters">分章精读</h2>
<p style="color:#8a7f6d;font-size:.9rem">点击章节标题展开/折叠。</p>
{chapter_html}

<h2 class="h2" id="methods">方法论与可迁移框架</h2>
{md(methods)}

<h2 class="h2" id="glossary">术语表</h2>
<input class="gsearch" id="gq" type="search" placeholder="搜索术语（如：城投、分税制、隧道效应…）" oninput="filt()">
<table class="gloss"><tbody id="gt">{term_rows}</tbody></table>

<footer>
本页面由 book-distill skill 自动生成 · 内容为 AI 蒸馏笔记，非原书文本 · 原书版权归作者及出版社所有<br>
原书：{AUTHOR}《置身事内：中国政府与经济发展》
</footer>
</div>
<script>
function filt() {{
  var q = document.getElementById('gq').value.trim().toLowerCase();
  document.querySelectorAll('#gt tr').forEach(function(tr) {{
    tr.classList.toggle('hide', q && tr.dataset.term.toLowerCase().indexOf(q) === -1);
  }});
}}
</script>
</body>
</html>"""

io.open(OUT, "w", encoding="utf-8").write(html)
print("written:", OUT, len(html), "bytes")
