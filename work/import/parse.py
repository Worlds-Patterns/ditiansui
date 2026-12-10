"""Parse the author's 145-case file into structured records (no text is changed)."""
import json, re, sys
sys.path.insert(0, "/home/user/worlds-patterns.github.io/formal")
import charts as C
A = C.A
SRC = "/root/.claude/uploads/ad8cf66a-68ca-5191-a659-a99ae892425a/c0c8b503-______145__________.md"
SECS = ["原批判断逻辑", "八字原局核心做功方式", "功用神判断", "各步大运喜忌判断", "总体八字评价", "特别标出"]

text = open(SRC, encoding="utf-8").read()
parts = re.split(r"^(## .*)$", text, flags=re.M)
records, chapter = [], None
for i in range(1, len(parts), 2):
    head, body = parts[i][3:].strip(), parts[i + 1]
    m = re.match(r"【编号\s*([0-9]+)-([0-9]+)】\s*(.*)", head)
    if not m:
        if re.match(r"(通神论|六亲论)", head):
            chapter = head
        records.append({"type": "section", "head": head, "chapter": chapter, "len": len(body)})
        continue
    rec = {"type": "case", "no": f"{m.group(1)}-{m.group(2)}", "title": m.group(3), "chapter": chapter}
    for key, pat in (("source", r"\*\*原书出处\*\*[:：]\s*(.*)"), ("pillars", r"\*\*四柱八字\*\*[:：]\s*(.*)"),
                     ("luck", r"\*\*核定大运\*\*(.*)")):
        mm = re.search(pat, body)
        rec[key] = mm.group(1).strip() if mm else ""
    rec["p"] = " ".join(A.GAN[s] + A.ZHI[b] for s, b in A._pillars(rec["pillars"]))
    lk = re.sub(r"^[（(][^）)]*[）)]", "", rec["luck"].lstrip("：: "))
    rec["l"] = " ".join(A.GAN[s] + A.ZHI[b] for s, b in A._pillars(lk))
    sexm = re.search(r"[（(]\s*([阴阳])([男女])", rec["luck"])
    rec["sex"] = {"男": "乾", "女": "坤"}.get(sexm.group(2)) if sexm else ""
    rv = re.search(r"^### 滴天髓经典案例复盘录[:：](.*)$", body, re.M)
    rec["review_title"] = rv.group(1).strip() if rv else ""
    rec["has"] = [s for s in SECS if re.search(r"\*\*\s*%d[.、．]\s*%s" % (SECS.index(s) + 1, s), body)]
    rec["notes"] = len(re.findall(r"【延伸思辨札记", body))
    rec["len"] = len(body)
    rec["warn"] = A.pillar_checks(A._pillars(rec["p"]), rec["sex"], A._pillars(rec["l"]))
    records.append(rec)
json.dump(records, open("/tmp/claude-0/s/399445708928/scratchpad/import/records.json", "w"), ensure_ascii=False, indent=1)
cases = [r for r in records if r["type"] == "case"]
print("cases", len(cases), "sections", len(records) - len(cases))
print("missing six-part:", [(r["no"], [s for s in SECS if s not in r["has"]]) for r in cases if len(r["has"]) < 6][:20])
print("no review title:", [r["no"] for r in cases if not r["review_title"]][:10])
print("bad pillars:", [(r["no"], r["pillars"]) for r in cases if len(r["p"].split()) != 4])
print("rule warnings:", [(r["no"], r["p"], r["warn"]) for r in cases if r["warn"]][:20])
print("with 札记:", sum(1 for r in cases if r["notes"]), "total 札记:", sum(r["notes"] for r in cases))
from collections import Counter
print(Counter(r["no"].split("-")[0] for r in cases))
