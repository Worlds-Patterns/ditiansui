"""把 144 个已复盘命例组装成结构化记录：Input / Facts / Claims(核对) / Observations / Luck judgements。
用法：python3 build_cases.py <站点仓库路径>
"""
import sys, re, glob, json, os, collections
from facts import facts, relations, GAN, ZHI
from claims import check
SITE = sys.argv[1].rstrip("/") + "/docs/ditiansui"
book = {}
for f in glob.glob(f"{SITE}/tongshen/*.md") + glob.glob(f"{SITE}/liuqin/*.md"):
    if f.endswith(".en.md"): continue
    s = open(f, encoding="utf-8").read()
    for m in re.finditer(r"^::: 命例 (DTS·\d\d·\d\d)\n(.*?)\n---\n(.*?)\n:::", s, flags=re.S | re.M):
        meta = {k.strip(): v.strip() for k, v in (l.split(":", 1) for l in m.group(2).split("\n") if ":" in l)}
        book[m.group(1)] = dict(meta=meta, text=m.group(3).strip(), file=os.path.relpath(f, SITE))
drafts = {d["id"]: d for d in json.load(open(os.path.join(os.path.dirname(__file__) or ".", "drafts/cards.json"), encoding="utf-8"))}
# 卡片文字逐条对照原文复核过一遍的版本（who/height/tier/life/特别标出/大运分段）；obs 仍取初稿
for _id, _r in json.load(open(os.path.join(os.path.dirname(__file__) or ".", "drafts/cards-reviewed.json"), encoding="utf-8")).items():
    drafts[_id].update(who=_r["who"], height=_r["height"], tier=_r["tier"], life=_r["life"], pt=_r["point_title"], pb=_r["point"], lg=_r["luck"])
out, stat, flagged = [], collections.Counter(), []
for f in sorted(glob.glob(f"{SITE}/fupan/[0-9]*-[0-9]*.md")):
    if f.endswith(".en.md"): continue
    s = open(f, encoding="utf-8").read()
    cid = "DTS·" + os.path.basename(f)[:5].replace("-", "·")
    b = book[cid]; pillars = b["meta"]["四柱"].split()
    lk = re.search(r"核定大运（(.*?)）[：:]\s*(.*)", s)
    luck = re.findall(r"`(..)`", lk.group(2))
    d = drafts.get(cid, {})
    cl = check(b["text"], pillars, luck)
    for c in cl:
        stat[c["result"]] += 1; c.pop("at")
        if c["result"] in ("not_satisfied", "conflicting"): flagged.append((cid, c))
    fx = facts(pillars)
    # 大运与原局的关系：每步运的干支分别与四柱查表（同样只列「有」）
    dyn = []
    for x in luck:
        r = [q for q in relations([p[0] for p in pillars] + [x[0]], [p[1] for p in pillars] + [x[1]], ["年", "月", "日", "时", "运"])
             if any(str(m).startswith("运") for m in q["members"]) or (q["type"] in ("三合", "三会") and x[1] in q["members"] and x[1] not in [p[1] for p in pillars])]
        dyn.append(dict(luck=x, relations=r))
    out.append(dict(
        id=cid,
        source=dict(book="滴天髓阐微", page=b["meta"].get("页", ""), chapter_file=b["file"], review_file="fupan/" + os.path.basename(f)),
        input=dict(pillars=pillars, sex=b["meta"].get("造", "") or "乾", luck=luck, luck_direction=lk.group(1), _epistemic="textual（四柱为书载；大运为按规则核定）"),
        facts=dict(fx, luck_relations=dyn, _epistemic="mathematical / conventional（十神、五行为定义；藏干与刑害用通行表）"),
        claims_checked=dict(items=cl, _epistemic="textual_claim，逐条对事实层核对"),
        observations=dict(items=d.get("obs", []), _epistemic="textual_claim（原批所载生平；白话转述为草稿，引文逐字）", _status="draft"),
        luck_judgements=dict(items=d.get("lg", []), _epistemic="modern_interpretation（复盘第 4 段的归纳）", _status="model_reviewed"),
        summary=dict(who=d.get("who"), height=d.get("height"), tier=d.get("tier"), life=d.get("life"), point_title=d.get("pt"), point=d.get("pb"), _status="model_reviewed（模型起草并对照原文复核，待作者过目）"),
    ))
here = os.path.dirname(__file__) or "."
with open(f"{here}/cases.jsonl", "w", encoding="utf-8") as o:
    for r in out: o.write(json.dumps(r, ensure_ascii=False) + "\n")
print(len(out), "cases;", sum(stat.values()), "claims:", dict(stat))
rel = collections.Counter(q["type"] for r in out for q in r["facts"]["relations"])
print("natal relations:", dict(rel))
with open(f"{here}/claims-flagged.md", "w", encoding="utf-8") as o:
    o.write("# 原批断言核对：需要人看的条目\n\n机器只核对「原局/大运里有没有这个关系」。下面是与盘面不符（not_satisfied）或换一种读法结论就变（conflicting）的条目。\n\n| 命例 | 类型 | 所指 | 结果 | 原文 | 说明 |\n|---|---|---|---|---|---|\n")
    for cid, c in flagged: o.write(f"| {cid} | {c['kind']} | {''.join(c['members'])} | {c['result']} | …{c['quote']}… | {c.get('why','')} |\n")
print(len(flagged), "flagged")
