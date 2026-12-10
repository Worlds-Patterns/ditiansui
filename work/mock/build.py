import json, glob, re, sys
rows = {r["id"]: r for r in json.load(open("../data.json", encoding="utf-8"))}
allr = {r["id"]: r for r in json.load(open("all.json", encoding="utf-8"))}
TIERS = ["帝王将相", "高官", "中下级官员", "科名·读书人", "富商·富户", "平常", "困顿·破败", "夭折·凶亡", "未载"]
drafts, issues = {}, []
for f in sorted(glob.glob("out/batch*.json")):
    for d in json.load(open(f, encoding="utf-8")):
        drafts[d["id"]] = d
out = []
for cid, r in rows.items():
    a, d = allr[cid], drafts.get(cid)
    if not d: issues.append(f"{cid}: 无草稿"); continue
    if d["tier"] not in TIERS: issues.append(f"{cid}: tier {d['tier']}")
    seen = []
    for g in d["luck"]:
        if g["v"] not in ("吉", "平", "凶"): issues.append(f"{cid}: v {g['v']}")
        for s in g["steps"]:
            if s not in a["luck"]: issues.append(f"{cid}: 大运 {s} 不在核定列表")
            if s in seen: issues.append(f"{cid}: 大运 {s} 重复")
            seen.append(s)
    for o in d.get("obs", []):
        if o["quote"] not in a["book"]: issues.append(f"{cid}: 引文不在原批：{o['quote']}")
        if o.get("luck") and o["luck"] not in a["luck"]: issues.append(f"{cid}: obs 大运 {o['luck']}")
    for k, n in (("who", 12), ("height", 10), ("life", 46), ("point_title", 22), ("point", 125)):
        if len(d[k]) > n: issues.append(f"{cid}: {k} 过长 {len(d[k])}：{d[k]}")
    def fx(t): return t.replace("站长", "复盘").replace("。他补充，", "。复盘还补充，").replace("他还补充：", "复盘还补充：").replace("他也认同", "复盘也认同")
    for k in ("point", "point_title", "life"): d[k] = fx(d[k])
    for g in d["luck"]: g["note"] = fx(g["note"])
    out.append(dict(id=cid, f=r["f"], chap=r["chap"], stem=r["stem"], phase=r["phase"], season=r["season"], sex=r["sex"], p=r["p"],
                    luck=a["luck"], who=d["who"], height=d["height"], tier=d["tier"], life=d["life"], pt=d["point_title"], pb=d["point"],
                    lg=d["luck"], obs=d.get("obs", []), s5=r["s5"], s6=r["s6"]))
print(len(out), "cards;", len(issues), "issues")
for i in issues: print("  ", i)
css = open("head.css.txt", encoding="utf-8").read()
body = open("body.html", encoding="utf-8").read()
html = ('<!DOCTYPE html>\n<html lang="zh-CN">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '<title>命例复盘汇总页 · mockup v2</title>\n<style>' + css + '</style>\n</head>\n<body>\n'
        + body.replace("__DATA__", json.dumps(out, ensure_ascii=False).replace("</", "<\\/")) + "</body>\n</html>\n")
open("fupan-cards-mockup-v2.html", "w", encoding="utf-8").write(html)
json.dump(out, open("cards.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
