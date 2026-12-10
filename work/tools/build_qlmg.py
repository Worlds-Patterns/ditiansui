"""Merge the four verified 千里命稿 part files.

usage: python build_qlmg.py PART_DIR PRIVATE_REPO [PUBLIC_PAGE]
Writes PRIVATE_REPO/trad/*.md (verbatim) and simp/*.md (mechanical conversion), and, if given,
rewrites the public page with chart data only (existing excerpts on that page are kept).
"""
import os, re, sys
sys.path.insert(0, "/home/user/worlds-patterns.github.io/hooks")
from t2s import t2s

part_dir, repo = sys.argv[1:3]
public = sys.argv[3] if len(sys.argv) > 3 else None
BLOCK = re.compile(r"^::: 命例 \S+[ \t]*\n(.*?)\n---[ \t]*\n(.*?)\n:::[ \t]*$", re.M | re.S)
GZ = r"[甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥]"
SCAN = "https://commons.wikimedia.org/wiki/File:NLC416-01jh000372-10197_%E5%8D%83%E9%87%8C%E5%91%BD%E7%A8%BF.pdf"

text = ""
for n in (1, 2, 3, 4):
    t = open(os.path.join(part_dir, f"part-{n}.md"), encoding="utf-8").read().strip("\n")
    if "<!-- 承上页 -->" in t[:120]:
        first = re.search(r"^(<!-- p:[^>]*-->\n)?::: 命例", t, re.M).start()
        cont = t[:first].replace("<!-- 承上页 -->\n", "").replace("<!-- 承上页 -->", "").strip("\n")
        t = t[first:]
        assert "<!-- 续下页 -->" in text[-200:], f"part-{n}: 上一部分末尾没有续下页"
        i = text.rindex("<!-- 续下页 -->")
        text = text[:i] + cont + text[i + len("<!-- 续下页 -->"):]
    text += ("\n\n" if text else "") + t
assert "承上页" not in text and "续下页" not in text

k = 0
def renum(m):
    global k
    k += 1
    return f"::: 命例 QLMG·1·{k:02d}"
text = re.sub(r"^::: 命例 \S+", renum, text, flags=re.M)
first = re.search(r"^(<!-- p:1 -->\n(?:<!--[^>]*-->\n)*)?::: 命例", text, re.M).start()
back = text.index("## 附：")
parts = {"00-序言.md": "# 序言\n\n" + re.sub(r"^序言\n", "", text[:first].strip(), flags=re.M) + "\n",
         "01-命例.md": "# 千里命稿　第一集\n\n" + text[first:back].strip() + "\n",
         "99-書末.md": "# 書末告白與版權頁\n\n" + text[back:].split("\n", 1)[1].strip() + "\n"}


def simp(t):
    out = []
    for i, seg in enumerate(re.split(r"(^::: 命例 \S+[ \t]*\n.*?\n---[ \t]*\n)", t, flags=re.M | re.S)):
        if i % 2:      # header: convert only the 人物 value
            seg = re.sub(r"^(人物:)(.*)$", lambda m: m.group(1) + t2s(m.group(2)), seg, flags=re.M)
            out.append(seg)
        else:
            out.append(t2s(seg))
    return "".join(out)


for d in ("trad", "simp"):
    os.makedirs(os.path.join(repo, d), exist_ok=True)
for name, t in parts.items():
    open(os.path.join(repo, "trad", name), "w", encoding="utf-8").write(t)
    open(os.path.join(repo, "simp", t2s(name)), "w", encoding="utf-8").write(simp(t))
print("命例", k, "；繁体字数", sum(len(re.findall(r"[㐀-鿿]", t)) for t in parts.values()))


# ---- English: same joins and numbering as the Chinese
def merge_en():
    text = ""
    for n in (1, 2, 3, 4):
        f = os.path.join(part_dir, f"en-{n}.md")
        if not os.path.exists(f):
            return None
        t = open(f, encoding="utf-8").read().strip("\n")
        if "<!-- 承上页 -->" in t[:120]:
            first = re.search(r"^(<!-- p:[^>]*-->\n)?::: 命例", t, re.M).start()
            cont = t[:first].replace("<!-- 承上页 -->\n", "").replace("<!-- 承上页 -->", "").strip("\n")
            cont = re.sub(r"\A((?:<!--[^>]*-->\s*)*)…\s*", r"\1", cont)
            t = t[first:]
            i = text.rindex("<!-- 续下页 -->")
            head = re.sub(r"\s*…\s*\Z", " ", text[:i].rstrip("\n") + "\n") if text[:i].rstrip().endswith("…") else text[:i]
            text = head + cont + text[i + len("<!-- 续下页 -->"):]
        text += ("\n\n" if text else "") + t
    assert "承上页" not in text and "续下页" not in text
    k = 0
    def renum(m):
        nonlocal k
        k += 1
        return f"::: 命例 QLMG·1·{k:02d}"
    text = re.sub(r"^::: 命例 \S+", renum, text, flags=re.M)
    first = re.search(r"^(<!-- p:1 -->\n(?:<!--[^>]*-->\n)*)?::: 命例", text, re.M).start()
    back = text.index("## Appendix")
    pre = re.sub(r"^Preface\n", "", text[:first].strip(), flags=re.M)
    os.makedirs(os.path.join(repo, "en"), exist_ok=True)
    out = {"00-preface.md": "# Preface\n\n" + pre + "\n",
           "01-cases.md": "# Qianli Minggao (千里命稿), Volume 1\n\n" + text[first:back].strip() + "\n",
           "99-back-matter.md": "# Notices at the end of the book and colophon\n\n" + text[back:].split("\n", 1)[1].strip() + "\n"}
    for name, s in out.items():
        open(os.path.join(repo, "en", name), "w", encoding="utf-8").write(s)
    return k


ke = merge_en()
print("英译命例", ke)

if public:
    old = open(public, encoding="utf-8").read()
    keep = {}
    for m in BLOCK.finditer(old):
        p = " ".join(re.findall(GZ, re.search(r"^四柱:(.*)$", m.group(1), re.M).group(1)))
        keep[p] = (m.group(1), m.group(2))
    head = old[:old.index("::: 命例")]
    out, n = [head.rstrip() + "\n"], 0
    for m in BLOCK.finditer(parts["01-命例.md"]):
        n += 1
        hdr = m.group(1)
        p = " ".join(re.findall(GZ, re.search(r"^四柱:(.*)$", hdr, re.M).group(1)))
        if p in keep:
            h, body = keep[p]
            out.append(f"::: 命例 QLMG·1·{n:02d}\n{h}\n---\n{body}\n:::\n")
            continue
        lines = []
        for line in hdr.splitlines():
            if line.startswith("人物:"):
                line = "人物:" + t2s(line[3:])
            if line.startswith("原文:") or line.startswith("<!--") and "盘面" not in line:
                continue
            if line.startswith("<!--"):
                continue
            lines.append(line.rstrip())
        lines += ["原文: 仅盘面", f"扫描: {SCAN}"]
        out.append(f"::: 命例 QLMG·1·{n:02d}\n" + "\n".join(lines) + "\n---\n\n:::\n")
    open(public, "w", encoding="utf-8").write("\n".join(out))
    print("公开页命例", n, "；保留摘录", len(keep))
