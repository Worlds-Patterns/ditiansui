"""Stage → site: copy chapter pages and review pages into the site and rebuild the index pages.

usage: python site_dts.py STAGE_DIR AUTHOR.md SITE_DIR --chapters 01-12 [--reviews 04-12]
"""
import json, os, re, subprocess, sys, glob, shutil

stage, author, site = sys.argv[1:4]
def rng(flag):
    if flag not in sys.argv: return []
    a, b = sys.argv[sys.argv.index(flag) + 1].split("-")
    return [f"{i:02d}" for i in range(int(a), int(b) + 1)]
chs, rvs = rng("--chapters"), rng("--reviews")
m = json.load(open(os.path.join(stage, "map.json"), encoding="utf-8"))
sys.path.insert(0, os.path.join(site, "hooks"))
from t2s import t2s

ts = os.path.join(site, "docs/ditiansui/tongshen")
for f in glob.glob(os.path.join(ts, "[0-9][0-9]-*.md")):
    os.remove(f)
for cc in chs:
    if cc in m["pages"]:
        shutil.copy(os.path.join(stage, m["pages"][cc] + ".md"), ts)

fp = os.path.join(site, "docs/ditiansui/fupan")
shutil.rmtree(fp, ignore_errors=True)
os.makedirs(fp)
if rvs:
    out = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "build_reviews.py"), author,
                          os.path.join(stage, "map.json"), fp, "--only", ",".join(rvs)], capture_output=True, text=True)
    print(out.stdout, out.stderr)

# ---- 通神论 index
ALL = ["天道", "地道", "人道", "知命", "理气", "配合", "天干", "地支", "干支总论", "形象", "方局", "八格", "体用", "精神", "月令",
       "生时", "衰旺", "中和", "源流", "通关", "官杀", "伤官", "清气", "浊气", "真神", "假神", "刚柔", "顺逆", "寒暖", "燥湿",
       "隐显", "众寡", "震兑", "坎离"]
idx = {r[0]: r for r in m["index"]}
have = {os.path.basename(f)[:2] for f in glob.glob(os.path.join(fp, "*.md"))}
rows = ["| # | 篇目 | 底本页 | 命例 | 复盘 |", "|---|------|--------|------|------|"]
for i, name in enumerate(ALL, 1):
    cc = f"{i:02d}"
    if cc in chs and cc in idx:
        _, _, first, last, n, _ = idx[cc]
        k = len(glob.glob(os.path.join(fp, f"{cc}-*.md")))
        rows.append(f"| {i} | [{name}]({m['pages'][cc]}.md) | {first}" + (f" – {last}" if last != first else "") +
                    f" | {n or '—'} | " + (f"[{k} 篇](../fupan/index.md#{cc})" if k else "—") + " |")
    else:
        rows.append(f"| {i} | {name} | 待录 | | |")
open(os.path.join(ts, "index.md"), "w", encoding="utf-8").write(
    "# 通神论\n\n通神论论天地之道与五行生克之理，是全书的理论主体。篇目与次序依底本（《滴天髓阐微》1947 年大东书局本）。"
    "每篇先录《滴天髓》原文，再录原注与任铁樵增注，书中命例逐一编号；作者的复盘另页发表，不混入原书文字。"
    "版本与录入体例见[导读](../index.md#底本与体例)。\n\n" + "\n".join(rows) + "\n")
en = os.path.join(ts, "index.en.md")
if os.path.exists(en):
    os.remove(en)

# ---- 复盘 index
lines = ["# 命例复盘", "",
         "作者对《滴天髓阐微》书中命例的逐例复盘。每篇六段：原批判断逻辑、八字原局核心做功方式、功用神判断、各步大运喜忌判断、总体八字评价、特别标出。",
         "盘面与原批取自本站校定的底本文字；作者的判断与书不同之处在第六段标出。", ""]
for cc in rvs:
    files = sorted(glob.glob(os.path.join(fp, f"{cc}-*.md")))
    if not files:
        continue
    lines += [f"## {t2s(idx[cc][1])} {{ #{cc} }}", "", "| 编号 | 命例 | 四柱 |", "|---|---|---|"]
    for f in files:
        t = open(f, encoding="utf-8").read()
        title = re.search(r"^# (.*)$", t, re.M).group(1)
        no = os.path.basename(f)[:-3]
        cid = "DTS·" + no.replace("-", "·")
        lines.append(f"| [`{cid}`]({no}.md) | [{title}]({no}.md) | {m['charts'][cid]['pillars']} |")
    lines.append("")
open(os.path.join(fp, "index.md"), "w", encoding="utf-8").write("\n".join(lines))

# ---- nav
y = open(os.path.join(site, "mkdocs.yml"), encoding="utf-8").read()
a = y.index("          - 通神论:\n"); b = y.index("          - 六亲论:\n")
nav = "          - 通神论:\n              - ditiansui/tongshen/index.md\n"
for cc in chs:
    if cc in m["pages"]:
        nav += f"              - ditiansui/tongshen/{m['pages'][cc]}.md\n"
if rvs:
    nav += "          - 命例复盘: ditiansui/fupan/index.md\n"
y = y[:a] + nav + y[b:]
open(os.path.join(site, "mkdocs.yml"), "w", encoding="utf-8").write(y)
print("章节页", len([c for c in chs if c in m["pages"]]), "；复盘页", len(glob.glob(os.path.join(fp, "[0-9]*.md"))))
