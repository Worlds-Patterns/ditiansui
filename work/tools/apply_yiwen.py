"""Apply the 'follow the print' verdicts to the working master of the author's file. Reports what changed."""
import json, re, sys, importlib.util
sys.path.insert(0, "tools")
src = open("tools/yiwen_verdict.py", encoding="utf-8").read()
V = eval(re.search(r"^V=\{.*?^\}", src, re.M | re.S).group(0)[2:])
rows = json.load(open("rev/rows.json", encoding="utf-8"))
tsv = [l.rstrip("\n").split("\t") for l in open("yiwen3.tsv", encoding="utf-8")]
for r, t in zip(rows, tsv):
    assert (r["base"] or "∅") == t[3] and (r["quote"] or "∅") == t[4], (r, t)
SEP = r"[\s，。、；：！？“”‘’「」『』（）()《》·\-—…,.:;!?\"'*>]*"
def rx(s): return SEP.join(map(re.escape, s))
text = open("rev/master.md", encoding="utf-8").read()
heads = [(m.start(), m.group(1) + "·" + m.group(2)) for m in re.finditer(r"^## 【编号\s*(\d\d)-(\d\d)】", text, re.M)]
MANUAL = {52, 91, 120, 121, 25, 111, 112}
log = []; changed = 0
for r in rows:
    n = r["n"]; v = V[n][0]
    if v not in ("A", "A!") or n in MANUAL: continue
    cid = r["cid"][4:]
    i = next(k for k, (p, c) in enumerate(heads) if c == cid)
    s, e = heads[i][0], heads[i + 1][0] if i + 1 < len(heads) else len(text)
    blk = text[s:e]
    cnt = 0
    for lp, lq in ((3, 3), (2, 3), (3, 2), (2, 2)):
        pre, post = r["pre"][-lp:], r["post"][:lq]
        if len(pre) < 2 or len(post) < 2: continue
        pat = re.compile("(" + rx(pre) + SEP + ")" + (rx(r["quote"]) if r["quote"] else "") + "(" + (SEP if r["quote"] else "") + rx(post) + ")")
        new, k = pat.subn(lambda m: m.group(1) + r["base"] + m.group(2), blk)
        if k: blk, cnt = new, cnt + k
    log.append((n, cid, r["quote"] or "∅", r["base"] or "∅", cnt))
    changed += cnt
    text = text[:s] + blk + text[e:]
    heads = [(m.start(), m.group(1) + "·" + m.group(2)) for m in re.finditer(r"^## 【编号\s*(\d\d)-(\d\d)】", text, re.M)]
open("rev/master.md", "w", encoding="utf-8").write(text)
json.dump(log, open("rev/applied.json", "w", encoding="utf-8"), ensure_ascii=False)
print("replacements:", changed)
print("zero:", [(n, c, q, b) for n, c, q, b, k in log if k == 0])
print("multi:", [(n, c, q, b, k) for n, c, q, b, k in log if k > 1])
