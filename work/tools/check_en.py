"""Check English case files against their Chinese sources. usage: python check_en.py [ID ...]"""
import collections, glob, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from tone import HEAD, SECS
GAN, ZHI = "甲乙丙丁戊己庚辛壬癸", "子丑寅卯辰巳午未申酉戌亥"
GZ = re.compile(f"[{GAN}][{ZHI}]")
CJK = re.compile(r"[一-鿿]{2,}")
ids = sys.argv[1:] or sorted(os.path.basename(f)[:-3] for f in glob.glob("en/cases/*.md"))
bad = 0
for c in ids:
    a = open(f"tone/cases/{c}.md", encoding="utf-8").read(); b = open(f"en/cases/{c}.md", encoding="utf-8").read()
    al, bl = a.split("\n"), b.split("\n"); msg = []
    if not bl[0].startswith("## ") or not bl[1].startswith("### Case review:") or (len(bl) > 2 and bl[2].strip()): msg.append("layout lines 1-3")
    ha, hb = [h.group(0).strip() for h in HEAD.finditer(a)], [h.group(0).strip() for h in HEAD.finditer(b)]
    if ha != hb: msg.append(f"headings differ: {hb}")
    na, nb = [l for l in al if l.strip()], [l for l in bl if l.strip()]
    if len(na) != len(nb): msg.append(f"blocks {len(na)} vs {len(nb)}")
    ba, bb = sum(bool(re.match(r"\s*([-*]|\d+\.) ", l)) for l in na), sum(bool(re.match(r"\s*([-*]|\d+\.) ", l)) for l in nb)
    if ba != bb: msg.append(f"list items {ba} vs {bb}")
    ga, gb = collections.Counter(GZ.findall(a)), collections.Counter(GZ.findall(b))
    miss = ga - gb
    if sum(miss.values()) > max(1, sum(ga.values()) // 25): msg.append(f"pairs missing {dict(miss)}")
    left = []
    for l in bl[2:]:
        if HEAD.match(l): continue
        t = re.sub(r"\([^()]*\)", "", l)            # Chinese inside parentheses is allowed
        t = re.sub(f"[{GAN}{ZHI}]", "", t)
        left += CJK.findall(t)
    if len(left) > 3: msg.append(f"Chinese left outside parentheses: {left[:6]}")
    r = len(b) / max(1, len(a))
    if r < 3.3 or r > 6.5: msg.append(f"length ratio {r:.1f}")
    if b.count("!") > a.count("！") + a.count("!"): msg.append(f"exclamation marks {b.count('!')}")
    if msg: bad += 1; print(c, "; ".join(msg))
print(f"{len(ids)} checked, {bad} flagged")
