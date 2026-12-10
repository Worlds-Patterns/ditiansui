"""从原批里抽出可以机器核对的断言（冲、合、三合三会、「无某行」），对着事实层核对。

四种结果（对应架构说明里的 Satisfied / Not Satisfied / Unknown / Conflicting）：
  satisfied      原局（或原局 + 核定大运）里确实有这个关系
  not_satisfied  断言与盘面不符
  unknown        缺的那个字不在原局和大运里，可能指流年、假设或别的盘，机器无法判定
  conflicting    换一种读法结论就变：如只看字面成立、算上藏干不成立；或所说的「合」「冲」不在通行的表里
这里只核对「有没有」，不判断「成不成、化不化、力量够不够」。
"""
import re
from facts import GAN, ZHI, GAN_WX, ZHI_WX, HIDDEN, CLASH, COMBINE6, STEM_COMBINE, TRINE, MEET

Z, G = f"[{ZHI}]", f"[{GAN}]"
NEG = "不無无未非豈岂"
PATTERNS = [
    ("冲", re.compile(f"({Z})({Z})(?:逢|相|之|遙|遥|兩|两)?[沖冲]")),
    ("冲", re.compile(f"({Z})[沖冲](?:去|破|動|动|開|开|剋|克)?({Z})")),
    ("干合", re.compile(f"({G})({G})(?:相|之|作|一)?合")),
    ("干合", re.compile(f"({G})合({G})")),
    ("支合", re.compile(f"(?<!{G})({Z})({Z})(?:相|之|作)?合")),
    ("支合", re.compile(f"({Z})合({Z})")),
    ("三字", re.compile(f"({Z})({Z})({Z})(?:全|三合|會|会|合|成|拱)")),
    ("无", re.compile("(?:五行|四柱|局中|命中|柱中|全局|局內|局内)[^、，。]{0,2}?(?:無|无)([金木水火土])")),
]

def _where(ch, pillars, luck):
    """这个字在原局哪几柱、哪几步大运出现。"""
    nat = ["年月日时"[i] + ("干" if ch in GAN else "支") for i, p in enumerate(pillars) if ch in p]
    lk = [x for x in luck if ch in x]
    return nat, lk

def check(text: str, pillars: list, luck: list) -> list:
    text = re.sub(r"<!--.*?-->", "", text)
    stems, branches = [p[0] for p in pillars], [p[1] for p in pillars]
    out, seen = [], set()
    for kind, rx in PATTERNS:
        for m in rx.finditer(text):
            members = list(m.groups()); key = (kind if kind != "支合" else "合", tuple(sorted(members)), m.start() // 6)
            if key in seen: continue
            seen.add(key)
            quote = text[max(0, m.start() - 6): m.end() + 6]
            neg = any(c in NEG for c in text[max(0, m.start() - 2): m.start()]) or (m.end() < len(text) and text[m.end() - 1] in "沖冲合" and text[m.start():m.end()].startswith(tuple(NEG)))
            c = dict(kind=kind, members=members, quote=quote, at=m.start())
            if kind == "无":
                ph = members[0]
                surf = sum(GAN_WX[s] == ph for s in stems) + sum(ZHI_WX[b] == ph for b in branches)
                hid = [f"{b}中{h}" for b in branches for h in HIDDEN[b] if GAN_WX[h] == ph]
                if surf: c.update(result="not_satisfied", why=f"原局字面有{ph} {surf} 个")
                elif hid: c.update(result="conflicting", why=f"字面无{ph}，但藏干有：{'、'.join(hid)}")
                else: c.update(result="satisfied", why=f"字面与藏干都没有{ph}")
                out.append(c); continue
            pair = frozenset(members)
            if kind == "冲": defined = pair in CLASH
            elif kind == "干合": defined = pair in STEM_COMBINE
            elif kind == "支合":
                tri = [t for t in TRINE if all(x in t for x in members)]
                defined = pair in COMBINE6 or bool(tri)
                c["kind"] = "六合" if pair in COMBINE6 else ("半合" if tri else "支合")
            else:
                s = "".join(members)
                tab = [t for t in list(TRINE) + list(MEET) if sorted(t) == sorted(s)]
                defined = bool(tab); c["kind"] = ("三合" if tab and tab[0] in TRINE else "三会") if tab else "三字"
            if len(pair) != len(members): continue          # 同字相并（如「辰辰」）不在此列
            if neg: c.update(result="unknown", why="句中带否定或反问，需人工读"); out.append(c); continue
            if not defined: c.update(result="conflicting", why="这一对不在通行的冲/合表里（或是句读把两个词连在了一起）"); out.append(c); continue
            loc = {x: _where(x, pillars, luck) for x in members}
            if all(loc[x][0] for x in members): c.update(result="satisfied", scope="原局", where={x: loc[x][0] for x in members})
            elif all(loc[x][0] or loc[x][1] for x in members) and any(loc[x][0] for x in members):
                c.update(result="satisfied", scope="原局+大运", where={x: (loc[x][0] or loc[x][1]) for x in members})
            else:
                miss = [x for x in members if not loc[x][0] and not loc[x][1]]
                c.update(result="unknown", why=f"{'、'.join(miss) or '两字'}不在原局与核定大运中，可能指流年或假设")
            out.append(c)
    return sorted(out, key=lambda c: c["at"])
