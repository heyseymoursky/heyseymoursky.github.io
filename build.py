"""生成主页和“杂谈”，顺带重新生成孙学连载。用法：python3 build.py
模板、样式和脚本都用 sunxue 仓库里的一套，所以要先把 sunxue 放在本目录下。
新增杂谈：正文放 blog/posts/网址名.md，配图放 blog/网址名/cover.jpg，再在 BLOG 里加一行。"""
import html, re
from pathlib import Path
from sunxue.build import BASE, ORIGIN, POSTS, T, board, day, entry, lead, page, tidy, top

ROOT = Path(__file__).parent
KW = dict(root=ROOT, foot=("GitHub", "https://github.com/heyseymoursky"))
# 网址名: (日期, 英文名, 原推文)
BLOG = {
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
    return tidy("\n".join(out))


time = lambda d: f'<time datetime="{d}">{day(d, "zh")}</time>'
small = lambda s: f'<small lang="en">{html.escape(s)}</small>'
feed = []  # (日期, 主页上的条目)

for no, p in POSTS["zh"].items():
    en = POSTS["en"].get(no)
    feed.append((p["date"], entry(f"{BASE}{no}/", p["title"], small(en["title"]) if en else "", lead(p["md"]),
        f'<a href="{BASE}">{T["zh"]["series"]}</a><span>{T["zh"]["no"].format(no)}</span>{time(p["date"])}'
        + ("<span>（内含 AI 生成的英文版）</span>" if en else ""))))

blog = []
for slug, (date, en, tweet) in sorted(BLOG.items(), key=lambda x: x[1][0], reverse=True):
    title, md = (ROOT / "blog/posts" / f"{slug}.md").read_text(encoding="utf-8").strip().split("\n", 1)
    url = f"/blog/{slug}/"
    page(url, "zh", title, lead(md), f"""<main class="post plain">
<header>{top("/blog/", "杂谈", "zh", "杂谈")}
<h1>{title}</h1>
<p class="sub" lang="en">{en}</p>
<p class="meta">{time(date)}<a href="{tweet}">原推文</a></p></header>
<article>
{body(md)}
<img src="cover.jpg" alt="{en}" loading="lazy">
</article>
<nav><a href="/blog/">全部杂谈</a></nav>
</main>""", "read", now="/blog/", head=f'<meta property="og:image" content="{ORIGIN}{url}cover.jpg">\n', **KW)
    blog.append(entry(url, title, small(en), lead(md), time(date)))
    feed.append((date, entry(url, title, small(en), lead(md), f'<a href="/blog/">杂谈</a>{time(date)}')))

board("/blog/", "zh", "杂谈", "连载之外的长推文", "\n".join(blog), intro="连载之外的长推文", **KW)
board("/", "zh", "Seymour", "Seymour 的文章", "\n".join(e for _, e in sorted(feed, key=lambda x: x[0], reverse=True)), **KW)
