"""Turn the author's case-review file into one page per case (the author's words are not changed).

usage: python build_reviews.py AUTHOR.md MAP.json OUT_DIR [--only 04,05,...]
For each `## 【编号 CC-NN】title` case: the six numbered sections are copied verbatim into a
`类型: 复盘` note attached to chart DTS·CC·NN. The header lines that quote the book (出处 / 四柱 /
原批) are replaced on the page by the chart card rendered from the verified transcription;
the author's 核定大运 line is kept as the note's lead. 延伸思辨札记 are not included.
"""
import json, os, re, sys

SECS = ["原批判断逻辑", "八字原局核心做功方式", "功用神判断", "各步大运喜忌判断", "总体八字评价", "特别标出"]
HEAD = re.compile(r"^\*\*([1-6])\.\s*(" + "|".join(SECS) + r")\s*[:：]?\s*\*\*\s*[:：]?\s*$", re.M)
DATE = "2026-12-10"


def cases(text):
    parts = re.split(r"^## (.*)$", text, flags=re.M)
    for i in range(1, len(parts), 2):
        m = re.match(r"【编号 (\d\d)-(\d\d)】\s*(.*)$", parts[i].strip())
        if m:
            yield m.group(1), m.group(2), m.group(3).strip(), parts[i + 1]


def six(body):
    """-> (review title line, 核定大运 line, text of the six sections) or None."""
    heads = list(HEAD.finditer(body))
    if [h.group(2) for h in heads[:6]] != SECS:
        return None
    start = heads[0].start()
    tail = body[heads[5].end():]
    stop = len(tail)
    for pat in (r"^\*\*【延伸思辨札记", r"^---\s*$", r"^#{1,4} ", r"^\*\(注："):
        m = re.search(pat, tail, flags=re.M)
        if m:
            stop = min(stop, m.start())
    text = body[start:heads[5].end()] + tail[:stop]
    text = HEAD.sub(lambda m: f"{m.group(1)}. {m.group(2)}：", text).strip()
    t = re.search(r"^### (滴天髓经典案例复盘录[:：].*)$", body, flags=re.M)
    luck = re.search(r"^- \*\*核定大运\*\*(.*)$", body, flags=re.M)
    return (t.group(1).strip() if t else ""), (luck.group(1).strip() if luck else ""), text


def main():
    src, map_path, out = sys.argv[1:4]
    only = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None
    charts = json.load(open(map_path, encoding="utf-8"))["charts"]
    slug = json.load(open(map_path, encoding="utf-8"))["pages"]
    hold = json.load(open(map_path, encoding="utf-8")).get("hold", {})
    os.makedirs(out, exist_ok=True)
    done, skipped = [], []
    for cc, nn, title, body in cases(open(src, encoding="utf-8").read()):
        if only and cc not in only:
            continue
        cid = f"DTS·{cc}·{nn}"
        if cid not in charts or charts[cid].get("author") != f"{cc}-{nn}":
            skipped.append((cid, "底本中未找到对应命例")); continue
        if f"{cc}-{nn}" in hold:
            skipped.append((cid, hold[f"{cc}-{nn}"])); continue
        got = six(body)
        if not got:
            skipped.append((cid, "六段不全")); continue
        rtitle, luck, text = got
        if ":::" in text:
            skipped.append((cid, "正文含 ::: 行")); continue
        lead = f"核定大运{luck}\n\n" if luck else ""
        page = (f"---\ntitle: {cc}-{nn} {re.sub(r'（.*', '', title)}\n---\n\n# {title}\n\n"
                f"命例 `{cid}` · 出自《滴天髓阐微》[{charts[cid]['chapter_s']}](../tongshen/{slug[cc]}.md#{'dts-' + cc + '-' + nn})\n\n"
                f"<!-- 命例卡:{cid} -->\n\n"
                f"::: 注 {cid}·r\n类型: 复盘\n日期: {DATE}\n命例: {cid}\n题: {rtitle}\n---\n{lead}{text}\n:::\n")
        open(os.path.join(out, f"{cc}-{nn}.md"), "w", encoding="utf-8").write(page)
        done.append(cid)
    print(f"写出 {len(done)} 篇；暂缓 {len(skipped)} 篇")
    for cid, why in skipped:
        print("  暂缓", cid, why)


main()
