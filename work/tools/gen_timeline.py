#!/usr/bin/env python3
"""Generate the four timeline-module artboards (T1–T4) for the design canvas."""
import json, pathlib, sys

OUT = pathlib.Path(sys.argv[1])

S = [
    dict(year="约前 1250 年", era="商 · 安阳", emoji="🦴", title="甲骨上的六十干支表",
         body="十个天干配十二个地支，六十个一轮，用来给日子编号。这时它只是日历。",
         short="六十个一轮，用来给日子编号。这时它只是日历。",
         eu_year="同一时期", eu="希腊的迈锡尼文明（青铜时代）"),
    dict(year="762–813", era="唐", emoji="📜", title="李虚中：用生日论命",
         body="韩愈为他写的墓志说，他用人出生年、月、日的干支推断寿夭贵贱。通常把他算作第一人。",
         short="用出生年、月、日的干支论命，见韩愈写的墓志。",
         eu_year="800 年", eu="查理曼在罗马加冕"),
    dict(year="10 世纪", era="五代 · 宋初", emoji="🧮", title="徐子平：定下四柱",
         body="相传由他加上时辰、改以日干代表本人。今天的方法仍叫「子平」，但他的生平资料很少。",
         short="相传由他加上时辰、以日干代表本人。方法至今叫「子平」。",
         eu_year="962 年", eu="奥托一世加冕，神圣罗马帝国开始"),
    dict(year="13 世纪", era="宋", emoji="📘", title="《渊海子平》",
         body="最早的系统教材，通常署宋代徐大升。现在能看到的是明代的合编本。",
         short="", eu_year="1271 年", eu="马可·波罗出发东行"),
    dict(year="1578", era="明", emoji="📚", title="《三命通会》",
         body="万民英编，把此前各家方法汇成一部百科全书。",
         short="把此前各家方法汇成一部百科全书。",
         eu_year="1582 年", eu="格里高利改历，就是今天的公历"),
    dict(year="18 世纪", era="清", emoji="📐", title="《子平真诠》",
         body="沈孝瞻著，按「格局」给命盘分类，写法接近一本规则手册。",
         short="", eu_year="1769 年", eu="瓦特改良蒸汽机"),
    dict(year="1773 年生", era="清", emoji="🔬", title="任铁樵《滴天髓阐微》",
         body="给《滴天髓》作注，附 512 个命例，连自己的八字也写了进去。本站已全文录入。",
         short="给《滴天髓》作注，附 512 个命例。本站已全文录入。",
         eu_year="1789 年", eu="法国大革命"),
    dict(year="1935", era="民国", emoji="🗂️", title="韦千里《千里命稿》",
         body="近代执业者的命例集。本站收录命盘数据与必要节选。",
         short="近代执业者的命例集。",
         eu_year="1936 年", eu="图灵发表《论可计算数》"),
]

HEAD = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;700;800&family=JetBrains+Mono:wght@500&display=swap">
<style>
body{{margin:0;font-family:Inter,"PingFang SC","Noto Sans SC","Microsoft YaHei",system-ui,sans-serif;color:#171719;background:#fff;line-height:1.65}}
a{{color:#315efb;text-decoration:none}}a:hover{{color:#1d3fc4}}
h1,h2,h3,p{{margin:0}}
code{{font-family:"JetBrains Mono",ui-monospace,monospace}}
</style>
</helmet>
<div style="background: {bg}">
<section id="history" style="max-width: 1160px; margin: 0 auto; padding: 72px 32px; display: flex; flex-direction: column; gap: 32px">
"""

TAIL = """</section>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1280,"height":{h}}}}}'>
class Component extends DCLogic {{
renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
"""


def intro(label, h2, lead, legend=True):
    leg = ""
    if legend:
        leg = ('<div style="display: flex; flex-wrap: wrap; gap: 8px 20px; font-size: 13.5px; color: #3a3a45">'
               '<div style="display: flex; gap: 8px; align-items: center"><div style="width: 12px; height: 12px; border-radius: 999px; background: #315efb"></div>中国 · 干支与八字</div>'
               '<div style="display: flex; gap: 8px; align-items: center"><div style="width: 12px; height: 12px; border-radius: 999px; background: #ffffff; border: 2px solid #9aa3b5"></div>同一时期的欧洲（只为时间感）</div>'
               '</div>\n')
    return ('<div style="display: flex; flex-direction: column; gap: 12px; max-width: 780px">\n'
            f'<div style="font-size: 14px; font-weight: 700; color: #315efb">{label}</div>\n'
            f'<h2 style="font-size: 34px; line-height: 1.25; font-weight: 800">{h2}</h2>\n'
            f'<p style="font-size: 17px; color: #3a3a45">{lead}</p>\n'
            f'{leg}</div>\n')


def note(bg="#ffffff"):
    return (f'<div style="background: {bg}; border-radius: 18px; padding: 20px 24px; display: flex; flex-wrap: wrap; gap: 12px 24px; align-items: center; justify-content: space-between">\n'
            '<p style="flex: 1 1 520px; min-width: 0; font-size: 14.5px; color: #3a3a45"><b style="color: #171719">怎么读这张表：</b>年代取通行说法。早期人物（尤其徐子平）的可靠资料很少，《滴天髓》原文的成书年代也有争议。欧洲一栏只为给个时间感，不表示两边有联系。这是一段书的历史，不是「它灵不灵」的证据。</p>\n'
            '<a href="#intro" style="flex: none; background: #315efb; color: #ffffff; font-weight: 700; font-size: 15px; padding: 11px 22px; border-radius: 999px">读完整简介 →</a>\n'
            '</div>\n')


# ---------- T1 · 横向六站 ----------
def t1():
    idx = [0, 1, 2, 4, 6, 7]
    cols = []
    for i in idx:
        s = S[i]
        cols.append(
            '<div style="display: flex; flex-direction: column; min-width: 0">\n'
            f'<div style="padding: 0 10px; font-size: 20px; font-weight: 800; color: #315efb; line-height: 1.3">{s["year"]}</div>\n'
            '<div style="position: relative; height: 56px; display: flex; align-items: center; padding: 0 10px">'
            '<div style="position: absolute; left: 0; right: 0; top: 27px; height: 2px; background: #b9cdf7"></div>'
            f'<div style="position: relative; width: 44px; height: 44px; border-radius: 999px; background: #ffffff; border: 2px solid #315efb; display: flex; align-items: center; justify-content: center; font-size: 20px">{s["emoji"]}</div>'
            '</div>\n'
            '<div style="flex: 1; margin: 0 6px; background: #ffffff; border-radius: 16px; padding: 14px; display: flex; flex-direction: column; gap: 6px; box-shadow: 0 4px 16px rgba(15,42,74,0.06)">'
            f'<div style="font-size: 12px; font-weight: 700; color: #5b5b66">{s["era"]}</div>'
            f'<h3 style="font-size: 16px; line-height: 1.35; font-weight: 800">{s["title"]}</h3>'
            f'<p style="font-size: 13.5px; line-height: 1.6; color: #3a3a45">{s["short"]}</p>'
            '</div>\n'
            '<div style="height: 18px; margin-left: 31px; border-left: 2px dashed #b4bccb"></div>\n'
            '<div style="margin: 0 6px; border: 1.5px dashed #b4bccb; border-radius: 14px; padding: 10px 12px; min-height: 64px">'
            f'<div style="font-size: 12px; font-weight: 700; color: #5b5b66">{s["eu_year"]}</div>'
            f'<div style="font-size: 13px; line-height: 1.5; color: #5b5b66">{s["eu"]}</div>'
            '</div>\n'
            '</div>\n')
    body = (intro("🕰️ 一点背景 · 八字从哪来",
                  "这套符号当了两千年日历，才开始被用来论命",
                  "八字把出生的年、月、日、时各写成一对符号（一个天干加一个地支），一共八个字。下面是它从日历变成一门学问的六个节点。")
            + '<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(172px, 1fr)); gap: 24px 0">\n'
            + "".join(cols) + '</div>\n' + note())
    return HEAD.format(title="时间线 T1 · 横向六站", bg="#f3f7fd") + body + TAIL.format(h=1000)


# ---------- T2 · 竖向对照 ----------
def t2():
    rows = []
    for k, s in enumerate(S):
        rows.append(
            '<div style="display: grid; grid-template-columns: minmax(0, 1.5fr) 56px minmax(0, 1fr); align-items: stretch">\n'
            '<div style="background: #f3f7fd; border-radius: 18px; padding: 16px 20px; margin-bottom: 16px; display: flex; flex-direction: column; gap: 4px">'
            f'<div style="display: flex; flex-wrap: wrap; gap: 6px 12px; align-items: baseline"><div style="font-size: 19px; font-weight: 800; color: #315efb">{s["year"]}</div><div style="font-size: 12.5px; font-weight: 700; color: #5b5b66">{s["era"]}</div></div>'
            f'<h3 style="font-size: 18px; line-height: 1.35; font-weight: 800">{s["title"]}</h3>'
            f'<p style="font-size: 14.5px; line-height: 1.6; color: #3a3a45">{s["body"]}</p>'
            '</div>\n'
            '<div style="position: relative; display: flex; justify-content: center">'
            '<div style="position: absolute; top: 0; bottom: 0; left: 27px; width: 2px; background: #b9cdf7"></div>'
            f'<div style="position: relative; margin-top: 14px; width: 40px; height: 40px; border-radius: 999px; background: #ffffff; border: 2px solid #315efb; display: flex; align-items: center; justify-content: center; font-size: 18px">{s["emoji"]}</div>'
            '</div>\n'
            '<div style="padding: 14px 0 0 4px; display: flex; flex-direction: column; gap: 2px">'
            f'<div style="font-size: 13px; font-weight: 700; color: #5b5b66">{s["eu_year"]}</div>'
            f'<div style="font-size: 14.5px; line-height: 1.55; color: #5b5b66">{s["eu"]}</div>'
            '</div>\n'
            '</div>\n')
        if k == 0:
            rows.append(
                '<div style="display: grid; grid-template-columns: minmax(0, 1.5fr) 56px minmax(0, 1fr); align-items: stretch">\n'
                '<div style="margin-bottom: 16px; border: 1.5px dashed #b9cdf7; border-radius: 18px; padding: 12px 20px; font-size: 14.5px; color: #1d3fc4; font-weight: 700">⏳ 中间约两千年：干支一直在用，但只用来纪日、纪年</div>\n'
                '<div style="position: relative"><div style="position: absolute; top: 0; bottom: 0; left: 27px; width: 0; border-left: 2px dashed #b9cdf7"></div></div>\n'
                '<div style="padding: 12px 0 0 4px; font-size: 14.5px; color: #5b5b66">古希腊、罗马帝国都在这一段里</div>\n'
                '</div>\n')
    headrow = ('<div style="display: grid; grid-template-columns: minmax(0, 1.5fr) 56px minmax(0, 1fr); font-size: 13.5px; font-weight: 700">\n'
               '<div style="color: #315efb; padding: 0 20px 10px">🌏 中国 · 干支与八字</div><div></div><div style="color: #5b5b66; padding: 0 0 10px 4px">🌍 同一时期的欧洲</div>\n'
               '</div>\n')
    body = (intro("🕰️ 一点背景 · 八字从哪来",
                  "八个节点，看完八字的来历",
                  "八字把出生的年、月、日、时各写成一对符号，一共八个字。左边是这套方法怎样一步步成形，右边是欧洲同一时期在发生什么。", legend=False)
            + '<div style="display: flex; flex-direction: column">\n' + headrow + "".join(rows) + '</div>\n'
            + note("#f3f7fd"))
    return HEAD.format(title="时间线 T2 · 竖向对照", bg="#ffffff") + body + TAIL.format(h=1800)


# ---------- T3 · 按比例的尺子 ----------
def lab(pos, anchor, year, text, tier, above, color):
    """Absolute label with a tick. tier 1 = short tick, tier 2 = long tick."""
    tick = 10 if tier == 1 else 52
    tx = {"c": "translateX(-50%)", "l": "translateX(0)", "r": "translateX(-100%)"}[anchor]
    al = {"c": "center", "l": "flex-start", "r": "flex-end"}[anchor]
    ta = {"c": "center", "l": "left", "r": "right"}[anchor]
    t = f'<div style="width: 2px; height: {tick}px; background: {color}"></div>'
    txt = (f'<div style="white-space: nowrap; text-align: {ta}; line-height: 1.35">'
           f'<div style="font-size: 12px; font-weight: 700; color: {color}">{year}</div>'
           f'<div style="font-size: 13px; color: #26262e">{text}</div></div>')
    inner = txt + t if above else t + txt
    edge = "bottom: 0" if above else "top: 0"
    return (f'<div style="position: absolute; left: {pos}%; {edge}; transform: {tx}; display: flex; flex-direction: column; align-items: {al}; gap: 3px">{inner}</div>')


def t3():
    B, G = "#315efb", "#7b8496"
    # ruler 1: -1250 .. 2000 (3250 years)
    p = lambda y: round((y + 1250) / 3250 * 100, 1)
    up1 = [lab(0, "l", "约前 1250 年", "甲骨上的干支表", 1, True, B),
           lab(p(800), "r", "约 800 年", "李虚中用生日论命", 1, True, B),
           lab(p(960), "l", "10 世纪", "徐子平定下四柱", 1, True, B)]
    dn1 = [lab(0, "l", "同一时期", "迈锡尼希腊", 1, False, G),
           lab(p(-450), "c", "前 5 世纪", "苏格拉底在雅典", 1, False, G),
           lab(p(100), "c", "公元 100 年前后", "罗马帝国全盛", 1, False, G),
           lab(p(800), "c", "800 年", "查理曼加冕", 1, False, G),
           lab(p(1450), "c", "约 1450 年", "古腾堡印刷机", 1, False, G),
           lab(100, "r", "1936 年", "图灵机", 1, False, G)]
    w1, w2 = p(800), round(p(960) - p(800), 1)
    w3 = round(100 - w1 - w2, 1)
    bar1 = ('<div style="display: flex; height: 46px; border-radius: 14px; overflow: hidden; font-size: 14px; font-weight: 700">'
            f'<div style="width: {w1}%; background: #dbe7ff; color: #1d3fc4; display: flex; align-items: center; padding: 0 16px; white-space: nowrap; overflow: hidden">🗓️ 只当日历用：纪日、纪年（约 2000 年）</div>'
            f'<div style="width: {w2}%; background: #8fb0ff"></div>'
            f'<div style="width: {w3}%; background: #315efb; color: #ffffff; display: flex; align-items: center; padding: 0 16px; white-space: nowrap; overflow: hidden">🧮 四柱八字（约 1000 年）</div>'
            '</div>')
    ruler1 = ('<div style="display: flex; flex-direction: column; gap: 6px">\n'
              f'<div style="position: relative; height: 54px">{"".join(up1)}</div>\n'
              f'{bar1}\n'
              f'<div style="position: relative; height: 54px">{"".join(dn1)}</div>\n'
              '</div>\n')
    # ruler 2: 1200 .. 1950 (750 years)
    q = lambda y: round((y - 1200) / 750 * 100, 1)
    up2 = [lab(q(1250), "l", "13 世纪", "《渊海子平》", 1, True, B),
           lab(q(1578), "c", "1578", "《三命通会》", 1, True, B),
           lab(q(1740), "r", "18 世纪", "《子平真诠》", 2, True, B),
           lab(q(1773), "l", "1773 年生", "任铁樵《滴天髓阐微》", 1, True, B),
           lab(q(1935), "r", "1935", "《千里命稿》", 2, True, B)]
    dn2 = [lab(q(1271), "l", "1271", "马可·波罗东行", 1, False, G),
           lab(q(1543), "r", "1543", "哥白尼《天体运行论》", 1, False, G),
           lab(q(1582), "l", "1582", "格里高利改历", 2, False, G),
           lab(q(1687), "c", "1687", "牛顿《原理》", 1, False, G),
           lab(q(1789), "c", "1789", "法国大革命", 1, False, G),
           lab(q(1936), "r", "1936", "图灵《论可计算数》", 2, False, G)]
    cents = "".join(
        f'<div style="position: absolute; left: {q(c)}%; top: 0; bottom: 0; border-left: 1px solid #b9cdf7; padding-left: 6px; font-size: 11px; line-height: 28px; color: #5b5b66">{c}</div>'
        for c in range(1200, 1950, 100))
    ruler2 = ('<div style="display: flex; flex-direction: column; gap: 6px">\n'
              f'<div style="position: relative; height: 96px">{"".join(up2)}</div>\n'
              f'<div style="position: relative; height: 28px; border-radius: 10px; background: #eaf2fe; overflow: hidden">{cents}</div>\n'
              f'<div style="position: relative; height: 96px">{"".join(dn2)}</div>\n'
              '</div>\n')
    zoom_from = p(1200)
    zoom = (f'<div style="margin-left: {zoom_from}%; height: 16px; border: 2px dashed #315efb; border-top: none; border-radius: 0 0 10px 10px"></div>\n'
            '<div style="display: flex; flex-wrap: wrap; gap: 8px 16px; align-items: baseline; justify-content: space-between"><h3 style="font-size: 18px; font-weight: 800">🔍 放大最后 750 年：书都是这一段写的</h3><div style="font-size: 13px; color: #5b5b66">1200 – 1950 · 上：命理书 · 下：欧洲</div></div>\n')
    cards = ('<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 16px">\n'
             '<div style="background: #dbe7ff; border-radius: 18px; padding: 20px 22px"><div style="font-size: 30px; font-weight: 800; color: #1d3fc4; line-height: 1.2">约 2000 年</div><div style="font-size: 14.5px; color: #26364f">干支只是日历。六十一轮，用来给日子和年份编号。</div></div>\n'
             '<div style="background: #315efb; border-radius: 18px; padding: 20px 22px"><div style="font-size: 30px; font-weight: 800; color: #ffffff; line-height: 1.2">约 1000 年</div><div style="font-size: 14.5px; color: #e6edff">用四柱八个字论命的历史，从徐子平算起。</div></div>\n'
             '<div style="background: #f3f7fd; border-radius: 18px; padding: 20px 22px"><div style="font-size: 30px; font-weight: 800; color: #171719; line-height: 1.2">最近 250 年</div><div style="font-size: 14.5px; color: #3a3a45">本站录入的两本书都在这里：任铁樵（1773 年生）和韦千里（1935）。</div></div>\n'
             '</div>\n')
    body = (intro("🕰️ 一点背景 · 八字从哪来",
                  "按真实比例画出来：三千年里，论命只占后三分之一",
                  "八字把出生的年、月、日、时各写成一对符号，一共八个字。这套符号最早只是日历，后来才被拿来论命。下面两把尺子都按年份等比例画。")
            + '<div style="overflow-x: auto"><div style="min-width: 960px; display: flex; flex-direction: column; gap: 10px">\n'
            + '<div style="display: flex; flex-wrap: wrap; gap: 8px 16px; align-items: baseline; justify-content: space-between"><h3 style="font-size: 18px; font-weight: 800">📏 全程：约前 1250 年 – 今天</h3><div style="font-size: 13px; color: #5b5b66">上：中国 · 下：欧洲</div></div>\n'
            + ruler1 + zoom + ruler2 + '</div></div>\n' + cards + note("#f3f7fd"))
    return HEAD.format(title="时间线 T3 · 按比例的尺子", bg="#ffffff") + body + TAIL.format(h=1330)


# ---------- T4 · 书对书 ----------
def t4():
    pre = [("🦴", "约前 1250 年", "甲骨上已有六十干支表，用来纪日"),
           ("📜", "约 800 年", "李虚中用出生年月日的干支论命"),
           ("🧮", "10 世纪", "徐子平定下四柱，以日干代表本人")]
    prehtml = "".join(
        '<div style="background: #ffffff; border-radius: 16px; padding: 14px 16px; display: flex; gap: 12px; align-items: center">'
        f'<div style="font-size: 24px">{e}</div><div style="min-width: 0"><div style="font-size: 13px; font-weight: 800; color: #315efb">{y}</div><div style="font-size: 14px; line-height: 1.5; color: #3a3a45">{t}</div></div></div>\n'
        for e, y, t in pre)
    pairs = [
        ("13 世纪 · 宋", "《渊海子平》", "最早的系统教材，现存为明代合编本。",
         "1202", "斐波那契《计算之书》", "把十进位的阿拉伯数字介绍给欧洲。"),
        ("1578 · 明", "《三命通会》", "万民英编，汇集此前各家方法的百科全书。",
         "1543", "哥白尼《天体运行论》", "提出地球绕太阳转。"),
        ("18 世纪 · 清", "《子平真诠》", "沈孝瞻著，按「格局」给命盘分类的规则手册。",
         "1751", "狄德罗《百科全书》第一卷", "启蒙时代的知识大整理。"),
        ("作者 1773 年生 · 清", "任铁樵《滴天髓阐微》", "注解《滴天髓》，附 512 个命例。本站已全文录入。",
         "作者 1777 年生 · 1801", "高斯《算术研究》", "同余记号 a ≡ b (mod n) 的出处。本站用它描述干支。"),
        ("1935 · 民国", "韦千里《千里命稿》", "近代执业者的命例集。",
         "1936", "图灵《论可计算数》", "图灵机，计算机科学的起点之一。"),
    ]
    rows = []
    for cy, ct, cb, ey, et, eb in pairs:
        rows.append(
            '<div style="display: flex; flex-wrap: wrap; gap: 12px; align-items: stretch">\n'
            '<div style="flex: 1 1 360px; min-width: 0; background: #ffffff; border-left: 10px solid #315efb; border-radius: 8px 18px 18px 8px; padding: 16px 20px; display: flex; flex-direction: column; gap: 3px; box-shadow: 0 4px 16px rgba(15,42,74,0.06)">'
            f'<div style="font-size: 13px; font-weight: 800; color: #315efb">{cy}</div>'
            f'<h3 style="font-size: 19px; line-height: 1.35; font-weight: 800">{ct}</h3>'
            f'<p style="font-size: 14.5px; line-height: 1.6; color: #3a3a45">{cb}</p></div>\n'
            '<div style="flex: none; align-self: center; font-size: 12.5px; font-weight: 700; color: #5b5b66; background: #ffffff; border-radius: 999px; padding: 6px 12px">同一时期</div>\n'
            '<div style="flex: 1 1 360px; min-width: 0; background: transparent; border: 1.5px dashed #b4bccb; border-left: 10px solid #b4bccb; border-radius: 8px 18px 18px 8px; padding: 16px 20px; display: flex; flex-direction: column; gap: 3px">'
            f'<div style="font-size: 13px; font-weight: 800; color: #5b5b66">{ey}</div>'
            f'<h3 style="font-size: 19px; line-height: 1.35; font-weight: 800; color: #3a3a45">{et}</h3>'
            f'<p style="font-size: 14.5px; line-height: 1.6; color: #5b5b66">{eb}</p></div>\n'
            '</div>\n')
    body = (intro("🕰️ 一点背景 · 八字从哪来",
                  "同一时期，两边的书桌上各有一本书",
                  "八字把出生的年、月、日、时各写成一对符号，一共八个字。它的方法主要是靠书传下来的。左边是五本关键的书，右边是欧洲差不多同时出的一本，帮你定位年代。", legend=False)
            + '<div style="display: flex; flex-direction: column; gap: 10px">\n<div style="font-size: 13.5px; font-weight: 700; color: #3a3a45">在有书之前</div>\n'
            + '<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 12px">\n' + prehtml + '</div>\n</div>\n'
            + '<div style="display: flex; flex-direction: column; gap: 12px">\n'
            + '<div style="display: flex; flex-wrap: wrap; gap: 12px; font-size: 13.5px; font-weight: 700"><div style="flex: 1 1 360px; color: #315efb">📚 命理书</div><div style="flex: none; width: 76px"></div><div style="flex: 1 1 360px; color: #5b5b66">🌍 欧洲同期的书</div></div>\n'
            + "".join(rows) + '</div>\n' + note())
    return HEAD.format(title="时间线 T4 · 书对书", bg="#f3f7fd") + body + TAIL.format(h=1420)


boards = {
    "T1-strip.dc.html": ("T1 · 横向六站", 1000, t1()),
    "T2-vertical.dc.html": ("T2 · 竖向对照", 1800, t2()),
    "T3-ruler.dc.html": ("T3 · 按比例的尺子", 1330, t3()),
    "T4-books.dc.html": ("T4 · 书对书", 1420, t4()),
}
cv = json.loads((OUT / "canvas.json").read_text())
x, y = 0, 3200
for name, (title, h, html) in boards.items():
    (OUT / name).write_text(html)
    cv["boards"][name] = {"x": x, "y": y, "w": 1280, "h": h, "title": title, "expand": "fill"}
    if name not in cv["order"]:
        cv["order"].append(name)
    x += 1360
cv["notes"]["t2"] = {"x": 0, "y": 2900, "text": "首页下方 · 八字来历时间线（四个方向）", "kind": "title1", "maxW": 4000}
(OUT / "canvas.json").write_text(json.dumps(cv, ensure_ascii=False))
print("ok", list(boards))
