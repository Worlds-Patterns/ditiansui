"""书中的对照命例：任铁樵自己成对摆出来比较的命例（「与前造只换一字」「大同小异」「天渊之隔」），
加上检索找到、书里没有明说的近似盘面。

STATED 是人工挑的：哪两例、书上哪几句在比较（引句逐字取自后一例的原批，构建时核对）。
差在哪几个字、大运是否相同，由程序从四柱算出，不靠人读。
用法：python pairs.py <站点仓库路径>   → 写 pairs.json，并写站点的 data/duizhao.yml
"""
import json
import os
import re
import sys
from itertools import combinations

POS = ["年干", "年支", "月干", "月支", "日干", "日支", "时干", "时支"]
# (前例, 后例, 书中的说法, 引句……)　引句都在后例的原批里
STATED = [
    ("05·01", "05·02", "大同小异", "此與前大同小異", "何彼則翰苑、此則寒衿", "推此兩造、天淵之隔、進退之機、不可不知也"),
    ("06·01", "06·02", "两造合观", "由此兩造觀之、配合干支之理、其可忽乎"),
    ("08·07", "08·08", "大同小异", "此與前造大同小異、財官亦通根有氣、前則丁火司令、此則己土司令、更嫌丑時、丁火熄滅"),
    ("08·12", "08·13", "与前造对照", "前造身財並旺、反遭破敗無壽、此則財官休囚、刱業有壽、不知彼則無木、逢水沖則拔、此則有水、遇火刦有救"),
    ("09·03", "09·04", "大同小异", "與前造大同小異、只爲卯酉逢沖、剋敗丁火之根"),
    ("09·05", "09·06", "只换一时", "與前造只換得先後一時、天淵之隔、所謂毫釐千里之差也"),
    ("09·08", "09·09", "只换一申字", "此與前造祇換一申字、而天干之氣下降、地支之水有源"),
    ("09·13", "09·14", "与前造对照", "若運走西北土金、財業必勝前造、惜一路東南木火之地、祖業破盡"),
    ("09·15", "09·16", "只换一酉字", "此與前只換一酉字、以俗論之、酉換丑更美", "彼則丙火在年、壬水遙遠、又得己土一隔、此則丙火在月、壬水相近、己土不能爲力"),
    ("09·21", "09·22", "只换一辰字", "此與前造只換一辰字、以俗論之、前則制官留殺、此則合官留殺、功名仕路、無所高下、殊不知有天淵之隔"),
    ("09·25", "09·26", "两造合观", "合此兩造觀之、則上下之情協與不協、富貴貧賤、遂判天淵"),
    ("09·27", "09·28", "大同小异", "此造與前合觀、大同小異", "何彼則名利雙收、此則終身不發、蓋彼則壬水逢申之生地、制殺有權、此則壬水坐午之絕地、敵殺無力"),
    ("11·03", "11·04", "两造合观", "前則從强、南北皆利、此則木火、西北有害、由此兩造觀之、局混方之無害也"),
    ("12·01", "12·02", "与前造对照", "此造以大勢觀之、官星清于彼、何彼則富貴、此則困窮、不知此造無印、官緊剋"),
    ("12·04", "12·05", "只换一寅字", "與前只換一寅字、不但有病無藥、而且生助病神、彼則青錢萬選、名利兩全、此則機杼空拋、守株待兎"),
    ("12·08", "12·09", "与前造对照", "前則逢沖、官印兩傷、名利無成、此則不動、名成利遂、可知墓庫逢沖必發者、謬也"),
    ("13·01", "13·02", "两造合观", "以俗論之、前造必以金水爲用、此造必以木火爲用、以致吉凶顚倒、反歸咎于命理之無憑、故特書兩造爲後證云"),
    ("15·01", "15·02", "与前造对照", "俗論比之、勝于前造、不知嫩木寒土、皆喜火、況殺既化、不宜再制"),
    ("21·01", "21·02", "与前造对照", "若以八字觀之、此造不及前造、只因前造運行西北、此造運走東南、富貴雖定干格局、窮通全在運限、所以命好不如運好"),
    ("21·03", "21·04", "与前造对照", "此造觀格局似勝前造、此則印坐長生、前則印逢財沖、不知前則坐下印綬、七殺皆來生拱、而日主堅固、此則財坐日下、反去生殺"),
    ("21·12", "21·13", "只换一丑字", "與前造只換一丑字、天淵之隔矣", "彼則戊癸合而不化、此則戊癸合而必化"),
    ("21·14", "21·15", "与前造对照", "更妙無金、稍勝前造"),
]


def flat(p): return [ch for x in p for ch in x]


def diff(pa, pb):
    return [dict(pos=POS[i], a=x, b=y) for i, (x, y) in enumerate(zip(flat(pa), flat(pb))) if x != y]


def main(site):
    here = os.path.dirname(os.path.abspath(__file__))
    cases = {c["id"]: c for c in map(json.loads, open(os.path.join(here, "cases.jsonl"), encoding="utf-8"))}
    book = {}
    import glob
    for f in glob.glob(os.path.join(site, "docs", "ditiansui", "*", "*.md")):
        if f.endswith(".en.md"): continue
        for m in re.finditer(r"^::: 命例 (DTS·\d\d·\d\d)\n.*?\n---\n(.*?)\n:::", open(f, encoding="utf-8").read(), flags=re.S | re.M):
            book[m.group(1)] = re.sub(r"\s*<!--.*?-->\s*", "", m.group(2))
    out, seen = [], set()
    for a, b, said, *quotes in STATED:
        A, B = cases["DTS·" + a], cases["DTS·" + b]
        for q in quotes:
            assert q in book[B["id"]], f"{b}: 引句不在原批里：{q}"
        d = diff(A["input"]["pillars"], B["input"]["pillars"])
        out.append(dict(a=A["id"], b=B["id"], stated=True, said=said, quotes=quotes, n_diff=len(d), diff=d,
                        same_luck=A["input"]["luck"][:6] == B["input"]["luck"][:6],
                        tier_a=A["summary"].get("tier"), tier_b=B["summary"].get("tier")))
        seen.add(frozenset((A["id"], B["id"])))
    for A, B in combinations(cases.values(), 2):
        if frozenset((A["id"], B["id"])) in seen: continue
        d = diff(A["input"]["pillars"], B["input"]["pillars"])
        if len(d) <= 2:
            out.append(dict(a=A["id"], b=B["id"], stated=False, said="", quotes=[], n_diff=len(d), diff=d,
                            same_luck=A["input"]["luck"][:6] == B["input"]["luck"][:6],
                            tier_a=A["summary"].get("tier"), tier_b=B["summary"].get("tier")))
    json.dump(out, open(os.path.join(here, "pairs.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(out), "pairs;", sum(p["stated"] for p in out), "stated;", "n_diff:", sorted(p["n_diff"] for p in out if p["stated"]))
    for p in out:
        if p["stated"] and "只换" in p["said"]:
            print("  书称", p["said"], "→ 实际差", p["n_diff"], "字", [f"{x['pos']}{x['a']}→{x['b']}" for x in p["diff"]])
    for p in out:
        if not p["stated"]:
            print("  未明说:", p["a"], p["b"], "差", p["n_diff"], [f"{x['pos']}{x['a']}→{x['b']}" for x in p["diff"]], p["tier_a"], "/", p["tier_b"], "同运" if p["same_luck"] else "异运")
    if site:
        import yaml
        rows = [dict(a=p["a"], b=p["b"], said=p["said"], quotes=p["quotes"]) if p["stated"] else dict(a=p["a"], b=p["b"]) for p in out]
        hdr = ("# 对照命例（hooks/cards.py 渲染到 ditiansui/duizhao/）。由工作仓库 work/kb/pairs.py 生成。\n"
               "# 有 said 的是书中自己拿来比较的：said 是书中的说法，quotes 逐字取自后一例（b）的原批，构建时核对。\n"
               "# 没有 said 的是程序找到的：两盘相差不超过两个字，书里没有明说。差在哪几个字由构建时从四柱算出。\n")
        open(os.path.join(site, "data", "duizhao.yml"), "w", encoding="utf-8").write(hdr + yaml.safe_dump(rows, allow_unicode=True, sort_keys=False, width=1000))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
