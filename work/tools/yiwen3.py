"""Three-witness list: 1947 print / author's quote / 殆知阁 e-text, one line per difference.
usage: python yiwen3.py STAGE_DIR AUTHOR.md ETEXT.txt CC[,CC…] > yiwen3.tsv"""
import difflib, glob, json, os, re, sys
sys.path.insert(0, "/home/user/worlds-patterns.github.io/hooks")
from t2s import t2s
NOISE = re.compile(r"[\s，。、；：！？“”‘’「」『』（）()《》·\-—…,.:;!?\"'【】\[\]〔〕*>]")
stage, src, etext, ccs = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(",")
def norm(s):
    s = re.sub(r"<!--.*?-->", "", s); s = re.sub(r"〔[^〕]*〕", "", s)
    return NOISE.sub("", t2s(s))
def author():
    text = open(src, encoding="utf-8").read(); out = {}
    for mm in re.finditer(r"^## 【编号\s*(\d\d)-(\d\d)】(.*?)\n(.*?)(?=^### 滴天髓经典案例复盘录)", text, re.M | re.S):
        q = re.search(r"原批\*\*[:：]\s*\n((?:\s*>.*\n?)+)", mm.group(4))
        if not q: continue
        lines = [l.strip()[1:].strip() for l in q.group(1).splitlines()]
        lines = [l for l in lines if l and not l.startswith("*（") and not l.startswith("*(")]
        out[f"DTS·{mm.group(1)}·{mm.group(2)}"] = (mm.group(3).strip(), "".join(lines))
    return out
def charts():
    out = {}
    for f in glob.glob(os.path.join(stage, "[0-9][0-9]-*.md")):
        for b in re.finditer(r"^::: 命例 (\S+)\n(.*?)\n---\n(.*?)\n:::[ \t]*$", open(f, encoding="utf-8").read(), re.M | re.S):
            pg = re.search(r"^页:\s*(.*)$", b.group(2), re.M); sz = re.search(r"^四柱:\s*(.*)$", b.group(2), re.M)
            out[b.group(1)] = (pg.group(1).strip() if pg else "", sz.group(1) if sz else "", b.group(3))
    return out
E_ = norm(open(etext, encoding="utf-8").read())
A, C = author(), charts(); n = 0
for cid in sorted(A):
    if cid[4:6] not in ccs or cid not in C: continue
    title, quote = A[cid]; page, sz, body = C[cid]
    a, b = norm(body), norm(quote)
    ops = [o for o in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if o[0] != "equal"]
    if not ops: continue
    # locate the passage in the e-text
    pos = -1
    for k in range(0, max(1, len(a) - 12), 6):
        p = E_.find(a[k:k + 12])
        if p >= 0: pos = p - k; break
    if pos < 0:
        w = None
    else:
        s0 = max(0, pos - 40); w = E_[s0: pos + len(a) + 80]
        mb = difflib.SequenceMatcher(None, a, w, autojunk=False).get_matching_blocks()
        a2w = {}
        for x, y, L in mb:
            for t in range(L): a2w[x + t] = y + t
    for tag, i1, i2, j1, j2 in ops:
        n += 1
        if w is None: e = "?"
        else:
            l = i1 - 1
            while l >= 0 and l not in a2w: l -= 1
            r = i2
            while r < len(a) and r not in a2w: r += 1
            if l < 0 or r >= len(a): e = "?"
            else:
                e = w[a2w[l] + 1: a2w[r]]
                # trim context that crept in
                pre = a[l + 1:i1]; suf = a[i2:r]
                e = (pre and "‹" + pre + "›" or "") + e if False else e
        print("\t".join([str(n), cid[4:], a[max(0, i1 - 9):i1], a[i1:i2] or "∅", b[j1:j2] or "∅", e or "∅", a[i2:i2 + 7]]))
