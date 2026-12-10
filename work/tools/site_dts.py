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
lq = os.path.join(site, "docs/ditiansui/liuqin")
part = lambda cc: m.get("parts", {}).get(cc, "tongshen")
for f in glob.glob(os.path.join(ts, "[0-9][0-9]-*.md")) + glob.glob(os.path.join(lq, "[0-9][0-9]-*.md")):
    os.remove(f)
for cc in chs:
    if cc in m["pages"]:
        shutil.copy(os.path.join(stage, m["pages"][cc] + ".md"), lq if part(cc) == "liuqin" else ts)

fp = os.path.join(site, "docs/ditiansui/fupan")
shutil.rmtree(fp, ignore_errors=True)
os.makedirs(fp)
if rvs:
    out = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "build_reviews.py"), author,
                          os.path.join(stage, "map.json"), fp, "--only", ",".join(rvs)], capture_output=True, text=True)
    print(out.stdout, out.stderr)
SUPP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "import", "补编复盘-先行审阅本-首批153例.md")
REBUILD_SUPP = rvs and os.path.exists(SUPP)   # 补编复盘在复盘目录生成之后加入（见 build_reviews_supp.py）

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
        k = len([x for x in glob.glob(os.path.join(fp, f"{cc}-*.md")) if not x.endswith(".en.md")])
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

# ---- 六亲论 index
LQ = ["夫妻", "子女", "父母", "兄弟", "何知章", "女命章", "小儿", "才德", "奋郁", "恩怨", "闲神", "从象", "化象", "假从", "假化",
      "顺局", "反局", "战局", "合局", "君象", "臣象", "母象", "子象", "性情", "疾病", "出身", "地位", "岁运", "贞元"]
lq_chs = [cc for cc in chs if cc in m["pages"] and part(cc) == "liuqin"]
if lq_chs:
    rows = ["| # | 篇目 | 底本页 | 命例 |", "|---|------|--------|------|"]
    for i, name in enumerate(LQ, 1):
        cc = f"{34 + i:02d}"
        if cc in lq_chs and cc in idx:
            _, head, first, last, n, _ = idx[cc]
            rows.append(f"| {i} | [{t2s(head)}]({m['pages'][cc]}.md) | {first}" + (f" – {last}" if last != first else "") + f" | {n or '—'} |")
        else:
            rows.append(f"| {i} | {name} | 待录 | |")
    open(os.path.join(lq, "index.md"), "w", encoding="utf-8").write(
        "# 六亲论\n\n六亲论由理入事，论夫妻、子女、父母、兄弟及性情、疾病、出身、岁运等人事之应。篇目与次序依底本（《滴天髓阐微》1947 年大东书局本卷三、卷四）。"
        "命例编号接通神论之后，自第 35 篇起。版本与录入体例见[导读](../index.md#底本与体例)。\n\n" + "\n".join(rows) + "\n")

# ---- 复盘 index
lines = ["---", "hide:", "  - toc", "---", "", "# 命例复盘", "",
         "作者对《滴天髓阐微》书中命例的逐例复盘。每篇六段：原批判断逻辑、八字原局核心做功方式、功用神判断、各步大运喜忌判断、总体八字评价、特别标出。",
         "盘面与原批取自本站校定的底本文字；作者的判断与书不同之处在第六段标出。", "",
         "每张卡是一例的提要：此人是谁；原批对他身份与结局的原话（上方小标签逐条对应这些原话，只转述，不分高低）；复盘里「特别标出」的那一点；四柱，以及八步大运的起落。"
         "曲线在上为吉、居中为平、在下为凶，是复盘对各步大运的判断，不是另外核实过的生平。卡片文字是对复盘的摘要，点卡片读全文。书中自己成对摆出来比较的命例（「只换一字」「大同小异」），见[对照命例](../duizhao.md)。", "",
         "<!-- 复盘卡片 -->", "", "## 按章目录", ""]   # 卡片由站点的 hooks/cards.py 渲染，文字在 data/fupan-cards.yml
for cc in rvs:
    files = sorted(glob.glob(os.path.join(fp, f"{cc}-*.md")))
    if not files:
        continue
    lines += [f"### {t2s(idx[cc][1])} {{ #{cc} }}", "", "| 编号 | 命例 | 四柱 |", "|---|---|---|"]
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
a = y.index("          - 通神论:\n"); b = y.index("      - 千里命稿:\n")
nav = "          - 通神论:\n              - ditiansui/tongshen/index.md\n"
for cc in chs:
    if cc in m["pages"] and part(cc) == "tongshen":
        nav += f"              - ditiansui/tongshen/{m['pages'][cc]}.md\n"
nav += "          - 六亲论:\n              - ditiansui/liuqin/index.md\n"
for cc in lq_chs:
    nav += f"              - ditiansui/liuqin/{m['pages'][cc]}.md\n"
if rvs:
    nav += "          - 命例复盘: ditiansui/fupan/index.md\n"
    nav += "          - 对照命例: ditiansui/duizhao.md\n"
y = y[:a] + nav + y[b:]
open(os.path.join(site, "mkdocs.yml"), "w", encoding="utf-8").write(y)
if REBUILD_SUPP:
    out = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "build_reviews_supp.py"), SUPP,
                          os.path.join(stage, "map.json"), site], capture_output=True, text=True)
    print(out.stdout.splitlines()[0] if out.stdout else "", out.stderr)
en_cases = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "en", "cases")
print("章节页", len([c for c in chs if c in m["pages"]]), "；复盘页", len(glob.glob(os.path.join(fp, "[0-9]*.md"))))
if os.path.isdir(en_cases):
    out = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "build_reviews_en.py"), en_cases, site],
                         capture_output=True, text=True)
    print(out.stdout, out.stderr)
