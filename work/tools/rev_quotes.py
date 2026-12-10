"""Working master of the author's file: replace each quoted 原批 with the verified 1947 text (simplified reading
form), and point 出处 / 四柱 at the print. usage: python rev_quotes.py AUTHOR.md STAGE_DIR OUT.md"""
import csv, glob, json, os, re, sys
sys.path.insert(0, "/home/user/worlds-patterns.github.io/hooks")
from t2s import t2s
src, stage, out = sys.argv[1:4]
m = json.load(open(os.path.join(stage, "map.json"), encoding="utf-8"))
C = {}
for f in glob.glob(os.path.join(stage, "[0-9][0-9]-*.md")):
    for b in re.finditer(r"^::: 命例 (\S+)\n(.*?)\n---\n(.*?)\n:::[ \t]*$", open(f, encoding="utf-8").read(), re.M | re.S):
        h = dict(re.findall(r"^(\S+?):[ \t]*(.*)$", b.group(2), re.M))
        C[b.group(1)] = (h, b.group(3))
JK = [r for r in csv.reader(open("dts/jiaokan.tsv", encoding="utf-8"), delimiter="\t") if len(r) >= 5 and r[0].isdigit()]
text = open(src, encoding="utf-8").read()
parts = re.split(r"(?m)^(?=## 【编号)", text)
stats = dict(quotes=0, notes=0, pillars=0, pages=0, kept=0)
res = []
for p in parts:
    mm = re.match(r"## 【编号\s*(\d\d)-(\d\d)】", p)
    cid = mm and f"DTS·{mm.group(1)}·{mm.group(2)}"
    if not mm or cid not in C or m["charts"][cid].get("author") != f"{mm.group(1)}-{mm.group(2)}":
        res.append(p); stats["kept"] += bool(mm); continue
    h, body = C[cid]
    body = re.sub(r"<!--.*?-->", "", body); body = re.sub(r"\{[^}]*\}", "", body)
    paras = [t2s(x.strip()) for x in body.split("\n") if x.strip()]
    notes = []
    for r in JK:
        if int(r[0]) == int(mm.group(1)) and r[2] and re.sub(r"<!--.*?-->", "", C[cid][1]).find(r[2]) >= 0 and r[3] not in ("—", ""):
            notes.append(f"底本「{t2s(r[2])}」，疑当作「{t2s(r[3])}」")
    q = re.search(r"(原批\*\*[:：][^\n]*\n)((?:[ \t]*>.*\n?)+)", p)
    if q:
        stats["notes"] += len(re.findall(r"版本校勘", q.group(2)))
        new = "".join(f"  > {x}\n  >\n" for x in paras)[:-4]
        if notes: new += "  > *（校：" + "；".join(notes) + "。详见本篇校勘记。）*\n"
        p = p[:q.start(2)] + new + p[q.end(2):]; stats["quotes"] += 1
    def pil(mx):
        stats["pillars"] += mx.group(2).replace(" ", "") != h["四柱"].replace(" ", "")
        return mx.group(1) + "`" + h["四柱"] + "`"
    p = re.sub(r"(- \*\*四柱八字\*\*[:：]\s*)`([^`]*)`", pil, p, count=1)
    pg = "底本" + h["页"].replace(" ", "·")
    p, k = re.subn(r"(- \*\*原书出处\*\*[:：][^\n]*?)PDF 第 [\d–\-—、 ]+页", lambda mx: mx.group(1) + pg, p, count=1)
    stats["pages"] += k
    res.append(p)
open(out, "w", encoding="utf-8").write("".join(res))
print(stats)
