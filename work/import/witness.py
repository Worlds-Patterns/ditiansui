"""Diff our transcription's case commentaries against the 原批 quoted in the author's file."""
import difflib, glob, re, sys
import opencc
sys.path.insert(0, "/home/user/worlds-patterns.github.io/formal")
import charts as C
A = C.A
T2S = opencc.OpenCC("t2s")
NOISE = re.compile(r"[\s，。、；：！？“”‘’「」『』（）()《》·\-—…,.:;!?\"'【】\[\]〔〕*>]")
SRC = "/root/.claude/uploads/ad8cf66a-68ca-5191-a659-a99ae892425a/c0c8b503-______145__________.md"

def norm(s):
    return NOISE.sub("", T2S.convert(re.sub(r"<!--.*?-->", "", s)))

def author_cases():
    text = open(SRC, encoding="utf-8").read()
    out = {}
    for m in re.finditer(r"^## 【编号\s*([0-9]+-[0-9]+)】.*?\n(.*?)(?=^### 滴天髓经典案例复盘录)", text, re.M | re.S):
        body = m.group(2)
        p = re.search(r"\*\*四柱八字\*\*[:：]\s*(.*)", body)
        q = re.search(r"原批\*\*[:：]\s*\n((?:\s*>.*\n?)+)", body)
        if not (p and q):
            continue
        lines = [l.strip()[1:].strip() for l in q.group(1).splitlines()]
        lines = [l for l in lines if l and not l.startswith("*（")]
        key = " ".join(A.GAN[s] + A.ZHI[b] for s, b in A._pillars(p.group(1)))
        out[key] = (m.group(1), "".join(lines))
    return out

def main(paths):
    auth = author_cases()
    tot_chars = tot_ops = n = 0
    for path in paths:
        for ch in A._parse_charts(open(path, encoding="utf-8").read(), path, path):
            key = " ".join(A.GAN[s] + A.ZHI[b] for s, b in ch.pillars)
            if key not in auth:
                print(f"- 未配对 {ch.id} {ch.meta.get('page')} {key}")
                continue
            no, ref = auth[key]
            a, b = norm(ch.body), norm(ref)
            sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
            ops = [o for o in sm.get_opcodes() if o[0] != "equal"]
            n += 1; tot_chars += len(a); tot_ops += len(ops)
            print(f"\n## {ch.meta.get('page')} ↔ 作者稿 {no} {key} · {len(a)} 字 · {len(ops)} 处")
            for tag, i1, i2, j1, j2 in ops:
                print(f"  …{a[max(0,i1-6):i1]}【录:{a[i1:i2] or '∅'}｜稿:{b[j1:j2] or '∅'}】{a[i2:i2+6]}…")
    print(f"\n合计 {n} 例，{tot_chars} 字，{tot_ops} 处差异")

main(sys.argv[1:])
