"""Assemble the 滴天髓闡微 batch transcriptions into chapter pages.

usage: python build_dts.py BATCH_DIR RECORDS.json OUT_DIR
Reads out-AAA-BBB.md in page order, joins text that runs across batch and page breaks,
splits at `## ` chapter headings, and numbers each chart: charts the author has reviewed take
the author's number (matched by four pillars); the rest are numbered after them per chapter.
Prints a report; writes one Markdown file per chapter plus map.json.
"""
import glob, json, os, re, sys

sys.path.insert(0, "/home/user/worlds-patterns.github.io/hooks")
from t2s import t2s  # noqa: E402

CHAPTERS = [  # (printed heading, slug)  — order = chapter number
    ("天道", "tiandao"), ("地道", "didao"), ("人道", "rendao"), ("知命", "zhiming"), ("理氣", "liqi"),
    ("配合", "peihe"), ("天干", "tiangan"), ("地支", "dizhi"), ("干支總論", "ganzhi-zonglun"),
    ("形象", "xingxiang"), ("方局", "fangju"), ("八格", "bage"), ("體用", "tiyong"), ("精神", "jingshen"),
    ("月令", "yueling"), ("生時", "shengshi"), ("衰旺", "shuaiwang"), ("中和", "zhonghe"),
    ("源流", "yuanliu"), ("通關", "tongguan"), ("官殺", "guansha"), ("傷官", "shangguan"),
    ("清氣", "qingqi"), ("濁氣", "zhuoqi"), ("眞神", "zhenshen"), ("假神", "jiashen"),
    ("剛柔", "gangrou"), ("順逆", "shunni"), ("寒暖", "hannuan"), ("燥溼", "zaoshi"),
    ("隱顯", "yinxian"), ("衆寡", "zhonggua"), ("震兌", "zhendui"), ("坎離", "kanli"),
]
# The author's file gives this chart with a different day pillar; the print is the authority.
# value: (author's number, note shown in the report)
OVERRIDE = {"戊申 戊午 戊子 戊午": ("09-09", "作者文件作 戊申 戊午 戊戌 戊午；底本（卷一·五〇）日柱作戊子"),
            "癸酉 甲子 戊子 壬子": ("17-12", "作者文件作 癸酉 甲子 戊子 戊午；底本（卷二·四二）时柱作壬子")}
NUM = {h: i + 1 for i, (h, _) in enumerate(CHAPTERS)}
SLUG = {h: s for h, s in CHAPTERS}
# 六親論: numbered on from 35 in printed order; slugs by name
LIUQIN = {"夫妻": "fuqi", "子女": "zinv", "父母": "fumu", "兄弟": "xiongdi", "何知章": "hezhi", "女命章": "nvming",
          "小兒": "xiaoer", "才德": "caide", "奮鬱": "fenyu", "恩怨": "enyuan", "閑神": "xianshen", "從象": "congxiang",
          "化象": "huaxiang", "假從": "jiacong", "假化": "jiahua", "順局": "shunju", "反局": "fanju", "戰局": "zhanju",
          "合局": "heju", "君象": "junxiang", "臣象": "chenxiang", "母象": "muxiang", "子象": "zixiang",
          "性情": "xingqing", "疾病": "jibing", "出身": "chushen", "地位": "diwei", "歲運": "suiyun", "貞元": "zhenyuan"}
PART = {h: "tongshen" for h, _ in CHAPTERS}
JUANDUAN = re.compile(r"(誠意伯[祕秘]授天官五星[玄元][澈徹]通旨)\n+(滴天髓闡微)\n+(任鐵樵增注　李雨田校訂)")
GZ = r"[甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥]"
PM = r"<!-- p:[^>]*? -->"


def load(batch_dir):
    parts = []
    for f in sorted(glob.glob(os.path.join(batch_dir, "out-*.md"))):
        t = open(f, encoding="utf-8").read().strip("\n")
        parts.append((os.path.basename(f), t))
    text = ""
    for name, t in parts:
        cont = "<!-- 承上页 -->" in t[:200]
        t = t.replace("<!-- 承上页 -->", "", 1) if cont else t
        if text.rstrip().endswith("<!-- 续下页 -->"):
            text = text.rstrip()[: -len("<!-- 续下页 -->")].rstrip()
            if not cont:
                print(f"! {name}: 上一批标了续下页，本批没有承上页")
            # join: previous paragraph + page marker + continuation paragraph
            t = re.sub(r"^\s*(" + PM + r")\s*", r"\1", t)
            text += t
        else:
            if cont:
                print(f"! {name}: 标了承上页，但上一批没有续下页")
            text += ("\n\n" if text else "") + t
        text += "\n"
    return text


HEADER = re.compile(r"(^::: *命例[^\n]*\n.*?\n---[ \t]*\n)", re.M | re.S)


def tidy(text):
    text = re.sub(r"[ \t]+$", "", text, flags=re.M)
    out = []
    for i, seg in enumerate(HEADER.split(text)):
        if i % 2:                         # chart header: leave as is
            out.append(seg); continue
        # a 疑 comment sitting between a paragraph's lines: move it after the paragraph
        seg = re.sub(r"^(<!-- (?:疑|已核)[^>]*-->)\n((?=[^\n<:#])(?:(?!\n\n).)+)", lambda m: m.group(2) + "\n" + m.group(1), seg, flags=re.M | re.S)
        # page marker on its own line inside a paragraph -> inline (no line break inside CJK text)
        seg = re.sub(r"(?<=[^\n>])\n(" + PM + r")\n(?=[^\n<:#])", r"\1", seg)
        seg = re.sub(r"(?<=[^\n>])\n(" + PM + r")(?=[^\n])", r"\1", seg)
        seg = re.sub(r"(" + PM + r")\n(?=[^\n<:#])", r"\1", seg)
        # remaining line breaks inside a paragraph of running text -> join
        seg = re.sub(r"(?<=[^\n>:\-])\n(?=[^\n<:#\-])", "", seg)
        out.append(seg)
    return re.sub(r"\n{3,}", "\n\n", "".join(out))


def split_chapters(text):
    """-> front, [(heading, body, first_page, last_page)]; 方局（上）/（下） fold into 方局."""
    out, cur, buf, front, part = [], None, [], [], "tongshen"

    def close():
        nonlocal buf
        carry = []
        while buf and (not buf[-1].strip() or re.fullmatch(PM, buf[-1].strip())
                       or buf[-1].startswith("〔卷端題") or buf[-1].strip() == "{ .src-line }"):
            line = buf.pop()
            if line.strip():
                carry.insert(0, line)
        return "\n".join(buf).strip(), carry

    for line in text.split("\n"):
        m = re.match(r"^## +(.*?)\s*$", line)
        if re.match(r"^# ", line):
            part = "liuqin" if "六親" in line else "tongshen"
            continue                      # part heading (通神論 / 六親論) is carried by the nav
        if m:
            name = m.group(1)
            base = re.sub(r"[（(].*?[）)]", "", name)
            if base == cur:               # 方局（下） continues 方局
                buf += ["", f"## {name}", ""]
                continue
            body, carry = close()
            if cur is None:
                front = body + "\n" + "\n".join(carry)
                carry = []
            else:
                out.append([cur, body])
            cur, buf = base, carry + [""]
            if part == "liuqin" and base not in NUM:
                NUM[base] = max(NUM.values()) + 1
                SLUG[base] = LIUQIN.get(base, f"lq{NUM[base]}")
                if base not in LIUQIN:
                    print(f"! 六親論未登记的章名：{base}")
            PART.setdefault(base, part)
            if base != name:
                buf += [f"## {name}", ""]
            continue
        buf.append(line)
    if cur:
        out.append([cur, close()[0]])
    fm = re.findall(r"<!-- p:(.*?) -->", front if isinstance(front, str) else "")
    page, res = (fm[-1] if fm else None), []
    for head, body in out:
        marks = re.findall(r"<!-- p:(.*?) -->", body)
        starts_with_mark = re.match(r"\s*(?:## [^\n]*\s*)?<!-- p:", body) is not None
        first = marks[0] if (starts_with_mark or page is None) and marks else page
        last = marks[-1] if marks else page
        res.append((head, body, first, last))
        page = last
    return front, res


JIAOKAN = []


def main():
    jk_path = os.path.join(sys.argv[1], "jiaokan.tsv")
    if os.path.exists(jk_path):
        for line in open(jk_path, encoding="utf-8"):
            if line.strip() and not line.startswith("#"):
                JIAOKAN.append((line.rstrip("\n").split("\t") + [""] * 5)[:5])
    batch_dir, rec_path, out_dir = sys.argv[1:4]
    recs = [r for r in json.load(open(rec_path, encoding="utf-8")) if r["type"] == "case"]
    by_no = {r["no"]: r for r in recs}
    by_p = {}
    for r in recs:
        by_p.setdefault(r["p"], []).append(r)
    text = tidy(load(batch_dir)).replace("淸", "清").replace("靑", "青").replace("尅", "剋").replace("熖", "焰")   # 底本只有一种字模（克+刂），各批录入写法不一
    text = JUANDUAN.sub(lambda m: "〔卷端題：" + "　".join(m.groups()) + "〕\n{ .src-line }", text)
    front, chapters = split_chapters(text)
    os.makedirs(out_dir, exist_ok=True)
    mapping, used, report, pages, hold, doubts, index = {}, set(), [], {}, {}, [], []
    for head, body, first, last in chapters:
        if head not in NUM:
            print(f"! 未登记的章名：{head}"); continue
        cc = f"{NUM[head]:02d}"
        pages[cc] = f"{cc}-{SLUG[head]}"
        blocks = list(re.finditer(r"^::: *命例 (\S+)[ \t]*\n(.*?)\n---[ \t]*\n", body, flags=re.M | re.S))
        ids = []
        for b in blocks:
            p = " ".join(re.findall(GZ, re.search(r"^四柱:(.*)$", b.group(2), re.M).group(1)))
            if p in OVERRIDE:
                r = by_no[OVERRIDE[p][0]]
                pass  # 2026-12: 作者已按底本改定四柱，不再暂缓
            else:
                cand = [r for r in by_p.get(p, []) if r["no"] not in used]
                same = [r for r in cand if r["no"].startswith(cc + "-")]
                r = (same or cand or [None])[0]
            if r:
                used.add(r["no"])
            ids.append((p, r))
        want = sorted(r["no"] for r in recs if r["no"].startswith(cc + "-"))
        reserved = {int(n.split("-")[1]) for n in want}
        top, lastn, new = max(reserved | {0}), 0, []
        for (p, r) in ids:
            if r and r["no"].startswith(cc + "-"):
                n = int(r["no"].split("-")[1])
            elif r:                                   # reviewed under another chapter's number
                n = None
            else:
                n = lastn + 1
                if n in reserved or any(x == n for x, _ in new if isinstance(x, int)):
                    top += 1
                    n = top
            if n is not None:
                lastn = n
            cid = f"DTS·{cc}·{n:02d}" if n is not None else "DTS·" + r["no"].replace("-", "·")
            new.append((n, cid))
            mapping[cid] = {"pillars": p, "chapter": head, "chapter_s": t2s(head), "author": r["no"] if r else None}
        it = iter(c for _, c in new)
        body = re.sub(r"^::: *命例 \S+[ \t]*$", lambda m: "::: 命例 " + next(it), body, flags=re.M)
        missing = [n for n in want if n not in used]
        got = [mapping[c]["author"] for _, c in new if mapping[c]["author"]]
        extra = [c for _, c in new if not mapping[c]["author"]]
        report.append(f"{cc} {head}（{first}—{last}）: 书中 {len(new)} 造；作者复盘 {len(want)} 篇，对上 {len(want) - len(missing)}"
                      + (f"；未对上 {missing}" if missing else "")
                      + ("" if got == sorted(got) else "；顺序与作者编号不一致")
                      + (f"；作者未复盘 {extra}" if extra else ""))
        # 疑 comments -> list for the collation notes; removed from the page
        pg = first
        for tok in re.split(r"(<!--.*?-->)", body):
            m = re.match(r"<!-- p:(.*?) -->", tok)
            if m:
                pg = m.group(1)
            elif tok.startswith(("<!-- 疑", "<!-- 本页", "<!-- 盘面", "<!-- 已核")):
                doubts.append((cc, head, pg, tok[4:-3].strip()))
        body = re.sub(r"\n?<!-- (?:疑|本页|已核|底本|上一)[^>]*-->", "", body)
        body = re.sub(r"\n{3,}", "\n\n", body)
        jk = [r for r in JIAOKAN if r[0] == cc]
        if jk:
            body += ("\n\n## 校勘记\n\n底本如此，照录未改；右栏是可能的本字，供参考。\n\n| 底本页 | 底本作 | 疑当作 | 说明 |\n|---|---|---|---|\n"
                     + "\n".join(f"| {r[1]} | {r[2]} | {r[3]} | {r[4]} |" for r in jk))
        src = (f"底本：《滴天髓阐微》1947 年上海大东书局本，{first}" + (f" 至 {last}" if last != first else "")
               + "。文字与句读照录底本；小字方框为底本页码。")
        open(os.path.join(out_dir, f"{cc}-{SLUG[head]}.md"), "w", encoding="utf-8").write(
            f"---\ntitle: {t2s(head)}\n底本: 繁体\n---\n\n# {head}\n\n{src}\n{{ .src-line }}\n\n{body}\n")
        index.append((cc, head, first, last, len(new), len(want) - len(missing)))
    json.dump({"front": front, "charts": mapping, "pages": pages, "hold": hold, "doubts": doubts, "index": index,
               "parts": {f"{NUM[h]:02d}": PART[h] for h in PART if h in NUM}},
              open(os.path.join(out_dir, "map.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\n".join(report))
    print("总计：", len(mapping), "造；作者复盘对上", len(used), "/", len(recs), "；暂缓", hold)


main()
