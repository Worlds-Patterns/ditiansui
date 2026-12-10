"""推理图的核对与汇总（L3–L5）。

输入：graphs/*.json —— 每例一张「推理图」，由模型从原批与复盘里拆出（author_stated / rules / reconstructed / modern）。
这里做三件机器能做的事：
  1. 引文核对：原批步骤与明说的规则，引文必须是该例原批的逐字子串；复盘补出与现代类比的引文必须是复盘的逐字子串。
     核对不过的步骤标 quote_ok=false，不计入统计。
  2. 结构核对：premises 只能指向本例里出现过的步骤。
  3. 盘面复核：kind=structural 且带 check 的步骤，对着事实层重算，给出四种结果之一
     （satisfied / not_satisfied / unknown / conflicting），与模型无关。
输出 graphs-checked.jsonl、rules-raw.json（各例提炼的规则汇在一起，待归并）和一份统计。
用法：python graphs.py <站点仓库路径> [graphs 目录]
"""
import glob
import json
import os
import re
import sys
from collections import Counter

from facts import GAN, GAN_WX, HIDDEN, ZHI, ZHI_WX, CLASH, COMBINE6, HARM, STEM_COMBINE, TRINE, MEET, PUNISH3, PUNISH2, SELF_PUNISH

HERE = os.path.dirname(os.path.abspath(__file__))
KINDS = ["structural", "strength", "mechanism", "yongshen", "luck", "outcome", "doctrine", "symbolic", "conclusion"]


def texts(site):
    """各例的原批（繁体底本）与复盘正文。"""
    book, review = {}, {}
    for f in glob.glob(os.path.join(site, "docs", "ditiansui", "*", "*.md")):
        if f.endswith(".en.md"): continue
        for m in re.finditer(r"^::: 命例 (DTS·\d\d·\d\d)\n.*?\n---\n(.*?)\n:::", open(f, encoding="utf-8").read(), flags=re.S | re.M):
            book[m.group(1)] = re.sub(r"\s*<!--.*?-->\s*", "", m.group(2))
    for f in glob.glob(os.path.join(site, "docs", "ditiansui", "fupan", "[0-9]*-[0-9]*.md")):
        if f.endswith(".en.md"): continue
        review["DTS·" + os.path.basename(f)[:-3].replace("-", "·")] = open(f, encoding="utf-8").read()
    return book, review


def norm(s):  # 复盘引文允许跨过 markdown 的加粗与行内代码记号
    return re.sub(r"[*`\s]", "", s)


def structural(check, pillars, luck):
    """对着盘面复核一条 structural 断言。只判「有没有」。"""
    t = check.get("type"); scope_luck = check.get("scope") == "大运"
    stems, brs = [p[0] for p in pillars], [p[1] for p in pillars]
    ls, lb = [p[0] for p in luck], [p[1] for p in luck]
    S, B = set(stems) | (set(ls) if scope_luck else set()), set(brs) | (set(lb) if scope_luck else set())
    def present(xs, pool, pool_luck):
        miss = [x for x in xs if x not in pool]
        if not miss: return "satisfied", ""
        if all(x in pool | pool_luck for x in xs): return "unknown", "有的字只在大运里：" + "".join(miss)
        return "not_satisfied", "盘面没有：" + "".join(miss)
    try:
        if t == "透": return present(check["stems"], S, set(ls))
        if t == "支": return present(check["branches"], B, set(lb))
        if t in ("有", "无"):
            ph = check["phase"]
            surf = sum(GAN_WX[s] == ph for s in stems) + sum(ZHI_WX[b] == ph for b in brs)
            hid = [f"{b}中{h}" for b in brs for h in HIDDEN[b] if GAN_WX[h] == ph]
            if t == "有": return ("satisfied", "") if surf else (("conflicting", "字面没有，藏干有：" + "、".join(hid)) if hid else ("not_satisfied", "字面与藏干都没有"))
            return ("not_satisfied", f"字面有 {surf} 个") if surf else (("conflicting", "字面没有，但藏干有：" + "、".join(hid)) if hid else ("satisfied", ""))
        if t == "月令": return ("satisfied", "") if brs[1] == check["branch"] else ("not_satisfied", f"月支是{brs[1]}")
        if t == "坐":
            ok = any(p == check["stem"] + check["branch"] for p in pillars + (luck if scope_luck else []))
            return ("satisfied", "") if ok else ("not_satisfied", "没有这一柱")
        if t == "根":
            st, br = check["stem"], check["branch"]
            if st not in S or br not in B: return present([st], S, set(ls)) if st not in S else present([br], B, set(lb))
            return ("satisfied", "") if any(GAN_WX[h] == GAN_WX[st] for h in HIDDEN[br]) else ("not_satisfied", f"{br}中没有与{st}同五行的藏干")
        m = check.get("members", [])
        table = {"冲": lambda a, b: frozenset((a, b)) in CLASH, "六合": lambda a, b: frozenset((a, b)) in COMBINE6,
                 "害": lambda a, b: frozenset((a, b)) in HARM, "干合": lambda a, b: frozenset((a, b)) in STEM_COMBINE,
                 "刑": lambda a, b: frozenset((a, b)) in PUNISH2 or (a == b and a in SELF_PUNISH) or any(a != b and a in x and b in x for x in PUNISH3)}
        if t in table and len(m) == 2:
            pool, pl = (S, set(ls)) if t == "干合" else (B, set(lb))
            r, why = present(m, pool, pl)
            if not table[t](m[0], m[1]): return "conflicting", f"{m[0]}{m[1]}不在通行的{t}表里"
            if m[0] == m[1] and (stems + brs).count(m[0]) < 2 and r == "satisfied": return "unknown", "同字只出现一次"
            return r, why
        if t in ("三合", "三会", "半合"):
            tb = TRINE if t != "三会" else MEET
            key = [k for k in tb if all(x in k for x in m)]
            if not key or (t != "半合" and len(set(m)) != 3): return "conflicting", f"{''.join(m)}不是通行的{t}"
            return present(m, B, set(lb))
    except (KeyError, IndexError, TypeError):
        return "unknown", "check 字段不全"
    return "unknown", "other"


def main(site, gdir):
    book, review = texts(site)
    cases = {c["id"]: c for c in map(json.loads, open(os.path.join(HERE, "cases.jsonl"), encoding="utf-8"))}
    graphs = {}
    for f in sorted(glob.glob(os.path.join(gdir, "*.json"))):
        for g in json.load(open(f, encoding="utf-8")):
            graphs[g["id"]] = g
    st = Counter(); kinds = Counter(); res = Counter(); rules = []; bad = []; flagged = []
    out = []
    for cid, g in graphs.items():
        if cid not in cases: bad.append(f"{cid}: 不在 144 例里"); continue
        bk, rv = book[cid], norm(review[cid]); inp = cases[cid]["input"]
        ids = set()
        for a in g.get("author_stated", []):
            a["quote_ok"] = a.get("quote", "") in bk and len(a.get("quote", "")) >= 2
            st["author_steps"] += 1; st["author_quote_ok"] += a["quote_ok"]
            if not a["quote_ok"]: bad.append(f"{cid} {a.get('id')}: 原批引文核对不过：{a.get('quote')}")
            if a.get("kind") not in KINDS: bad.append(f"{cid} {a.get('id')}: kind {a.get('kind')}")
            kinds[a.get("kind")] += 1
            a["premises"] = [p for p in a.get("premises", []) if p in ids] if a.get("premises") else []
            ids.add(a.get("id"))
            if a.get("kind") == "structural" and a.get("check") and a["check"].get("type") != "other":
                r, why = structural(a["check"], inp["pillars"], inp["luck"])
                a["machine"] = dict(result=r, why=why); res[r] += 1
                if r in ("not_satisfied", "conflicting"):
                    flagged.append(dict(id=cid, step=a["id"], quote=a["quote"], check=a["check"], result=r, why=why))
        st["with_premises"] += sum(1 for a in g.get("author_stated", []) if a["premises"])
        for r in g.get("rules", []):
            ok = (not r.get("explicit")) or (r.get("quote", "") in bk and r.get("quote"))
            if r.get("explicit") and not ok: bad.append(f"{cid} {r.get('key')}: 规则引文核对不过：{r.get('quote')}"); r["explicit"] = False; r["quote"] = ""
            used = [a["id"] for a in g.get("author_stated", []) if a.get("rule") == r.get("key")]
            rules.append(dict(case=cid, key=r.get("key"), statement=r.get("statement"), explicit=bool(r.get("explicit")), quote=r.get("quote", ""),
                              formalizable=r.get("formalizable"), pending=r.get("pending", ""), used_by=used,
                              kinds=sorted({a["kind"] for a in g.get("author_stated", []) if a.get("rule") == r.get("key")})))
            st["rules"] += 1; st["rules_explicit"] += bool(r.get("explicit")); st["rules_" + str(r.get("formalizable"))] += 1
        for sec, key in (("reconstructed", "recon"), ("modern", "modern")):
            for b in g.get(sec, []):
                b["quote_ok"] = norm(b.get("quote", "")) in rv and len(b.get("quote", "")) >= 4
                st[key] += 1; st[key + "_quote_ok"] += b["quote_ok"]
                if not b["quote_ok"]: bad.append(f"{cid} {b.get('id')}: 复盘引文核对不过：{b.get('quote')}")
        ys = g.get("yongshen", {})
        st["author_yongshen_stated"] += bool(ys.get("author", {}).get("stated"))
        for d in g.get("differs", []): st["differs_" + str(d.get("type"))] += 1
        st["open_questions"] += len(g.get("open_questions", []))
        out.append(g)
    with open(os.path.join(HERE, "graphs-checked.jsonl"), "w", encoding="utf-8") as f:
        for g in out: f.write(json.dumps(g, ensure_ascii=False) + "\n")
    json.dump(rules, open(os.path.join(HERE, "rules-raw.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(flagged, open(os.path.join(HERE, "graphs-flagged.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(dict(cases=len(out), counts=dict(st), kinds=dict(kinds), structural_checks=dict(res), quote_failures=len(bad)),
              open(os.path.join(HERE, "graphs-stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(out), "graphs;", dict(st)); print("kinds:", dict(kinds)); print("structural:", dict(res)); print(len(bad), "problems")
    for b in bad[:25]: print("  ", b)
    return bad


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "graphs"))
