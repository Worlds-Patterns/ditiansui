"""名人之间、名人与《滴天髓》144 例之间的相近程度。度量同 similar.py；不知时刻的只比三柱。"""
import json, os, sys
from itertools import combinations
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from similar import LEVELS, SEASON, level, luck_score, luck_signature, regions, region_overlap, score, signature  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
F = json.load(open(os.path.join(HERE, "figures_charts.json"), encoding="utf-8"))
C = [json.loads(l) for l in open(os.path.join(HERE, "..", "cases.jsonl"), encoding="utf-8")]

def prep(p, luck, **kw):
    full = p + [None] * (4 - len(p))
    return dict(p=p, full=full, sig=signature(full), lsig=luck_signature(p[2][0], luck), luck=luck, **kw)

figs = [prep(r["pillars"], r["luck"], id=r["name"], fwd=r["luck_forward"], hour=bool(r["time"]) and bool(r["hour_certain"])) for r in F]
cases = [prep(c["input"]["pillars"], c["input"]["luck"], id=c["id"], fwd="顺" in c["input"]["luck_direction"], who=c["summary"]["who"], tier=c["summary"]["tier"]) for c in C]

def lvl(a, b):  # 只比两边都有的柱
    n = min(len(a["p"]), len(b["p"]))
    return level(a["p"][:n], b["p"][:n]) if n == 3 else level(a["p"], b["p"])

def row(a, b):
    return dict(a=a["id"], b=b["id"], level=lvl(a, b), level_name=LEVELS[lvl(a, b)], natal=round(score(a["sig"], b["sig"]), 3),
                luck=round(luck_score(a["lsig"], b["lsig"]), 3), same_dir=a["fwd"] == b["fwd"], ra=regions(a["luck"]), rb=regions(b["luck"]),
                overlap=round(region_overlap(a["luck"], b["luck"]), 2), pa=" ".join(a["p"]), pb=" ".join(b["p"]))

ff = sorted((row(a, b) for a, b in combinations(figs, 2)), key=lambda r: (-r["level"], -r["natal"]))
fc = sorted((dict(row(a, b), who=b["who"], tier=b["tier"]) for a in figs for b in cases), key=lambda r: (-r["level"], -r["natal"]))
json.dump(dict(figure_pairs=ff, figure_case=fc), open(os.path.join(HERE, "compare.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

print("名人之间，按层：", {k: sum(1 for r in ff if r["level_name"] == k) for k in LEVELS[1:]})
for r in ff:
    if r["level"] >= 2:
        print(f"  [{r['level_name']}] {r['a']} {r['pa']} 运{r['ra']} ~ {r['b']} {r['pb']} 运{r['rb']}  十神相近 {r['natal']} 大运{'同向' if r['same_dir'] else '一顺一逆'} 方位重合 {r['overlap']}")
print("\n名人与书中命例，同日干同月令以上：")
for r in fc:
    if r["level"] >= 3:
        print(f"  [{r['level_name']}] {r['a']} {r['pa']} ~ {r['b']} {r['pb']}（{r['who']}·{r['tier']}） 十神相近 {r['natal']} 大运{'同向' if r['same_dir'] else '一顺一逆'}")
