"""用 posts/*.md 生成“杂谈”栏目，样式和脚本与 /sunxue/ 共用一套。用法：python3 build.py
新增一篇：放进 posts/，在 POSTS 最前面加一行，配图放到 网址名/cover.jpg。"""
import html, re
from datetime import date
from pathlib import Path

ROOT, SITE = Path(__file__).parent, "https://heyseymoursky.github.io/blog"
INTRO = "连载之外的长推文"
# 网址名: (日期, 英文名, 原推文)，新的在前
POSTS = {
    "cyberpunk-year-one": ("2026-12-24", "Cyberpunk: Year One", "https://x.com/imseymourskye/status/2135877279721070783"),
}


def body(md):
    """空行分段，段内换行照原样；“1. ”开头的行是编号列表。"""
    out = []
    for block in re.split(r"\n\s*\n", md.strip()):
        lines = [html.escape(l.strip(), quote=False) for l in block.splitlines()]
        items = [re.sub(r"^\d+\. ", "", l) for l in lines if re.match(r"\d+\. ", l)]
        text = [l for l in lines if not re.match(r"\d+\. ", l)]
        if text: out.append(f"<p>{'<br>'.join(text)}</p>")
        if items: out.append("<ol>\n" + "\n".join(f"<li>{i}</li>" for i in items) + "\n</ol>")
    return "\n".join(out)


def cn(day):
    d = date.fromisoformat(day)
    return f"{d.year} 年 {d.month} 月 {d.day} 日"


def page(path, title, desc, kind, main, edge="", image="", style=""):
    url = f"{SITE}/{path}"
    og = f'<meta property="og:image" content="{url}{image}">\n' if image else ""
    (ROOT / path / "index.html").write_text(f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
{og}<meta name="twitter:card" content="summary">
<link rel="canonical" href="{url}">
<link rel="icon" href="/icon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Literata:ital,opsz,wght@0,7..72,400..700;1,7..72,400..700&amp;family=Noto+Serif+SC:wght@400..700&amp;family=ZCOOL+KuaiLe&amp;display=swap">
<link rel="stylesheet" href="/sunxue/style.css">
{style}<script>try{{var t=localStorage.theme}}catch(e){{}}document.documentElement.dataset.theme=t||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light')</script>
<script src="/sunxue/site.js" defer></script>
</head>
<body class="{kind}">
<div class="bar"><a class="me" href="/"><img src="https://github.com/heyseymoursky.png?size=240" alt="" width="30" height="30">Seymour</a>
<div class="tools"><button id="theme" type="button" aria-label="切换浅色和深色" title="切换浅色和深色"><svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="7.25"/><path d="M10 2.75a7.25 7.25 0 0 1 0 14.5z"/></svg></button></div></div>
{main}
<footer>{edge}<p><a href="https://x.com/imseymourskye">X</a><a href="https://github.com/heyseymoursky">GitHub</a></p></footer>
</body>
</html>
""", encoding="utf-8")


STYLE = """<style>
.post { display: block; max-width: 40.5rem; }
.read footer p { max-width: 38rem; }
article ol { padding-left: 1.5em; }
article li + li { margin-top: .5em; }
article img { display: block; width: 100%; max-width: 26rem; height: auto; margin: 2.5rem auto 0; border-radius: 4px; }
</style>
"""
EDGE = re.search(r'<svg class="edge".*?</svg>', (ROOT.parent / "index.html").read_text(encoding="utf-8"))[0]
items = ""
for slug, (day, en, tweet) in POSTS.items():
    title, md = (ROOT / "posts" / f"{slug}.md").read_text(encoding="utf-8").strip().split("\n", 1)
    page(f"{slug}/", title, html.escape(md.strip().split("\n")[0]), "read", f"""<main class="post">
<header><p class="series"><a href="/blog/">杂谈</a></p>
<h1>{title}</h1>
<p class="sub" lang="en">{en}</p>
<p class="meta"><time datetime="{day}">{cn(day)}</time><a href="{tweet}">原推文</a></p></header>
<article>
{body(md)}
<img src="cover.jpg" alt="{en}" loading="lazy">
</article>
<nav><a href="/blog/">全部文章</a></nav>
</main>""", image="cover.jpg", style=STYLE)
    items += (f'<li><a href="/blog/{slug}/"><span class="t">{title}<small lang="en">{en}</small></span>'
              f'<time datetime="{day}">{cn(day)}</time></a></li>\n')

page("", "杂谈", INTRO, "comic", f"""<header class="sky"><div class="wrap"><h1 class="title">杂谈</h1></div>{EDGE}</header>
<main class="wrap">
<p class="tagline" lang="en">Blog</p>
<p class="intro">{INTRO}</p>
<ol class="list">
{items}</ol>
</main>""", edge=EDGE, style="<style>.list time { margin-left: 0; }</style>\n")
