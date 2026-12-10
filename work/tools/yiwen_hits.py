"""For each difference: where the author's reading sits in the quote block and whether the same wording recurs in the review body."""
import difflib, glob, json, os, re, sys
sys.path.insert(0, "/home/user/worlds-patterns.github.io/hooks"); sys.path.insert(0, "tools")
from t2s import t2s
NOISE = re.compile(r"[\s，。、；：！？“”‘’「」『』（）()《》·\-—…,.:;!?\"'【】\[\]〔〕*>]")
stage, src = sys.argv[1], sys.argv[2]
ccs = "04,05,06,08,09,10,11,12,13,14,15,17,18,19,20,21".split(",")
def norm(s):
    s = re.sub(r"<!--.*?-->", "", s); s = re.sub(r"〔[^〕]*〕", "", s)
    return NOISE.sub("", t2s(s))
text = open(src, encoding="utf-8").read()
A = {}
for mm in re.finditer(r"^## 【编号\s*(\d\d)-(\d\d)】(.*?)\n(.*?)(?=^## 【编号|\Z)", text, re.M | re.S):
    blk = mm.group(4)
    q = re.search(r"原批\*\*[:：]\s*\n((?:\s*>.*\n?)+)", blk)
    if not q: continue
    lines = [l.strip()[1:].strip() for l in q.group(1).splitlines()]
    lines = [l for l in lines if l and not l.startswith("*（") and not l.startswith("*(")]
    A[f"DTS·{mm.group(1)}·{mm.group(2)}"] = ("".join(lines), blk[q.end():])
C = {}
for f in glob.glob(os.path.join(stage, "[0-9][0-9]-*.md")):
    for b in re.finditer(r"^::: 命例 (\S+)\n(.*?)\n---\n(.*?)\n:::[ \t]*$", open(f, encoding="utf-8").read(), re.M | re.S):
        C[b.group(1)] = b.group(3)
n = 0; out = []
for cid in sorted(A):
    if cid[4:6] not in ccs or cid not in C: continue
    quote, body = A[cid]
    a, b = norm(C[cid]), norm(quote); nb = norm(body)
    for tag, i1, i2, j1, j2 in [o for o in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if o[0] != "equal"]:
        n += 1
        wins = {b[max(0, j1 - x):j2 + y] for x, y in ((2, 2), (1, 2), (2, 1), (3, 1), (1, 3))}
        wins = {w for w in wins if len(w) >= 4}
        hits = sorted({w for w in wins if w in nb}, key=len, reverse=True)
        out.append(dict(n=n, cid=cid, base=a[i1:i2], quote=b[j1:j2], pre=b[max(0, j1 - 6):j1], post=b[j2:j2 + 6], apre=a[max(0,i1-6):i1], apost=a[i2:i2+6], hits=hits))
json.dump(out, open("rev/rows.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
for r in out:
    if r["hits"]: print(r["n"], r["cid"][4:], r["base"] or "∅", "|", r["quote"] or "∅", "| body:", r["hits"][:2])
print(len(out), "rows;", sum(1 for r in out if r["hits"]), "recur in the body")
