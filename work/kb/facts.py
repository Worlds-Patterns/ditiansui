"""确定性事实层（L1–L2）：只做查表与组合，不做强弱、格局、用神判断。

输入：四柱、性别、核定大运。输出：十神、藏干、干支关系、通根、透干。
每一类事实都注明它依赖的约定（convention），因为藏干表、刑害表在不同书里有出入。
"""
GAN, ZHI = "甲乙丙丁戊己庚辛壬癸", "子丑寅卯辰巳午未申酉戌亥"
WX = "木火土金水"
GAN_WX = {g: WX[i // 2] for i, g in enumerate(GAN)}
ZHI_WX = dict(zip(ZHI, "水土木木土火火土金金土水"))
HIDDEN = {"子": "癸", "丑": "己癸辛", "寅": "甲丙戊", "卯": "乙", "辰": "戊乙癸", "巳": "丙庚戊",
          "午": "丁己", "未": "己丁乙", "申": "庚壬戊", "酉": "辛", "戌": "戊辛丁", "亥": "壬甲"}
POS = ["年", "月", "日", "时"]
GODS = ["比肩", "劫财", "食神", "伤官", "偏财", "正财", "七杀", "正官", "偏印", "正印"]

def ten_god(day: str, other: str) -> str:
    """other 相对日干 day 的十神。五行差 0..4 = 同我、我生、我克、克我、生我；阴阳同为前者。"""
    d, o = GAN.index(day), GAN.index(other)
    return GODS[((o // 2 - d // 2) % 5) * 2 + (0 if d % 2 == o % 2 else 1)]

STEM_COMBINE = {frozenset(p): h for p, h in (("甲己", "土"), ("乙庚", "金"), ("丙辛", "水"), ("丁壬", "木"), ("戊癸", "火"))}
STEM_CLASH = {frozenset(p) for p in ("甲庚", "乙辛", "丙壬", "丁癸")}
CLASH = {frozenset(p) for p in ("子午", "丑未", "寅申", "卯酉", "辰戌", "巳亥")}
COMBINE6 = {frozenset(p): h for p, h in (("子丑", "土"), ("寅亥", "木"), ("卯戌", "火"), ("辰酉", "金"), ("巳申", "水"), ("午未", "土"))}
TRINE = {"申子辰": "水", "亥卯未": "木", "寅午戌": "火", "巳酉丑": "金"}      # 三合局，中字为帝旺
MEET = {"寅卯辰": "木", "巳午未": "火", "申酉戌": "金", "亥子丑": "水"}       # 三会方
HARM = {frozenset(p) for p in ("子未", "丑午", "寅巳", "卯辰", "申亥", "酉戌")}
PUNISH3 = ["寅巳申", "丑戌未"]
PUNISH2 = [frozenset("子卯")]
SELF_PUNISH = "辰午酉亥"

def relations(stems: list, branches: list, labels: list) -> list:
    """labels 给出每个位置的名字（年月日时，或大运名）。只列出存在的关系，不判断成不成、化不化。"""
    out, n = [], len(branches)
    def adj(i, j): return abs(i - j) == 1
    for i in range(len(stems)):
        for j in range(i + 1, len(stems)):
            k = frozenset((stems[i], stems[j]))
            if k in STEM_COMBINE: out.append(dict(type="干合", members=[labels[i] + "干" + stems[i], labels[j] + "干" + stems[j]], to=STEM_COMBINE[k], adjacent=adj(i, j)))
            if k in STEM_CLASH: out.append(dict(type="干冲", members=[labels[i] + "干" + stems[i], labels[j] + "干" + stems[j]], adjacent=adj(i, j)))
    for i in range(n):
        for j in range(i + 1, n):
            a, b = branches[i], branches[j]; k = frozenset((a, b)); m = [labels[i] + "支" + a, labels[j] + "支" + b]
            if k in CLASH: out.append(dict(type="冲", members=m, adjacent=adj(i, j)))
            if k in COMBINE6: out.append(dict(type="六合", members=m, to=COMBINE6[k], adjacent=adj(i, j)))
            if k in HARM: out.append(dict(type="害", members=m, adjacent=adj(i, j)))
            if k in PUNISH2: out.append(dict(type="刑", members=m, adjacent=adj(i, j)))
            if a == b and a in SELF_PUNISH: out.append(dict(type="自刑", members=m, adjacent=adj(i, j)))
            for tri in PUNISH3:
                if a != b and a in tri and b in tri: out.append(dict(type="刑", members=m, adjacent=adj(i, j), of=tri))
    have = set(branches)
    for table, name in ((TRINE, "三合"), (MEET, "三会")):
        for tri, h in table.items():
            got = [c for c in tri if c in have]
            if len(got) == 3: out.append(dict(type=name, members=list(tri), to=h, complete=True))
            elif len(got) == 2 and name == "三合" and tri[1] in got: out.append(dict(type="半合", members=got, to=h, complete=False, missing=[c for c in tri if c not in have][0]))
            elif len(got) == 2 and name == "三合": out.append(dict(type="拱合", members=got, to=h, complete=False, missing=tri[1]))
    return out

def facts(pillars: list) -> dict:
    stems, branches = [p[0] for p in pillars], [p[1] for p in pillars]
    day = stems[2]
    roots = {}
    for i, s in enumerate(stems):
        r = [dict(at=POS[j] + "支" + b, via=h, main=(k == 0)) for j, b in enumerate(branches) for k, h in enumerate(HIDDEN[b]) if GAN_WX[h] == GAN_WX[s]]
        roots[POS[i] + "干" + s] = r
    surface = {w: 0 for w in WX}
    for s in stems: surface[GAN_WX[s]] += 1
    for b in branches: surface[ZHI_WX[b]] += 1
    hidden_only = sorted({GAN_WX[h] for b in branches for h in HIDDEN[b]} - {w for w, c in surface.items() if c})
    return dict(
        day_master=dict(stem=day, phase=GAN_WX[day], polarity="阳" if GAN.index(day) % 2 == 0 else "阴"),
        month_branch=dict(branch=branches[1], phase=ZHI_WX[branches[1]]),
        stems=[dict(pos=POS[i], stem=s, phase=GAN_WX[s], god=("日主" if i == 2 else ten_god(day, s))) for i, s in enumerate(stems)],
        branches=[dict(pos=POS[i], branch=b, phase=ZHI_WX[b], hidden=[dict(stem=h, god=ten_god(day, h)) for h in HIDDEN[b]]) for i, b in enumerate(branches)],
        relations=relations(stems, branches, POS),
        roots=roots,
        revealed=[dict(stem=h, from_="月支" + branches[1], at=[POS[i] for i, s in enumerate(stems) if s == h]) for h in HIDDEN[branches[1]] if h in stems],
        surface_phase_count=surface, phases_only_hidden=hidden_only,
        phases_absent=[w for w in WX if not surface[w] and w not in hidden_only],
    )

if __name__ == "__main__":  # 自检：十神表、关系表的对称性与计数
    assert ten_god("甲", "甲") == "比肩" and ten_god("甲", "乙") == "劫财" and ten_god("甲", "丙") == "食神" and ten_god("甲", "辛") == "正官"
    assert ten_god("庚", "丁") == "正官" and ten_god("庚", "丙") == "七杀" and ten_god("癸", "戊") == "正官" and ten_god("壬", "庚") == "偏印"
    for d in GAN: assert sorted(ten_god(d, o) for o in GAN) == sorted(GODS)
    assert len(CLASH) == 6 and all(abs(ZHI.index(a) - ZHI.index(b)) == 6 for a, b in map(tuple, CLASH))
    assert all((ZHI.index(a) + ZHI.index(b)) % 12 == 1 for a, b in map(tuple, COMBINE6))
    assert all(sum(GAN.index(x) for x in k) % 5 in (0,) or abs(GAN.index(tuple(k)[0]) - GAN.index(tuple(k)[1])) == 5 for k in STEM_COMBINE)
    f = facts(["辛卯", "丁酉", "庚午", "丙子"])
    assert {r["type"] for r in f["relations"]} >= {"冲", "干合"} and f["phases_only_hidden"] == ["土"]
    assert sum(len(HIDDEN[b]) for b in ZHI) == 28
    print("facts.py: self-check passed")
