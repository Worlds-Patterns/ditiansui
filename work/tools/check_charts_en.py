#!/usr/bin/env python3
"""Check English translations of the book's chart commentaries.
usage: check_charts_en.py SRC_DIR EN_DIR [--build OUT.md]"""
import re, sys, os, glob
GAN, ZHI = "甲乙丙丁戊己庚辛壬癸", "子丑寅卯辰巳午未申酉戌亥"
GZ = GAN + ZHI
src_dir, en_dir = sys.argv[1], sys.argv[2]
out = sys.argv[sys.argv.index("--build") + 1] if "--build" in sys.argv else None
ids = sorted(os.path.basename(p)[:-3] for p in glob.glob(src_dir + "/*.md"))
bad, parts = 0, []
for i in ids:
    zh = open(f"{src_dir}/{i}.md", encoding="utf8").read().split("\n---\n", 1)[1].strip()
    p = f"{en_dir}/{i}.md"
    if not os.path.exists(p):
        print(i, "MISSING"); bad += 1; continue
    en = open(p, encoding="utf8").read().strip()
    msg = []
    if not en: msg.append("empty")
    if en.startswith("#") or "---" in en: msg.append("has heading/rule")
    # every stem/branch character used in the source should appear in the translation
    miss = sorted(set(c for c in zh if c in GZ) - set(en))
    if miss: msg.append("chars missing " + "".join(miss))
    # Chinese other than stems/branches, outside parentheses
    bare = re.sub(r"\([^()]*\)", "", en)
    other = sorted(set(c for c in bare if "一" <= c <= "鿿" and c not in GZ))
    if other: msg.append("other Chinese " + "".join(other))
    r = len(en) / max(1, len(zh))
    if not 3.0 <= r <= 9.0: msg.append(f"ratio {r:.1f}")
    if "!" in en: msg.append("exclamation")
    if msg: print(i, "; ".join(msg)); bad += 1
    parts.append(f"## DTS·{i.replace('-', '·')}\n\n{en}\n")
print(len(ids), "checked,", bad, "flagged")
if out and len(parts) == len(ids):
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf8").write(
        "# 滴天髓阐微 · 命例原批英译\n\nEnglish translations of the book's commentary on each chart, shown on the English site above the original text.\n\n" + "\n".join(parts))
    print("wrote", out)
