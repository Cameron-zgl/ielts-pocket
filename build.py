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

def render(raw):
    html = md.render(raw)
    for tag in ("details", "summary"):
        for prefix in ("", "/"):
            html = html.replace(f"&lt;{prefix}{tag}&gt;", f"<{prefix}{tag}>")
    return html.replace("<p><details>", "<details>").replace("</summary></p>", "</summary>").replace("<p></details></p>", "</details>").replace("&lt;br&gt;", "<br>")


for name, key in ids.items():
    text = (source / name).read_text(encoding="utf-8-sig").strip()
    title, body = text.split("\n", 1)
    title = title.removeprefix("# ").split("｜")[-1]
    def link(match):
        target = posixpath.normpath(posixpath.join(posixpath.dirname(name), match[1]))
        return "](#" + ids[target] + ")"
    body = re.sub(r"\]\(([^)]+\.md)\)", link, body)
    docs[key] = [title, render(body)]
    for part in re.split(r"^## Card ", body, flags=re.M)[1:]:
        heading, content = part.split("\n", 1)
        cards = re.findall(r"^- `([^`]+)` (.+)$", content.split("### 观点链")[0], re.M)
        if len(cards) != 6:
            raise ValueError(heading)
        topics.append([heading.split(" — ")[-1], cards, render(content.partition("### 观点链")[2])])
for index, (day, title, question, cue, skill, task, example) in enumerate(
    json.loads((root / "weekdays.json").read_text(encoding="utf-8")), start=2
):
    cards = topics[index][1] + (topics[29][1][:2] if day == 39 else [])
    vocab = "\n".join(f"- **{english}** — {chinese}" for english, chinese in cards)
    guide = "#guide03" if day in (23, 24, 32, 38) else "#plan05"
    docs[f"day{day:02d}"] = [f"Day {day}：{title}", render(f"""
## 1. 话题积累｜10 分钟

先读搭配，再遮住英文回忆 3 个。用其中两个回答今天的口语题，不强行塞词。

{vocab}

[打开本话题翻面词卡](#card-{index}-0)

## 2. 口语｜12 分钟

先看[口语体系 · Part 3](#plan06)第 5 节（2 分钟）。用「观点 → 原因 → 例子」，有必要再补条件。

> {question}

**练习提示：** {cue}

只写三个关键词，录一遍再回听。以 45–60 秒为练习目标，不是考试时限；重录时只改一个问题。

## 3. 写作｜15 分钟

**今天要看的[写作技巧]({guide})：** {skill}

{task}

先花 3 分钟看技巧，8 分钟独立写，再用 4 分钟对照。今天不写全文。

<details>
<summary>写完再看：参考思路</summary>

{example}

</details>

## 4. 复盘｜8 分钟

不看原文复述 3 个搭配（3 分钟）；挑一句最含糊的话改得更具体（3 分钟）；在[复盘表](#plan08)留下一句写作或口语提醒（2 分钟）。

**只有 20 分钟：** 5 分钟词卡，7 分钟做口语题并回听，8 分钟做写作微任务。
"""), 45]

long_days = (root / "long-days.md").read_text(encoding="utf-8")
for section in re.split(r"^# ", long_days, flags=re.M)[1:]:
    title, body = section.split("\n", 1)
    day = int(re.match(r"Day (\d+)：", title)[1])
    key = f"day{day:02d}"
    if key in docs:
        raise ValueError(f"Duplicate lesson: {key}")
    minutes = sum(int(n) for n in re.findall(r"^## .+｜(\d+) 分钟", body, re.M))
    docs[key] = [title, render(body), minutes]

days = {key for key in docs if key.startswith("day")}
if days != {f"day{day:02d}" for day in range(1, 41)} or len(topics) != 30:
    raise ValueError("Expected 40 daily lessons and 30 topics")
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
