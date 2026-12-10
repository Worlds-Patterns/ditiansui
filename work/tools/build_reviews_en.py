"""Write English review pages (fupan/CC-NN.en.md) and fupan/index.en.md from en/cases/CC-NN.md.
usage: python build_reviews_en.py EN_CASES_DIR SITE
Each English case file mirrors tone/cases: line 1 '## title', line 2 '### Case review: …', blank, six sections
whose heading lines stay in Chinese (the site hook finds sections by those names)."""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from tone import HEAD, SECS

src, site = sys.argv[1:3]
fp = os.path.join(site, "docs/ditiansui/fupan")
yml = open(os.path.join(site, "mkdocs.yml"), encoding="utf-8").read()
NAV = dict(re.findall(r"^ {12}(\S[^:\n]*): (.+)$", yml, flags=re.M))
SEX = {"阳男": "yang male", "阴男": "yin male", "阳女": "yang female", "阴女": "yin female"}
DIR = {"顺排": "forward order", "逆排": "reverse order"}
CJK = re.compile(r"[一-鿿]")

for f in glob.glob(os.path.join(fp, "*.en.md")):
    os.remove(f)
titles, bad = {}, []
for f in sorted(glob.glob(os.path.join(src, "[0-9][0-9]-[0-9][0-9].md"))):
    cid = os.path.basename(f)[:-3]
    zh_path = os.path.join(fp, cid + ".md")
    if not os.path.exists(zh_path):
        bad.append((cid, "no Chinese page")); continue
    zh = open(zh_path, encoding="utf-8").read()
    lines = open(f, encoding="utf-8").read().rstrip("\n").split("\n")
    if not lines[0].startswith("## ") or not lines[1].startswith("### ") or lines[2].strip():
        bad.append((cid, "layout of lines 1-3")); continue
    title, sub = lines[0][3:].strip(), lines[1][4:].strip()
    sub = sub.replace("*", "")
    body = "\n".join(lines[3:]).strip()
    heads = [h.group(2) for h in HEAD.finditer(body)]
    if heads != SECS:
        bad.append((cid, f"section headings {heads}")); continue
    if ":::" in body:
        bad.append((cid, "body contains :::")); continue
    body = HEAD.sub(lambda m: f"{m.group(1)}. {m.group(2)}：", body)
    m = re.search(r"^命例 `(DTS·\d\d·\d\d)` · 出自《滴天髓阐微》\[([^\]]+)\]\(([^)]+)\)", zh, flags=re.M)
    date = re.search(r"^日期: (.+)$", zh, flags=re.M).group(1)
    luck = re.search(r"^核定大运（(\S+) · (\S+)）：(.*)$", zh, flags=re.M)
    lead = f"Luck periods as verified ({SEX[luck.group(1)]}, {DIR[luck.group(2)]}): {luck.group(3)}\n\n" if luck else ""
    chap = NAV.get(m.group(2), m.group(2))
    short = re.sub(r"\s*\(.*", "", title)
    page = (f"---\ntitle: {cid} {short}\n---\n\n# {title}\n\n"
            f"Case `{m.group(1)}` · from *Ditiansui Chanwei*, [{chap}]({m.group(3)})\n\n"
            f"<!-- 命例卡:{m.group(1)} -->\n\n"
            f"::: 注 {m.group(1)}·r\n类型: 复盘\n日期: {date}\n命例: {m.group(1)}\n题: {sub}\n---\n{lead}{body}\n:::\n")
    open(os.path.join(fp, cid + ".en.md"), "w", encoding="utf-8").write(page)
    titles[cid] = title

# index.en.md, mirroring index.md
zi = open(os.path.join(fp, "index.md"), encoding="utf-8").read()
total = len(re.findall(r"^\| \[`DTS", zi, flags=re.M))
out = ["# Case reviews", "",
       "The author's case-by-case reviews of the charts in *Ditiansui Chanwei*. Each review has six parts: how the original "
       "commentary reasons, how the natal chart works, the functional and useful gods, each luck period, an overall "
       "assessment, and points flagged by the author. The chart and the original commentary are taken from this site's "
       "collated text of the book; where the author's judgement differs from the book, it is noted in the sixth part.", "",
       (f"All {total} reviews are available in English." if len(titles) == total else
        f"{len(titles)} of the {total} reviews are in English so far. The others open in Chinese."), ""]
for line in zi.split("\n"):
    h = re.match(r"## (\S+) \{ #(\d\d) \}", line)
    r = re.match(r"\| \[`(DTS·(\d\d)·(\d\d))`\]\(([^)]+)\) \| \[(.*)\]\([^)]+\) \| (.*) \|$", line)
    if h:
        out += [f"## {NAV.get(h.group(1), h.group(1))} {{ #{h.group(2)} }}", ""]
    elif line.startswith("| 编号"):
        out.append("| ID | Chart | Four pillars |")
    elif line.startswith("|---"):
        out.append(line)
    elif r:
        cid = f"{r.group(2)}-{r.group(3)}"
        out.append(f"| [`{r.group(1)}`]({r.group(4)}) | [{titles.get(cid, r.group(5))}]({r.group(4)}) | {r.group(6)} |")
    elif not line.strip() and out[-1].startswith("|"):
        out.append("")
open(os.path.join(fp, "index.en.md"), "w", encoding="utf-8").write("\n".join(out).rstrip() + "\n")
print(f"English review pages: {len(titles)} of {total}")
for cid, why in bad:
    print("  skipped", cid, why)
