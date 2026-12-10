"""Check the toned case files and write them back into the master.
usage: python tone_back.py MASTER.md TONE_DIR [--write OUT.md]
Checks per case (toned vs. orig): layout, the six section heading lines, 干支 tokens, 「…」 quotations."""
import collections, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from tone import region, HEAD, SECS

GAN, ZHI = "甲乙丙丁戊己庚辛壬癸", "子丑寅卯辰巳午未申酉戌亥"
GZ = re.compile(f"[{GAN}][{ZHI}]")
QUO = re.compile(r"「[^「」]{2,}」")


def heads(s):
    return [h.group(0).strip() for h in HEAD.finditer(s)]


def check(cid, orig, new):
    errs, warns = [], []
    ol, nl = orig.split("\n"), new.split("\n")
    if not nl[0].startswith("## ") or nl[0].startswith("## 【"): errs.append("line 1 is not the title")
    if not nl[1].startswith("### 滴天髓经典案例复盘录"): errs.append("line 2 is not the 复盘录 line")
    if len(nl) < 3 or nl[2].strip(): errs.append("line 3 not blank")
    if [h for h in heads(new)][:6] != [h for h in heads(orig)][:6] or len(heads(new)) != len(heads(orig)):
        errs.append(f"section headings changed: {heads(new)}")
    if re.search(r"(?m)^#{1,4} ", "\n".join(nl[2:])): errs.append("extra markdown heading in body")
    a, b = collections.Counter(GZ.findall(orig)), collections.Counter(GZ.findall(new))
    if a != b: warns.append(f"干支 tokens differ: -{dict(a - b)} +{dict(b - a)}")
    qa, qb = collections.Counter(QUO.findall(orig)), collections.Counter(QUO.findall(new))
    if qa != qb: warns.append(f"引文 differ: -{list((qa - qb))[:4]} +{list((qb - qa))[:4]}")
    r = len(new) / max(1, len(orig))
    if r < 0.9 or r > 1.03: warns.append(f"length ratio {r:.2f}")
    return errs, warns


if __name__ == "__main__":
    src, tdir = sys.argv[1:3]
    out = sys.argv[4] if len(sys.argv) > 4 and sys.argv[3] == "--write" else None
    text = open(src, encoding="utf-8").read()
    parts = re.split(r"(?m)^(?=## 【编号)", text)
    done = bad = 0; total_o = total_n = 0
    for i, blk in enumerate(parts):
        m = re.match(r"(## 【编号\s*(\d\d)-(\d\d)】)(.*)\n", blk)
        if not m: continue
        r = region(blk)
        if not r: continue
        cid = f"{m.group(2)}-{m.group(3)}"
        orig = open(os.path.join(tdir, "orig", cid + ".md"), encoding="utf-8").read()
        new = open(os.path.join(tdir, "cases", cid + ".md"), encoding="utf-8").read()
        errs, warns = check(cid, orig, new)
        for e in errs: print("ERR ", cid, e)
        for w in warns: print("warn", cid, w)
        if errs: bad += 1; continue
        nl = new.split("\n")
        title, sub, body = nl[0][3:].strip(), nl[1][4:].strip(), "\n".join(nl[3:]).rstrip() + "\n"
        old_region = blk[r[0]:r[1]]
        trail = old_region[len(old_region.rstrip()):]
        nb = blk[:r[0]] + body.rstrip() + trail + blk[r[1]:]
        nb = nb.replace(m.group(0), m.group(1) + title + "\n", 1)
        t = re.search(r"^### (滴天髓经典案例复盘录[:：].*)$", nb, flags=re.M)
        if t and sub: nb = nb[:t.start(1)] + sub + nb[t.end(1):]
        parts[i] = nb; done += 1
        total_o += len(orig); total_n += len(new)
    print(f"{done} cases ready, {bad} with errors; chars {total_o} -> {total_n}")
    if out and not bad:
        open(out, "w", encoding="utf-8").write("".join(parts)); print("wrote", out)
