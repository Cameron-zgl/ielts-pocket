"""Build the public reading bundle from explicitly selected Markdown documents."""
import json
import posixpath
import re
import sys
from hashlib import sha256
from pathlib import Path

from markdown_it import MarkdownIt
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parent
source = Path(sys.argv[1]).resolve()
md = MarkdownIt("commonmark", {"html": False}).enable("table")
docs, topics = {}, []
files = sorted(source.glob("[0-9][0-9]_*.md")) + sorted(source.glob("40_day_band7/[0-9][0-9]_*.md")) + sorted(source.glob("今日学习资料_Day[0-9][0-9]_*.md"))
ids = {}
for path in files:
    name = path.relative_to(source).as_posix()
    key = ("plan" if "/" in name else "guide") + path.name[:2]
    if day := re.match(r"今日学习资料_Day(\d+)", name):
        key = "day" + day[1]
    if key in ids.values():
        raise ValueError(f"Duplicate id: {key}")
    ids[name] = key

for name, key in ids.items():
    text = (source / name).read_text(encoding="utf-8-sig").strip()
    title, body = text.split("\n", 1)
    title = title.removeprefix("# ").split("｜")[-1]
    def link(match):
        target = posixpath.normpath(posixpath.join(posixpath.dirname(name), match[1]))
        return "](#" + ids[target] + ")"
    body = re.sub(r"\]\(([^)]+\.md)\)", link, body)
    def render(raw):
        html = md.render(raw)
        for tag in ("details", "summary"):
            for prefix in ("", "/"):
                html = html.replace(f"&lt;{prefix}{tag}&gt;", f"<{prefix}{tag}>")
        return html.replace("<p><details>", "<details>").replace("</summary></p>", "</summary>").replace("<p></details></p>", "</details>").replace("&lt;br&gt;", "<br>")
    docs[key] = [title, render(body)]
    for part in re.split(r"^## Card ", body, flags=re.M)[1:]:
        heading, content = part.split("\n", 1)
        cards = re.findall(r"^- `([^`]+)` (.+)$", content.split("### 观点链")[0], re.M)
        if len(cards) != 6:
            raise ValueError(heading)
        topics.append([heading.split(" — ")[-1], cards, render(content.partition("### 观点链")[2])])
if not topics or "day01" not in docs:
    raise ValueError("Missing learning materials")
bundle = json.dumps([docs, topics], ensure_ascii=False)
(root / "library.js").write_text("const [docs, topics] = " + bundle + ";\n", encoding="utf-8")
icon = Image.new("RGB", (512,512), "#084c43")
pen = ImageDraw.Draw(icon)
for x in (96,269):
    pen.rounded_rectangle((x,145,x+147,380), 20, "#f9f6e8")
pen.polygon([(307,145),(371,145),(371,263),(339,235),(307,263)], "#ef884e")
for size in (180,192,512):
    icon.resize((size,size),Image.Resampling.LANCZOS).save(root / f"{size}.png")
worker = root / "sw.js"
digest = sha256()
for item in ("index.html","app.js","style.css","library.js","app.webmanifest","180.png","192.png","512.png"):
    digest.update((root / item).read_bytes())
worker.write_text(re.sub(r"ielts-pocket-[a-f0-9]+", "ielts-pocket-" + digest.hexdigest()[:12], worker.read_text(encoding="utf-8")), encoding="utf-8")
print(len(docs), "documents,", len(topics), "topics")
