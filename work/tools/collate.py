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
VAR = str.maketrans("疎衞炁刦尅剋溼兎眞卽尙爲強敎旣鄕黃靑説悅裏羣峯綫牀竝煖濶刄倣浡刱鎗祇煅攷刼倶囘菓歎覩姪壻畧羣",
                    "疏卫气劫克克湿兔真即尚为强教既乡黄青说悦里群峰线床并暖阔刃仿勃创枪只锻考劫俱回果叹睹侄婿略群")
GZONLY = re.compile(r"^[甲乙丙丁戊己庚辛壬癸子丑寅卯辰巳午未申酉戌亥]+$")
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


def diffs(ours, pages, wit):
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
    if s0 is not None and (e0 is None or e0 - s0 > len(ours) * 1.6 or e0 <= s0):
        e0 = min(len(wit), s0 + int(len(ours) * 1.25))
    if s0 is None or e0 is None:
        return None, 0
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
        skip = (not mine and GZONLY.match(theirs)) or (not mine and theirs.startswith("若思按"))
        if not skip:
            out.append((pages[min(pos, len(pages) - 1)], ctx_l, mine, theirs, ctx_r, pos))
        pos += len(mine)
    return out, len(b)


def main():
    ours, pages = load_ours(sys.argv[1])
    out, nb = diffs(ours, pages, load_witness(sys.argv[2]))
    if out is None:
        print("无法在对照本中定位"); return
    if len(sys.argv) > 3:                      # second witness: keep only spots where both differ from us
        out2, nb2 = diffs(ours, pages, load_witness(sys.argv[3]))
        if out2 is None:
            print("无法在第二对照本中定位"); return
        spans2 = [(o[5], o[5] + max(len(o[2]), 1)) for o in out2]
        keep = []
        for o in out:
            a, b_ = o[5], o[5] + max(len(o[2]), 1)
            hit = [o2 for o2, (c, d) in zip(out2, spans2) if a < d and c < b_]
            if hit:
                keep.append(o + (" / ".join(f"{h[2] or '∅'}→{h[3] or '∅'}" for h in hit),))
        print(f"# 校勘：{sys.argv[1].split('/')[-1]}（两个对照本都与录入稿不同之处）\n\n我方 {len(ours)} 字；对照本甲差异 {len(out)} 处，对照本乙差异 {len(out2)} 处，重合 {len(keep)} 处。\n")
        for pg, l, m, t, r, pos, other in keep:
            print(f"- [{pg}] …{l}【录:{m or '∅'}｜参甲:{t or '∅'}｜参乙:{other}】{r}…")
        return
    print(f"# 校勘：{sys.argv[1].split('/')[-1]}\n\n我方 {len(ours)} 字；对照本对应段 {nb} 字；差异 {len(out)} 处。\n")
    for pg, l, m, t, r, pos in out:
        print(f"- [{pg}] …{l}【录:{m or '∅'}｜参:{t or '∅'}】{r}…")

main()
