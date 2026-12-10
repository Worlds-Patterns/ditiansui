"""名人库预览页（不上站，给作者看）：figures/preview.html"""
import html, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from facts import GAN, GAN_WX, ZHI_WX, ten_god, HIDDEN  # noqa: E402
from similar import REGION, LEVELS  # noqa: E402
HERE = os.path.dirname(os.path.abspath(__file__))
F = {r["name"]: r for r in json.load(open(os.path.join(HERE, "figures_charts.json"), encoding="utf-8"))}
ALL = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
CMP = json.load(open(os.path.join(HERE, "compare.json"), encoding="utf-8"))
WXC = {"木": "#22a06b", "火": "#e5484d", "土": "#d97706", "金": "#71717a", "水": "#3b82f6"}
RC = {"东": "#22a06b", "南": "#e5484d", "西": "#71717a", "北": "#3b82f6"}
e = html.escape

def pill(p):
    return "".join(f'<span class="pl"><b style="--c:{WXC[GAN_WX[x[0]]]}">{x[0]}</b><b style="--c:{WXC[ZHI_WX[x[1]]]}">{x[1]}</b></span>' for x in p)

def regs(luck):
    return "".join(f'<i style="--c:{RC[REGION[x[1]]]}" title="{x}">{REGION[x[1]]}</i>' for x in luck[:6])

def gods(p):
    d = p[2][0]
    st = [ten_god(d, x[0]) if i != 2 else "日主" for i, x in enumerate(p)]
    br = [ten_god(d, HIDDEN[x[1]][0]) for x in p]
    return " / ".join(f"{a}·{b}" for a, b in zip(st, br))

def card(n):
    r = F[n]; flags = []
    if r["near_term"]: flags.append("交节当天：年柱或月柱可能差一位")
    if r["time"] and not r["hour_certain"]: flags.append("时刻是约数，离时辰交界近，时柱不定")
    if not r["time"]: flags.append("不知时刻，只排三柱")
    return (f'<div class="card"><div class="top"><b>{e(n)}</b><small>{e(r["name_en"])}</small></div><div class="d">{e(r["desc"][:90])}</div>'
            f'<div class="row"><div class="pls">{pill(r["pillars"])}</div><div><small>大运{"顺" if r["luck_forward"] else "逆"}行，约 {r["luck_start_age"]} 岁起</small>'
            f'<div class="lk">{" ".join(r["luck"][:6])}</div><div class="rg">{regs(r["luck"])}</div></div></div>'
            f'<div class="g">十神（干·支本气）：{gods(r["pillars"])}</div>'
            f'<div class="m">生于 {r["date"]}{(" " + e(r["time"])) if r["time"] else ""} · {e(r.get("place") or "")}{(" · 农历 " + e(r["lunar"][:24])) if r.get("lunar") else ""}</div>'
            + (f'<div class="fl">{"；".join(flags)}</div>' if flags else "")
            + f'<div class="src">{" · ".join(f"<a href={e(s)}>{e(s.split("/")[2])}</a>" for s in r["sources"][:3])}</div></div>')

def pair_block(a, b, note, show_metric=True):
    ra, rb = F[a], F[b]
    r = next((x for x in CMP["figure_pairs"] if {x["a"], x["b"]} == {a, b}), None) if show_metric else None
    return (f'<div class="pair"><div class="two">{card(a)}{card(b)}</div><p class="note">{note}'
            + (f' 程序的判断：<b>{r["level_name"]}</b>；十神位置相近度 {r["natal"]}（1 为全同）；大运{"同向" if r["same_dir"] else "一顺一逆"}，前六步所走的方重合 {int(r["overlap"] * 6)} 步。' if r else "") + "</p></div>")

css = """body{margin:0;font:15px/1.6 -apple-system,"PingFang SC","Noto Sans SC",system-ui,sans-serif;color:#16233a;background:#f7f9fd}
main{max-width:1180px;margin:0 auto;padding:28px 20px 80px}h1{color:#0f2a4a;margin:0 0 4px}h2{color:#0f2a4a;margin:36px 0 10px;font-size:21px}
.lead{color:#5b6b85;max-width:52em}.box{border-left:3px solid #315efb;background:#eef3ff;padding:10px 14px;border-radius:0 10px 10px 0;font-size:14px;color:#3b4a66}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:14px}.card{background:#fff;border:1px solid #dfe6f3;border-radius:14px;padding:12px 14px;display:flex;flex-direction:column;gap:6px}
.top b{font-size:17px;color:#0f2a4a}.top small{color:#8a97ad;margin-left:8px}.d{font-size:12.5px;color:#5b6b85}.row{display:flex;gap:14px;align-items:center}
.pls{display:flex;gap:3px}.pl{display:flex;flex-direction:column;gap:3px}.pl b{width:24px;height:22px;display:grid;place-items:center;border-radius:5px;font-size:14px;color:var(--c);background:color-mix(in srgb,var(--c) 12%,#fff)}
.pl:nth-child(3) b:first-child{background:var(--c);color:#fff}.row small{font-size:11.5px;color:#8a97ad}.lk{font-size:13px;letter-spacing:.02em}.rg{display:flex;gap:2px}.rg i{font-style:normal;font-size:11px;font-weight:700;width:18px;text-align:center;border-radius:4px;color:var(--c);background:color-mix(in srgb,var(--c) 13%,#fff)}
.g{font-size:12px;color:#3b4a66}.m{font-size:12px;color:#8a97ad}.fl{font-size:12px;color:#b45309}.src{font-size:11.5px}.src a{color:#315efb;text-decoration:none}
.pair{background:#fff;border:1px solid #dfe6f3;border-radius:16px;padding:12px;margin-bottom:14px}.two{display:grid;grid-template-columns:1fr 1fr;gap:12px}.two .card{border:0;background:#f5f8ff}.note{margin:8px 4px 2px;font-size:14px}
table{border-collapse:collapse;width:100%;font-size:13.5px;background:#fff;border:1px solid #dfe6f3;border-radius:12px;overflow:hidden}td,th{padding:6px 10px;border-bottom:1px solid #eef2f8;text-align:left}th{background:#f5f8ff;color:#0f2a4a}
@media(max-width:760px){.two{grid-template-columns:1fr}}"""
parts = [f'<main><h1>名人命盘库 · 预览</h1><p class="lead">{len(ALL)} 位已故人物，{len(F)} 位有完整生日、已排盘；其中 {sum(1 for r in F.values() if r["time"])} 位有记载的出生时刻。'
         "生日逐条附来源；排盘用本站「生日 → 四柱」同一套历法代码（立春换年、十二节换月、子初换日，不做真太阳时）。这份预览只给作者看，没有上站。</p>"
         '<p class="box">这里只做两件事：把生日换算成干支，并按十神结构和大运方位找相近的盘。它不判断谁的命好，也不拿名人的生平去「验证」八字——名人是事后挑出来的，生平人人皆知，'
         "凡是事后去对，总能对上一些。若上站，建议放在「方法与边界」之下，标明是数据集。</p>",
         "<h2>作者标注的一对：林奈与李时珍</h2>",
         pair_block("卡尔·林奈", "李时珍", "作者标注：两人格局相同，大运一顺一逆（林奈逆行，前六步走东方、北方；李时珍顺行，走西方、北方）。资料上的提醒：李时珍的月日出自后世方志与传说，正史只确定是 1518 年；林奈的时辰是约数。", show_metric=False),
         "<h2>名人之间最相近的几对</h2>"]
seen = 0
for r in CMP["figure_pairs"]:
    if r["level"] >= 3 and seen < 6:
        parts.append(pair_block(r["a"], r["b"], f"同为{F[r['a']]['pillars'][2][0]}日、生于{F[r['a']]['pillars'][1][1]}月。")); seen += 1
parts.append("<h2>与《滴天髓》书中命例相近的</h2><table><tr><th>人物</th><th>四柱</th><th>书中命例</th><th>四柱</th><th>相近到哪一层</th><th>大运</th></tr>")
for r in CMP["figure_case"]:
    if r["level"] >= 3:
        parts.append(f'<tr><td>{e(r["a"])}</td><td>{r["pa"]}</td><td>{r["b"]} {e(r["who"])}（{r["tier"]}）</td><td>{r["pb"]}</td><td>{r["level_name"]}</td><td>{"同向" if r["same_dir"] else "一顺一逆"}</td></tr>')
parts.append("</table><p class='lead'>任铁樵本人的生日是从书里来的，所以与书中自造一例四柱全同，这是一条自检。</p><h2>全部人物</h2><div class='grid'>")
parts += [card(n) for n in F]
parts.append("</div><h2>只知年份、没有排盘的</h2><p class='lead'>" + "、".join(e(x["name"]) for x in ALL if not x["date"]) + "。</p></main>")
open(os.path.join(HERE, "preview.html"), "w", encoding="utf-8").write('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>名人命盘库 · 预览</title><style>' + css + "</style></head><body>" + "".join(parts) + "</body></html>")
print("ok")
