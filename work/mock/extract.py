import re, json, glob, os, html
SITE = "/home/user/worlds-patterns.github.io"
idx = open(f"{SITE}/docs/ditiansui/fupan/index.md", encoding="utf-8").read()
rows, chap = [], None
for line in idx.split("\n"):
    h = re.match(r"## (\S+) \{ #(\d\d) \}", line)
    r = re.match(r"\| \[`(DTS·(\d\d)·(\d\d))`\]\(([^)]+)\) \| \[(.*)\]\([^)]+\) \| (.*) \|$", line)
    if h: chap = h.group(1)
    elif r:
        cid, t, pillars = r.group(1), r.group(5), r.group(6).split()
        m = re.match(r"(.)(.)(..)(坤|女)?造（(.*)）$", t)
        if not m: print("??", t); continue
        stem, phase, season, female, rest = m.groups()
        parts = [x.strip() for x in rest.split("·")]
        page = open(f"{SITE}/site/ditiansui/fupan/{r.group(2)}-{r.group(3)}/index.html", encoding="utf-8").read()
        secs = re.findall(r'<div class="rv-sec[^"]*"[^>]*>\s*<div class="rv-h"><span>(\d)</span>([^<]*)</div>(.*?)</div>\s*(?=<div class="rv-sec|<div class="anno-foot)', page, flags=re.S)
        d = {k: v.strip() for k, _, v in secs}
        rows.append(dict(id=cid, f=f"{r.group(2)}-{r.group(3)}", chap=chap, stem=stem, phase=phase, season=season,
                         sex="坤" if female else "乾", a=parts[0], b=" · ".join(parts[1:]), p=pillars, s5=d.get("5", ""), s6=d.get("6", "")))
print(len(rows), sum(1 for r in rows if r["s5"]), sum(1 for r in rows if r["s6"]))
print(json.dumps(rows[0], ensure_ascii=False)[:1500])
json.dump(rows, open("data.json", "w", encoding="utf-8"), ensure_ascii=False)
print(os.path.getsize("data.json"))
from collections import Counter
print(Counter(r["season"] for r in rows)); print(Counter(r["chap"] for r in rows))
