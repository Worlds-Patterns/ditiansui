"""Add the 补编 (supplementary) case reviews to the site, one page per case, text unchanged.

usage: python build_reviews_supp.py SUPP.md MAP.json SITE_DIR

SUPP.md is the 「新补写六段式复盘 · 先行审阅本」 file: cases headed
`## 命例 CC-NN · title 〔🔍 补编复盘〕`. A case is added only if the site has no review page for it yet
(the author's own 144 are never touched). Checks before writing: the chart exists in the transcription
map, the 四柱 line equals the verified pillars, the six sections are complete. Pages carry `来源: 补编`
so the site labels them 补编复盘, apart from the author's reviews. Then the 按章目录 of the review index
is rebuilt for every chapter that has review pages, marking 补编 ones.
"""
import json, os, re, sys, glob

SECS = ["原批判断逻辑", "八字原局核心做功方式", "功用神判断", "各步大运喜忌判断", "总体八字评价", "特别标出"]
HEAD = re.compile(r"^\*\*([1-6])\.\s*(" + "|".join(SECS) + r")\s*[:：]?\s*\*\*\s*[:：]?\s*$", re.M)
DATE = "2026-12-10"


def cases(text):
    parts = re.split(r"^## (.*)$", text, flags=re.M)
    for i in range(1, len(parts), 2):
        m = re.match(r"命例 (\d\d)-(\d\d)\s*·\s*(.*?)\s*〔🔍 补编复盘〕\s*$", parts[i].strip())
        if m:
            yield m.group(1), m.group(2), m.group(3).strip(), parts[i + 1]


def six(body):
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
    src, map_path, site = sys.argv[1:4]
    m = json.load(open(map_path, encoding="utf-8"))
    charts, pages, parts = m["charts"], m["pages"], m.get("parts", {})
    fp = os.path.join(site, "docs/ditiansui/fupan")
    sys.path.insert(0, os.path.join(site, "hooks"))
    from t2s import t2s
    done, skipped = [], []
    # 补写稿里多出一例「（新增）」的民国重排本命例（04-03），之后两例编号比底本大 1；按四柱对回底本编号。
    RENUM = {"04-04": "04-03", "04-05": "04-04"}
    # 底本有异文、补写稿用了校勘后的字：同一命例，照收（见该篇校勘记）。
    VARIANT = {"DTS·27·04": "辛酉 己酉"}
    for cc, nn, title, body in cases(open(src, encoding="utf-8").read()):
        cc, nn = RENUM.get(f"{cc}-{nn}", f"{cc}-{nn}").split("-")
        cid = f"DTS·{cc}·{nn}"
        out = os.path.join(fp, f"{cc}-{nn}.md")
        if os.path.exists(out):
            skipped.append((cid, "网站已有复盘页，不覆盖")); continue
        if cid not in charts:
            skipped.append((cid, "底本中没有这个编号")); continue
        p = re.search(r"^- \*\*四柱（(乾|坤)造）\*\*[:：]\s*`([^`]*)`", body, flags=re.M)
        got_p = p.group(2) if p else ""
        if cid in VARIANT:
            got_p = got_p.replace(*VARIANT[cid].split())
        if not p or got_p.split() != charts[cid]["pillars"].split():
            skipped.append((cid, f"四柱与底本不符：{p.group(2) if p else '缺'} ≠ {charts[cid]['pillars']}")); continue
        got = six(body)
        if not got:
            skipped.append((cid, "六段不全")); continue
        rtitle, luck, text = got
        if ":::" in text:
            skipped.append((cid, "正文含 ::: 行")); continue
        if p.group(1) == "坤" and "坤造" not in title:
            title = re.sub(r"造(（|$)", r"坤造\1", title, count=1)
        part = parts.get(cc, "tongshen")
        lead = f"核定大运{luck}\n\n" if luck else ""
        page = (f"---\ntitle: {cc}-{nn} {re.sub(r'（.*', '', title)}\n---\n\n# {title}\n\n"
                f"命例 `{cid}` · 出自《滴天髓阐微》[{t2s(charts[cid]['chapter_s'])}](../{part}/{pages[cc]}.md#dts-{cc}-{nn})\n\n"
                f"!!! note \"补编复盘 · 先行审阅本\"\n    这一篇不是作者本人的复盘，是按作者复盘的六段格式补写的，尚待作者审定。\n\n"
                f"<!-- 命例卡:{cid} -->\n\n"
                f"::: 注 {cid}·r\n类型: 复盘\n来源: 补编\n日期: {DATE}\n命例: {cid}\n题: {rtitle}\n---\n{lead}{text}\n:::\n")
        open(out, "w", encoding="utf-8").write(page)
        done.append(cid)
    print(f"写出 {len(done)} 篇；跳过 {len(skipped)} 篇")
    for cid, why in skipped:
        print("  跳过", cid, why)

    # ---- 按章目录：所有有复盘页的篇章
    idx = {r[0]: r for r in m["index"]}
    ip = os.path.join(fp, "index.md")
    s = open(ip, encoding="utf-8").read()
    head = s[:s.index("## 按章目录")]
    lines = ["## 按章目录", "", "标 🔍 的是补编复盘（先行审阅本，尚待作者审定），其余是作者本人的复盘。", ""]
    for cc in sorted({os.path.basename(f)[:2] for f in glob.glob(os.path.join(fp, "[0-9][0-9]-[0-9][0-9].md"))}):
        files = sorted(glob.glob(os.path.join(fp, f"{cc}-[0-9][0-9].md")))
        part = "通神论" if parts.get(cc, "tongshen") == "tongshen" else "六亲论"
        lines += [f"### {part} · {t2s(idx[cc][1])} {{ #{cc} }}", "", "| 编号 | 命例 | 四柱 |", "|---|---|---|"]
        for f in files:
            t = open(f, encoding="utf-8").read()
            title = re.search(r"^# (.*)$", t, re.M).group(1)
            no = os.path.basename(f)[:-3]
            cid = "DTS·" + no.replace("-", "·")
            mark = " 🔍" if "\n来源: 补编\n" in t else ""
            lines.append(f"| [`{cid}`]({no}.md){mark} | [{title}]({no}.md) | {charts[cid]['pillars']} |")
        lines.append("")
    open(ip, "w", encoding="utf-8").write(head + "\n".join(lines))


main()
