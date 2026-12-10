"""Collate a transcription file against an e-text witness.

usage: python collate.py TRANSCRIPTION.md WITNESS.txt [START_ANCHOR] > diffs.md
Both sides are reduced to simplified characters without punctuation; chart header
lines are ignored. The witness is searched for the transcription's span, then a
character-level diff lists every difference with context and the printed page.
"""
import re, sys
import opencc
from diff_match_patch import diff_match_patch

T2S = opencc.OpenCC("t2s")
VAR = str.maketrans("疎衞炁刦尅剋溼兎眞卽尙爲強敎旣鄕黃靑説悅裏羣峯綫牀竝煖濶", "疏卫气劫克克湿兔真即尚为强教既乡黄青说悦里群峰线床并暖阔")
KEEP = re.compile(r"[一-鿿㐀-䶿]")
GZ4 = re.compile(r"^[\s　]*([甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥][\s　]*){4,}$")


def norm_char(s):
    return T2S.convert(s).translate(VAR)


def load_ours(path):
    """Return (normalized string, parallel list of page labels)."""
    txt = open(path, encoding="utf-8").read()
    chars, pages, page, in_head = [], [], "?", False
    for line in txt.splitlines():
        m = re.search(r"<!-- p:(.*?) -->", line)
        if m:
            page = m.group(1)
        line = re.sub(r"<!--.*?-->", "", line)
        if line.startswith(":::"):
            in_head = line.startswith("::: 命例") or line.startswith(":::命例")
            continue
        if in_head:
            if line.strip() == "---":
                in_head = False
            continue
        if line.startswith("<div") or line.startswith("</div"):
            continue
        line = re.sub(r"\*\*(原注|任氏曰)\*\*", r"\1", line)
        for c in norm_char(line):
            if KEEP.match(c):
                chars.append(c); pages.append(page)
    return "".join(chars), pages


def load_witness(path):
    out = []
    for line in open(path, encoding="utf-8", errors="replace").read().splitlines():
        if GZ4.match(line) or re.match(r"^[\s　]*[甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥]([\s　]+(初|[一二三四五六七八九十廿卅]+)[岁歲九一二三四五六七八]?.*)?$", line) or re.match(r"^[\s　]*[初一二三四五六七八九十廿卅][一二三四五六七八九十岁歲]?[\s　]+[甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥][\s　]*$", line):
            continue
        out.append(line)
    return "".join(c for c in norm_char("".join(out)) if KEEP.match(c))


def main():
    ours, pages = load_ours(sys.argv[1])
    wit = load_witness(sys.argv[2])
    # locate span in witness using several probes
    def find(probe_at):
        for L in (12, 8, 6):
            for off in range(0, 400, 7):
                i = probe_at + off
                k = wit.find(ours[i:i + L])
                if k >= 0:
                    return k - i
        return None
    s0 = find(0)
    e0 = None
    for back in range(40, 2000, 23):
        i = len(ours) - back
        for L in (12, 8):
            k = wit.find(ours[i:i + L])
            if k >= 0:
                e0 = k + back
                break
        if e0:
            break
    if s0 is None or e0 is None:
        print("无法在对照本中定位", s0, e0); return
    a, b = ours, wit[max(0, s0 + 0):e0]
    dmp = diff_match_patch(); dmp.Diff_Timeout = 0
    d = dmp.diff_main(a, b, False); dmp.diff_cleanupSemanticLossless(d)
    pos, out, i = 0, [], 0
    while i < len(d):
        op, s = d[i]
        if op == 0:
            pos += len(s); i += 1; continue
        mine = theirs = ""
        while i < len(d) and d[i][0] != 0:
            if d[i][0] == -1: mine += d[i][1]
            else: theirs += d[i][1]
            i += 1
        ctx_l = a[max(0, pos - 8):pos]
        ctx_r = a[pos + len(mine):pos + len(mine) + 8]
        out.append((pages[min(pos, len(pages) - 1)], ctx_l, mine, theirs, ctx_r))
        pos += len(mine)
    print(f"# 校勘：{sys.argv[1].split('/')[-1]}\n\n我方 {len(a)} 字；对照本对应段 {len(b)} 字；差异 {len(out)} 处。\n")
    for pg, l, m, t, r in out:
        print(f"- [{pg}] …{l}【录:{m or '∅'}｜参:{t or '∅'}】{r}…")

main()
