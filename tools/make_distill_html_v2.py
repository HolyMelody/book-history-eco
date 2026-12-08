# -*- coding: utf-8 -*-
"""Generate v2 single-file HTML for 置身事内 distill (self-study style)."""
import re, io, os
import markdown

BASE = r"D:\Book\history&&eco\置身事内\置身事内.distill-v2"
OUT = r"D:\Book\history&&eco\置身事内\置身事内.distill-v2.html"
TITLE = "置身事内 · 蒸馏版"
AUTHOR = "兰小欢"

def md(text):
    return markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])

def read(name):
    return io.open(os.path.join(BASE, name), encoding="utf-8").read()

roadmap = read("00-roadmap.md")
core = read("01-core.md")
glossary = read("03-glossary.md")
methods = read("04-methods.md")

# Concatenate chapter parts in order
chapters = ""
for part in ["chapters-a.md", "chapters-b.md", "chapters-c.md", "chapters-d.md", "chapters-e.md"]:
    chapters += read(part) + "\n\n"

# Linkify "第 N 章" in roadmap to chapter anchors
CHMAP = {"前言":"ch-0","第一章":"ch-1","第二章":"ch-2","第三章":"ch-3","第四章":"ch-4",
         "第五章":"ch-5","第六章":"ch-6","第七章":"ch-7","第八章":"ch-8","结语":"ch-9","还看今朝":"ch-10"}
def linkify_roadmap(html):
    for name, anchor in CHMAP.items():
        html = html.replace(f"{name}", f'<a href="#{anchor}">{name}</a>')
    return html

# Split chapters on '## ' into collapsible details
parts = re.split(r"(?m)^(## .+)$", chapters)
chapter_html = ""
toc = []
for i in range(1, len(parts), 2):
    head = parts[i].strip()
    body = parts[i+1] if i+1 < len(parts) else ""
    m = re.match(r"##\s+(.+)", head)
    name = m.group(1).strip() if m else head
    anchor = f"ch-{len(toc)}"
    toc.append((anchor, name))
    chapter_html += (
        f'<details class="ch" id="{anchor}">'
        f'<summary>{md(head)}</summary>'
        f'<div class="ch-body prose">{md(body)}</div></details>'
    )
toc_links = "".join(f'<li><a href="#{a}">{n}</a></li>' for a, n in toc)

# Glossary: 3-col table -> searchable rows
rows = re.findall(r"(?m)^\|(.+)\|$", glossary)
terms = []
for r in rows:
    cells = [c.strip() for c in r.strip("|").split("|")]
    if len(cells) >= 3 and cells[0] not in ("术语", "---") and not set(cells[0]) <= set("-: "):
        terms.append(cells[:3])
term_rows = "".join(
    f'<tr data-term="{t[0]}{t[1]}{t[2]}"><td class="term">{t[0]}</td><td class="pic">{t[1]}</td><td>{t[2]}</td></tr>'
    for t in terms
)

html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{TITLE}</title>
<style>
:root {{ --ink:#1a1a2e; --accent:#8a5a2b; --bg:#f7f4ef; --card:#fff; --line:#e3ddd0; --dim:#8a7f6d; }}
* {{ box-sizing:border-box; }}
body {{ font-family:"Source Han Serif SC","Noto Serif SC","Songti SC",serif; color:var(--ink); background:var(--bg); margin:0; line-height:1.95; }}
.wrap {{ max-width:920px; margin:0 auto; padding:0 20px 80px; }}
.cover {{ background:linear-gradient(135deg,#2b2118,#4a3524); color:#f3e9d7; padding:56px 20px 44px; text-align:center; }}
.cover h1 {{ font-size:2.1rem; margin:0 0 8px; letter-spacing:.08em; }}
.cover .sub {{ opacity:.85; font-size:1rem; }}
.cover .meta {{ margin-top:18px; font-size:.85rem; opacity:.7; max-width:640px; margin-left:auto; margin-right:auto; }}
nav.toc {{ background:var(--card); border:1px solid var(--line); border-radius:10px; padding:20px 26px; margin:28px 0; }}
nav.toc h2 {{ margin:0 0 10px; font-size:1.05rem; }}
nav.toc ol {{ margin:0; padding-left:20px; columns:2; column-gap:32px; }}
nav.toc a {{ color:var(--accent); text-decoration:none; }}
nav.toc a:hover {{ text-decoration:underline; }}
section.h2 {{ margin:44px 0 18px; padding-bottom:8px; border-bottom:2px solid var(--accent); font-size:1.4rem; }}
h3 {{ font-size:1.12rem; margin:30px 0 12px; padding-left:10px; border-left:3px solid var(--accent); }}
h4 {{ font-size:1rem; margin:20px 0 8px; color:#3d3226; }}
p {{ margin:10px 0; }}
.prose p {{ text-indent:2em; }}
.prose h3+p, .prose h4+p, .prose blockquote+p, .prose ul+p, .prose ol+p, .prose pre+p, .prose table+p, .prose hr+p, .prose p:first-child, .prose li p, .prose td p, .prose blockquote p {{ text-indent:0; }}
ul,ol {{ padding-left:24px; }}
li {{ margin:4px 0; }}
blockquote {{ border-left:3px solid var(--accent); margin:14px 0; padding:6px 16px; background:#faf6ee; color:#4a3f30; }}
blockquote.guess {{ border-left-color:#4a7a4a; background:#f2f7f0; }}
blockquote.quiz {{ border-left-color:#5a6a8a; background:#f0f3f8; }}
code {{ background:#efe9dd; padding:1px 6px; border-radius:4px; font-size:.9em; }}
pre {{ background:#26221c; color:#e8dfc9; padding:16px; border-radius:8px; overflow-x:auto; }}
pre code {{ background:none; color:inherit; padding:0; }}
hr {{ border:none; border-top:1px solid var(--line); margin:30px 0; }}
details.ch {{ background:var(--card); border:1px solid var(--line); border-radius:10px; margin:14px 0; }}
details.ch summary {{ cursor:pointer; padding:14px 20px; font-weight:600; font-size:1.08rem; list-style:none; }}
details.ch summary::before {{ content:"▸ "; color:var(--accent); }}
details.ch[open] summary::before {{ content:"▾ "; }}
details.ch summary:hover {{ background:#faf6ee; border-radius:10px; }}
.ch-body {{ padding:0 22px 18px; border-top:1px dashed var(--line); }}
.ch-body h2 {{ display:none; }}
.selftest h3 {{ color:#5a6a8a; }}
.caseways td:first-child {{ white-space:nowrap; font-weight:600; }}
.gsearch {{ width:100%; padding:10px 14px; font-size:1rem; border:1px solid var(--line); border-radius:8px; margin:14px 0; font-family:inherit; }}
table.gloss {{ width:100%; border-collapse:collapse; background:var(--card); font-size:.88rem; }}
table.gloss td {{ border:1px solid var(--line); padding:8px 12px; vertical-align:top; }}
table.gloss td.term {{ font-weight:600; width:14%; white-space:nowrap; }}
table.gloss td.pic {{ width:26%; color:var(--dim); font-style:italic; }}
tr.hide {{ display:none; }}
.formula {{ background:linear-gradient(135deg,#3a2f22,#5a4630); color:#f3e9d7; border-radius:10px; padding:20px 24px; margin:18px 0; font-size:1.05rem; }}
.formula .f {{ font-size:1.2rem; font-weight:600; text-align:center; margin:8px 0; }}
.formula .note {{ font-size:.85rem; opacity:.8; text-align:center; }}
.numgrid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:14px; margin:18px 0; }}
.numcard {{ background:var(--card); border:1px solid var(--line); border-radius:10px; padding:16px; text-align:center; }}
.numcard .n {{ font-size:1.6rem; font-weight:700; color:var(--accent); }}
.numcard .d {{ font-size:.82rem; color:var(--dim); margin-top:4px; }}
.pathgrid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:14px; margin:18px 0; }}
.pathcard {{ background:var(--card); border:1px solid var(--line); border-left:4px solid var(--accent); border-radius:8px; padding:14px 18px; }}
.pathcard h4 {{ margin:0 0 8px; color:var(--accent); }}
footer {{ margin-top:60px; padding-top:20px; border-top:1px solid var(--line); font-size:.8rem; color:var(--dim); text-align:center; }}
@media (max-width:640px) {{ nav.toc ol {{ columns:1; }} .cover h1 {{ font-size:1.6rem; }} table.gloss {{ font-size:.8rem; }} }}
</style>
</head>
<body>
<div class="cover">
  <h1>{TITLE}</h1>
  <div class="sub">{AUTHOR} · 经济学 / 中国改革 · 自学体蒸馏版</div>
  <div class="meta">带着问题读这本书：每章先押答案，再看机制，再做自测。三条路径任选——2小时看懂全书、关心房价债务看第5-7章、想懂政府投资看第3-4章。</div>
</div>
<div class="wrap">

<h2 class="h2" id="roadmap">精读路线图</h2>
<div class="prose">{linkify_roadmap(md(roadmap))}</div>

<h2 class="h2" id="core">核心观点</h2>
<div class="prose">{md(core)}</div>

<h2 class="h2" id="formula">一张图看懂全书</h2>
<div class="formula">
  <div class="f">地方财政缺口 × 土地资本化 × 官员晋升激励</div>
  <div class="note">= 高速工业化/城市化 ＋ 债务与失衡</div>
  <div class="note" style="margin-top:10px">钱从哪来（分税制）→ 拿什么抵押（土地）→ 谁在决策（晋升锦标赛）→ 换来什么（增长+代价）</div>
</div>
<div class="numgrid">
  <div class="numcard"><div class="n">89%</div><div class="d">土地财政收入 / 地方公共预算收入（2018）</div></div>
  <div class="numcard"><div class="n">258%</div><div class="d">债务总量 / GDP（2018 末，中美持平）</div></div>
  <div class="numcard"><div class="n">47% vs 23%</div><div class="d">中国 vs 欧美 投资占 GDP 比重峰值</div></div>
  <div class="numcard"><div class="n">3 条线</div><div class="d">财政线 · 城市化线 · 政府角色线，在第8章汇合</div></div>
</div>

<h2 class="h2" id="toc">目录</h2>
<nav class="toc"><ol>{toc_links}</ol></nav>

<h2 class="h2" id="chapters">分章精读</h2>
<p style="color:var(--dim);font-size:.9rem">每章结构：先押个答案 → 机制拆解 → 案例四向（原书/平行/当代镜鉴/边界）→ 自测 → 收敛。点击标题展开。</p>
{chapter_html}

<h2 class="h2" id="methods">方法论与可迁移框架</h2>
<div class="prose">{md(methods)}</div>

<h2 class="h2" id="glossary">术语表</h2>
<input class="gsearch" id="gq" type="search" placeholder="搜索术语或人话画面（如：城投、分税制、隧道效应、LP…）" oninput="filt()">
<table class="gloss"><tbody id="gt">{term_rows}</tbody></table>

<footer>
本页面由 book-distill skill v2 生成 · 蒸馏笔记，非原书文本 · 原书版权归作者及出版社所有<br>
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
print("written:", OUT, len(html), "chars,", os.path.getsize(OUT), "bytes")
print("chapters:", len(toc), "glossary rows:", len(terms))
