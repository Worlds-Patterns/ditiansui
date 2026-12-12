"""Tone down overstated wording in the published part of each review (title line + six sections).
usage: python tone.py MASTER.md OUT_DIR   -> OUT_DIR/cases/CC-NN.md (toned text), OUT_DIR/orig/CC-NN.md, stats"""
import collections, json, os, re, sys
SECS = ["原批判断逻辑", "八字原局核心做功方式", "功用神判断", "各步大运喜忌判断", "总体八字评价", "特别标出"]
HEAD = re.compile(r"^\*\*([1-6])\.\s*(" + "|".join(SECS) + r")\s*[:：]?\s*\*\*\s*[:：]?\s*$", re.M)
P = r"(?=[。，；、）”\n])"
RULES = [
 # voice
 ("任老", "任铁樵"), ("为您精心准备的", "准备的"), ("正式为您", ""), ("为您", ""),
 ("初级工程师", "初学者"), ("新手", "初学者"), ("庸师俗论", "俗论"), ("庸师", "一般命师"), ("俗手", "一般"),
 # metaphor stated as law
 ("千古铁律", "规则"), ("千古定论", "定论"), ("铁律", "规则"), ("铁证", "例证"), ("铁血法则", "规则"), ("铁血", ""),
 ("物理法则|物理定律", "规则"), ("法则", "规则"), ("公理", "原则"), ("定律", "规则"),
 ("残酷的?真理", "道理"), ("真理", "道理"),
 ("必然结果", "自然结果"), ("必然的", "自然的"), ("必然", "往往"), ("必定", "多半"), ("注定了", "决定了"), ("注定", "难免"), ("百分之百", ""),
 ("残酷物理学", "道理"), ("底层物理学", "底层逻辑"), ("物理学", "道理"),
 ("在物理上", ""), ("物理上", "实际上"), ("物理层面的", ""), ("物理层面", "实际层面"),
 ("底层物理(?=[：。，、）])", "底层结构"), ("物理(级别的|级的|级|性)", ""), ("物理", ""),
 ("能量系统", "系统"), ("能量场", "气场"), ("能量", "力量"),
 ("（Scaling Laws）", ""),
 # degree words
 ("极其的?", ""), ("极度的?", ""), ("极为", "很"),
 ("(?<!不)彻底[的地]?", ""),
 ("(堪称|近乎|趋于|接近)完美", "很好"), ("(?<!不)完美" + P, "很好"), ("(?<!不)完美[的地]?", ""),
 ("绝对、绝对", ""), ("绝对零度", "严寒"), ("绝对不可", "不宜"), ("绝对不能", "不能"), ("绝对禁忌", "忌"), ("绝对的?", ""),
 ("架构师终极心法", "要点"), ("终极心法", "要点"), ("终极的?", ""),
 ("(到了|达到|到|至)极致", r"\1顶点"), ("极致的", ""), ("极致" + P, "顶点"), ("极致", ""),
 ("极端的", ""), ("极限的", ""),
 ("精准[地]", ""), ("精准的", "准确的"), ("精准" + P, "准确"), ("精准", ""),
 # rank labels
 ("超级(?!计算机)", ""), ("顶级的?", ""), ("神级的", "关键的"), ("神级", "关键"),
 ("史诗级别的|史诗级的|史诗级", ""), ("教科书级别的|教科书级的|教科书般的|教科书级", "典型的"),
 ("满级神装", ""), ("满级", ""), ("极吉巅峰", "极吉"), ("巅峰", "高点"), ("天花板", "上限"),
 ("逆天改命", "改变局面"), ("天下无敌", "很强"),
 # catastrophe
 ("致命忌神", "忌神"), ("致命的?一击", "重击"), ("致命伤", "硬伤"), ("致命的是", "更严重的是"), ("致命", "严重"),
 ("狂暴", "强旺"), ("疯狂的", "过度的"), ("疯狂地", "不断"), ("疯狂" + P, "失控"), ("疯狂", "不断"), ("死死", "牢牢"),
 ("惨烈的?结局", "很坏的结局"), ("惨烈", "激烈"), ("恐怖的", "很大的"), ("恐怖", "很强"),
 ("残酷真相", "实情"), ("残酷地", ""), ("残酷", "严峻"), ("冷酷地", ""), ("冷酷", "冷静"),
 ("熔毁", "失效"), ("(?<!内)核爆级别的|(?<!内)核爆级", "很大的"), ("(?<!内)核爆", "爆发"),
 ("报废", "失效"), ("暴毙", "去世"), ("绞杀", "克制"), ("碾压", "压倒"), ("灭顶之灾", "大灾"), ("灭顶", "严重"),
 ("？！", "？"), ("！+(?=\\*\\*)", ""), ("！+", "。"),
 # praise
 ("震撼地", ""), ("最震撼的", "最值得注意的"), ("令人震撼", "值得注意"),
 ("惊人", "很大"), ("(最)?令人(叹为观止|拍案叫绝|叹服)", r"\1值得注意"), ("振聋发聩地", ""), ("振聋发聩的", "重要的"),
 ("绝妙", "巧妙"),
 # tidy
 ("的的", "的"), ("很很", "很"), ("最最", "最"), ("（）", ""), ("“”", ""), ("，，", "，"), ("  +(?=\\S)", " "),
]
RULES = [(re.compile(a), b) for a, b in RULES]

def region(blk):
    """(start, end) of the published six sections inside one case block, like build_reviews.six()."""
    heads = list(HEAD.finditer(blk))
    if [h.group(2) for h in heads[:6]] != SECS: return None
    tail = blk[heads[5].end():]; stop = len(tail)
    for pat in (r"^\*\*【延伸思辨札记", r"^---\s*$", r"^#{1,4} ", r"^\*\(注："):
        m = re.search(pat, tail, flags=re.M)
        if m: stop = min(stop, m.start())
    return heads[0].start(), heads[5].end() + stop

def tone(s, stat):
    for rx, rep in RULES:
        s, k = rx.subn(rep, s)
        if k: stat[rx.pattern] += k
    return s

if __name__ == "__main__":
    src, out = sys.argv[1:3]
    for d in ("cases", "orig"): os.makedirs(os.path.join(out, d), exist_ok=True)
    text = open(src, encoding="utf-8").read(); stat = collections.Counter(); n = 0
    for blk in re.split(r"(?m)^(?=## 【编号)", text):
        m = re.match(r"## 【编号\s*(\d\d)-(\d\d)】(.*)\n", blk)
        if not m: continue
        r = region(blk)
        if not r: continue
        t = re.search(r"^### (滴天髓经典案例复盘录[:：].*)$", blk, flags=re.M)
        orig = "## " + m.group(3).strip() + "\n### " + (t.group(1) if t else "") + "\n\n" + blk[r[0]:r[1]].rstrip() + "\n"
        open(os.path.join(out, "orig", f"{m.group(1)}-{m.group(2)}.md"), "w", encoding="utf-8").write(orig)
        open(os.path.join(out, "cases", f"{m.group(1)}-{m.group(2)}.md"), "w", encoding="utf-8").write(tone(orig, stat))
        n += 1
    print(n, "cases;", sum(stat.values()), "replacements")
    json.dump(stat.most_common(), open(os.path.join(out, "stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
