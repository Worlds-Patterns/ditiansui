"""List where the 原批 quoted in the author's case file differs from the 1947 print.

usage: python yiwen.py STAGE_DIR AUTHOR.md CC[,CC…] > 原批异文.md
Both sides are compared in simplified characters without punctuation, so only wording counts.
"""
import difflib, glob, json, os, re, sys
sys.path.insert(0, "/home/user/worlds-patterns.github.io/hooks")
from t2s import t2s

NOISE = re.compile(r"[\s，。、；：！？“”‘’「」『』（）()《》·\-—…,.:;!?\"'【】\[\]〔〕*>]")
stage, src, ccs = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
m = json.load(open(os.path.join(stage, "map.json"), encoding="utf-8"))


def norm(s):
    s = re.sub(r"<!--.*?-->", "", s)
    s = re.sub(r"〔[^〕]*〕", "", s)
    return NOISE.sub("", t2s(s))


def author():
    text = open(src, encoding="utf-8").read()
    out = {}
    for mm in re.finditer(r"^## 【编号\s*(\d\d)-(\d\d)】(.*?)\n(.*?)(?=^### 滴天髓经典案例复盘录)", text, re.M | re.S):
        q = re.search(r"原批\*\*[:：]\s*\n((?:\s*>.*\n?)+)", mm.group(4))
        if not q:
            continue
        lines = [l.strip()[1:].strip() for l in q.group(1).splitlines()]
        lines = [l for l in lines if l and not l.startswith("*（") and not l.startswith("*(")]
        out[f"DTS·{mm.group(1)}·{mm.group(2)}"] = (mm.group(3).strip(), "".join(lines))
    return out


def charts():
    out = {}
    for f in glob.glob(os.path.join(stage, "[0-9][0-9]-*.md")):
        for b in re.finditer(r"^::: 命例 (\S+)\n(.*?)\n---\n(.*?)\n:::[ \t]*$", open(f, encoding="utf-8").read(), re.M | re.S):
            pg = re.search(r"^页:\s*(.*)$", b.group(2), re.M)
            out[b.group(1)] = (pg.group(1).strip() if pg else "", b.group(3))
    return out


A, C = author(), charts()
print("# 原批异文清单：作者引文 与 1947 年大东书局本\n")
print("比较时两边都转成简体并去掉标点，只看用字与文句。「底本」指本站据以录入的 1947 年印本；"
      "「引文」指复盘合集里引用的原批。∅ 表示该处没有文字。\n")
tot = cases = clean = 0
for cid in sorted(A):
    if cid[4:6] not in ccs or cid not in C:
        continue
    title, quote = A[cid]
    page, body = C[cid]
    a, b = norm(body), norm(quote)
    ops = [o for o in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if o[0] != "equal"]
    cases += 1
    hold = m.get("hold", {}).get(cid[4:].replace("·", "-"))
    if not ops and not hold:
        clean += 1
        continue
    tot += len(ops)
    print(f"## {cid[4:].replace('·', '-')} {title}\n\n底本页：{page}；四柱：{m['charts'][cid]['pillars']}\n")
    if hold:
        print(f"**盘面不同：{hold}。这一篇暂未发布。**\n")
    if ops:
        print("| 上文 | 底本 | 引文 | 下文 |\n|---|---|---|---|")
        for tag, i1, i2, j1, j2 in ops:
            print(f"| …{a[max(0, i1 - 8):i1]} | {a[i1:i2] or '∅'} | {b[j1:j2] or '∅'} | {a[i2:i2 + 8]}… |")
        print()
print(f"---\n\n共比对 {cases} 例：{clean} 例引文与底本用字全同，{cases - clean} 例有出入，合计 {tot} 处。")
