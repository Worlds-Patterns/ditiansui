#!/usr/bin/env python3
"""Insert/refresh the timeline section on the homepage (zh + en). usage: home_timeline.py SITE"""
import sys, re, html
SITE = sys.argv[1]
ROWS = [
 ("🦴", ("约前 1250 年", "c. 1250 BCE"), ("商 · 安阳", "Shang · Anyang"),
  ("甲骨上的六十干支表", "The 60-name cycle on oracle bones"),
  ("十个天干配十二个地支，六十个一轮，用来给日子编号。这时它只是日历。",
   "Ten stems paired with twelve branches make a cycle of sixty, used to number days. At this point it is only a calendar."),
  ("同一时期", "Same period"), ("希腊的迈锡尼文明（青铜时代）", "Mycenaean Greece (Bronze Age)")),
 None,
 ("📜", ("762–813", "762–813"), ("唐", "Tang"),
  ("李虚中：用生日论命", "Li Xuzhong: reading fate from a birth date"),
  ("韩愈为他写的墓志说，他用人出生年、月、日的干支推断寿夭贵贱。通常把他算作第一人。",
   "His epitaph, written by Han Yu, says he judged lifespan and rank from the stems and branches of the year, month and day of birth. He is usually counted as the first."),
  ("800 年", "800"), ("查理曼在罗马加冕", "Charlemagne crowned in Rome")),
 ("🧮", ("10 世纪", "10th century"), ("五代 · 宋初", "Five Dynasties · early Song"),
  ("徐子平：定下四柱", "Xu Ziping: the four pillars"),
  ("相传由他加上时辰、改以日干代表本人。今天的方法仍叫「子平」，但他的生平资料很少。",
   "Tradition credits him with adding the hour and letting the day stem stand for the person. The method still carries his name (<em>Ziping</em>), though little is reliably known about him."),
  ("962 年", "962"), ("奥托一世加冕，神圣罗马帝国开始", "Otto I crowned; the Holy Roman Empire begins")),
 ("📘", ("13 世纪", "13th century"), ("宋", "Song"),
  ("《渊海子平》", "<em>Yuanhai Ziping</em> <span class=\"zh\">渊海子平</span>"),
  ("最早的系统教材，通常署宋代徐大升。现在能看到的是明代的合编本。",
   "The earliest systematic textbook, usually attributed to Xu Dasheng of the Song. The editions that survive are Ming compilations."),
  ("1271 年", "1271"), ("马可·波罗出发东行", "Marco Polo sets out for the East")),
 ("📚", ("1578", "1578"), ("明", "Ming"),
  ("《三命通会》", "<em>Sanming Tonghui</em> <span class=\"zh\">三命通会</span>"),
  ("万民英编，把此前各家方法汇成一部百科全书。", "Wan Minying's encyclopedia, gathering the earlier methods into one work."),
  ("1582 年", "1582"), ("格里高利改历，就是今天的公历", "The Gregorian calendar reform")),
 ("📐", ("18 世纪", "18th century"), ("清", "Qing"),
  ("《子平真诠》", "<em>Ziping Zhenquan</em> <span class=\"zh\">子平真诠</span>"),
  ("沈孝瞻著，按「格局」给命盘分类，写法接近一本规则手册。",
   "By Shen Xiaozhan. It sorts charts into types (“patterns”) and reads much like a rule book."),
  ("1769 年", "1769"), ("瓦特改良蒸汽机", "Watt's improved steam engine")),
 ("🔬", ("1773 年生", "born 1773"), ("清", "Qing"),
  ("任铁樵《滴天髓阐微》", "Ren Tieqiao, <em>Ditiansui Chanwei</em> <span class=\"zh\">滴天髓阐微</span>"),
  ("给《滴天髓》作注，附 512 个命例，连自己的八字也写了进去。<a href=\"ditiansui/\">本站已全文录入 →</a>",
   "A commentary on the <em>Di Tian Sui</em> with 512 worked cases, his own chart among them. <a href=\"ditiansui/\">Transcribed in full on this site →</a>"),
  ("1789 年", "1789"), ("法国大革命", "The French Revolution")),
 ("🗂️", ("1935", "1935"), ("民国", "Republic of China"),
  ("韦千里《千里命稿》", "Wei Qianli, <em>Qianli Minggao</em> <span class=\"zh\">千里命稿</span>"),
  ("近代执业者的命例集。<a href=\"qianli/\">本站收录命盘数据与必要节选 →</a>",
   "A casebook by a modern practitioner. <a href=\"qianli/\">Chart data and short excerpts on this site →</a>"),
  ("1936 年", "1936"), ("图灵发表《论可计算数》", "Turing publishes “On Computable Numbers”")),
]
T = {
 "zh": dict(kicker="🕰️ 05 · 来历 · HISTORY", h2="八字从哪来：八个节点",
            lead="八字把出生的年、月、日、时各写成一对干支，一共八个字。左边是这套方法怎样一步步成形，右边是欧洲同一时期在发生什么。",
            cn="🌏 中国 · 干支与八字", eu="🌍 同一时期的欧洲",
            gap="⏳ 中间约两千年：干支一直在用，但只用来纪日、纪年", gap_eu="古希腊、罗马帝国都在这一段里",
            limit_b="边界", limit="年代取通行说法。早期人物（尤其徐子平）的可靠资料很少，《滴天髓》原文的成书年代也有争议。欧洲一栏只为给个时间感，不表示两边有联系。这是一段书的历史，不是「它灵不灵」的证据。",
            more="[八字简史 →](concepts/bazi.md)", lib="📚 06 · 书架 · LIBRARY", lib_old="📚 05 · 书架 · LIBRARY"),
 "en": dict(kicker="🕰️ 05 · HISTORY", h2="Where bazi comes from, in eight steps",
            lead="Bazi (“eight characters”) writes the year, month, day and hour of birth as four stem–branch pairs. On the left, how the method took shape; on the right, what was happening in Europe at the time.",
            cn="🌏 China · the cycle and bazi", eu="🌍 Europe at the time",
            gap="⏳ About two thousand years in between: the cycle stays in use, but only to count days and years", gap_eu="Classical Greece and the Roman Empire fall in this stretch",
            limit_b="Limit", limit="Dates follow the commonly given accounts. Reliable information about the early figures, Xu Ziping in particular, is scarce, and the date of the original <em>Di Tian Sui</em> is disputed. The Europe column is there only for a sense of time; it does not suggest any connection. This is a history of books, not evidence that the method works.",
            more="[Bazi in brief →](concepts/bazi.md)", lib="📚 06 · LIBRARY", lib_old="📚 05 · LIBRARY"),
}
BEGIN, END = "<!-- timeline:begin -->", "<!-- timeline:end -->"

def section(lang):
    t, k = T[lang], 0 if lang == "zh" else 1
    out = [BEGIN, '<div class="wp-section" id="history" markdown>', "",
           f'<div class="wp-kicker">{t["kicker"]}</div>', "", f'## {t["h2"]}', "", t["lead"], "",
           '<div class="wp-tl">',
           f'<div class="wp-tl-row wp-tl-head"><div class="wp-tl-cn">{t["cn"]}</div><div></div><div class="wp-tl-eu">{t["eu"]}</div></div>']
    for r in ROWS:
        if r is None:
            out.append(f'<div class="wp-tl-row wp-tl-gap"><div class="wp-tl-card">{t["gap"]}</div><div class="wp-tl-axis"></div><div class="wp-tl-eu">{t["gap_eu"]}</div></div>')
            continue
        ico, when, era, title, body, ewhen, eu = r
        out.append(f'<div class="wp-tl-row"><div class="wp-tl-card"><div class="wp-tl-when"><b>{when[k]}</b><span>{era[k]}</span></div>'
                   f'<div class="wp-tl-t">{title[k]}</div><p>{body[k]}</p></div>'
                   f'<div class="wp-tl-axis"><i>{ico}</i></div>'
                   f'<div class="wp-tl-eu"><b>{ewhen[k]}</b><span>{eu[k]}</span></div></div>')
    out += ["</div>", "", f'<p class="wp-limit"><b>{t["limit_b"]}</b>　{t["limit"]}</p>', "", t["more"], "", "</div>", END, ""]
    return "\n".join(out)

for lang, name in (("zh", "index.md"), ("en", "index.en.md")):
    p = f"{SITE}/docs/{name}"
    s = open(p, encoding="utf8").read()
    s = re.sub(re.escape(BEGIN) + r".*?" + re.escape(END) + r"\n\n?", "", s, flags=re.S)
    s = s.replace(T[lang]["lib_old"], T[lang]["lib"])
    anchor = '<div class="wp-section" id="library" markdown>'
    assert s.count(anchor) == 1, name
    s = s.replace(anchor, section(lang) + "\n" + anchor)
    open(p, "w", encoding="utf8").write(s)
    print("updated", name)
