"""相似盘面检索：在确定性事实层上比较两张命盘（L2 之上的一层度量，属 modern_interpretation，不是传统术语）。

想回答两类问题：
  1. 给一张盘，哪些盘和它结构相近？
  2. 哪些盘「原局相近、大运不同」？（同一月柱，顺排与逆排的大运完全相反；或十神结构相同而五行整体平移）

做法：把四柱换成「以日干为原点」的十神坐标。七个位置：年干、月干、时干、年支、月支、日支、时支（地支取本气）。
十神只看两个天干的五行之差与阴阳异同，所以把十个天干整体平移一个五行（甲→丙→戊→庚→壬），十神不变：
两张盘七个位置十神全同，就是同一种「关系结构」，只是材质不同。这一步是严格的查表，没有判断。

相似度 = 各位置加权的匹配分：十神相同 1 分，同组（如正官/七杀）0.5 分；权重见 W（月支最重）。
权重是本文件的建模选择，不来自任何一本书；换权重，排名会变，结论只当线索用。
大运同样换成十神序列，逐步比较。
"""
import json
import os
import sys
from itertools import combinations

from facts import GAN, GAN_WX, GODS, HIDDEN, ZHI, ten_god

POSN = ["年干", "月干", "时干", "年支", "月支", "日支", "时支"]
W = [1.0, 1.5, 1.5, 1.0, 3.0, 1.5, 1.5]          # 建模选择：月支（月令）最重，年柱最轻
GROUP = {g: i // 2 for i, g in enumerate(GODS)}   # 比劫 食伤 财 官杀 印


def signature(pillars: list) -> list:
    """七个位置的十神（地支取本气）。没有时柱（三柱）时返回 None 占位。"""
    day = pillars[2][0]
    stems = [pillars[0][0], pillars[1][0], pillars[3][0] if len(pillars) > 3 and pillars[3] else None]
    brs = [pillars[0][1], pillars[1][1], pillars[2][1], pillars[3][1] if len(pillars) > 3 and pillars[3] else None]
    return [ten_god(day, s) if s else None for s in stems] + [ten_god(day, HIDDEN[b][0]) if b else None for b in brs]


def luck_signature(day: str, luck: list) -> list:
    return [(ten_god(day, p[0]), ten_god(day, HIDDEN[p[1]][0])) for p in luck]


def score(a: list, b: list) -> float:
    """0..1。只在两边都有的位置上算。"""
    got = tot = 0.0
    for x, y, w in zip(a, b, W):
        if x is None or y is None:
            continue
        tot += w
        got += w * (1.0 if x == y else 0.5 if GROUP[x] == GROUP[y] else 0.0)
    return got / tot if tot else 0.0


def luck_score(a: list, b: list) -> float:
    """逐步比较大运的十神（干、支各半），取两边都有的前几步。"""
    n = min(len(a), len(b))
    if not n:
        return 0.0
    s = 0.0
    for (g1, z1), (g2, z2) in zip(a[:n], b[:n]):
        for x, y in ((g1, g2), (z1, z2)):
            s += 0.5 * (1.0 if x == y else 0.5 if GROUP[x] == GROUP[y] else 0.0)
    return s / n


def kind(p: list, q: list) -> str:
    """两张盘的关系类别，由强到弱。"""
    if p == q: return "四柱全同"
    if p[1] == q[1] and p[2] == q[2]: return "月柱日柱同"
    sa, sb = signature(p), signature(q)
    if sa == sb: return "同日主同构" if p[2][0] == q[2][0] else "十神同构（五行平移）"
    if p[2][0] == q[2][0] and p[1][1] == q[1][1]: return "同日主同月令"
    if sa[4] == sb[4] and GAN.index(p[2][0]) % 2 == GAN.index(q[2][0]) % 2: return "月令十神同"
    return ""


def load(path="cases.jsonl"):
    rows = [json.loads(l) for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), path), encoding="utf-8")]
    out = []
    for r in rows:
        p, lk = r["input"]["pillars"], r["input"]["luck"]
        out.append(dict(id=r["id"], pillars=p, luck=lk, sex=r["input"]["sex"], forward="顺" in r["input"]["luck_direction"],
                        sig=signature(p), lsig=luck_signature(p[2][0], lk), tier=r["summary"].get("tier"), who=r["summary"].get("who")))
    return out


def neighbours(target: dict, pool: list, k=5) -> list:
    res = []
    for c in pool:
        if c["id"] == target.get("id"):
            continue
        res.append((score(target["sig"], c["sig"]), luck_score(target["lsig"], c["lsig"]) if target.get("lsig") else None, c))
    res.sort(key=lambda t: -t[0])
    return res[:k]


def chart(pillars: list, luck=None, **kw) -> dict:
    return dict(pillars=pillars, luck=luck or [], sig=signature(pillars), lsig=luck_signature(pillars[2][0], luck or []), **kw)


if __name__ == "__main__":
    cases = load()
    # 自检：十神签名在五行平移下不变（天干 +2，地支按本气对应的平移只对「本气」成立，这里只验天干部分）
    for c in cases[:20]:
        p = c["pillars"]; day = p[2][0]
        for sh in range(1, 5):
            f = lambda s: GAN[(GAN.index(s) + 2 * sh) % 10]
            assert [ten_god(f(day), f(x[0])) for x in p] == [ten_god(day, x[0]) for x in p]
    pairs = []
    for a, b in combinations(cases, 2):
        s = score(a["sig"], b["sig"])
        if s >= 0.75:
            pairs.append(dict(a=a["id"], b=b["id"], natal=round(s, 3), luck=round(luck_score(a["lsig"], b["lsig"]), 3), kind=kind(a["pillars"], b["pillars"]),
                              pa=" ".join(a["pillars"]), pb=" ".join(b["pillars"]), ta=a["tier"], tb=b["tier"], wa=a["who"], wb=b["who"],
                              dir_a="顺" if a["forward"] else "逆", dir_b="顺" if b["forward"] else "逆"))
    pairs.sort(key=lambda r: (-r["natal"], r["luck"]))
    json.dump(pairs, open("similar-pairs.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    kinds = {}
    for r in pairs: kinds[r["kind"] or "（仅分数相近）"] = kinds.get(r["kind"] or "（仅分数相近）", 0) + 1
    print(f"{len(cases)} cases; {len(pairs)} pairs with natal ≥ 0.75;", kinds)
    div = [r for r in pairs if r["natal"] >= 0.85 and r["luck"] <= 0.35]
    print("原局相近、大运不同（natal ≥ 0.85, luck ≤ 0.35）:", len(div))
    for r in div[:12]:
        print(f"  {r['a']} {r['pa']} ({r['dir_a']}·{r['ta']}) ~ {r['b']} {r['pb']} ({r['dir_b']}·{r['tb']})  natal {r['natal']} luck {r['luck']} {r['kind']}")
    print("最相近的 12 对:")
    for r in pairs[:12]:
        print(f"  {r['a']} {r['pa']} ({r['ta']}) ~ {r['b']} {r['pb']} ({r['tb']})  natal {r['natal']} luck {r['luck']} {r['kind']}")
