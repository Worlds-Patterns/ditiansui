"""名人生辰 → 排盘输入。规则写在这里，结果在 figures.json。
- 日期一律用公历（1582 年以前为外推公历；资料里儒略历日期已由资料整理时换算并核对）。
- 时区：1900 年以前按出生地经度取地方平时（经度 / 15）；1900 年以后西方按经度取整到小时（近似当时的标准时）；中国用北京时间（东八区）。
  时区只影响交节判断（年柱、月柱），时柱按记载的钟表时间或时辰。
- 只知年份的不排盘；不知时刻的不排时柱。
- 时柱可靠性：记载到分钟的照用；只到时辰的（如「午时」）时柱确定；「约某时」离时辰交界不到 45 分钟的，时柱标「不定」。
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
FEMALE = {"玛丽·居里", "阿达·洛芙莱斯", "埃米·诺特", "格蕾丝·霍珀", "吴健雄"}
CHINA = ("China", "中国", "州", "县", "浙江", "湖南", "江苏", "上海", "福建", "四川", "湖北")
rows = json.load(open(os.path.join(HERE, "figures_raw.json"), encoding="utf-8"))
out = []
for r in rows:
    b = r["birth"]
    g = b.get("date_gregorian")
    zh = any(k in (b.get("place") or "") for k in CHINA) or bool(b.get("lunar"))
    y = int(g[:4]) if g else None
    lon = b.get("lon")
    if zh: tz = 8.0 if (y and y >= 1912) else (lon / 15 if lon else 8.0)
    elif y and y >= 1900 and lon is not None: tz = float(round(lon / 15))
    else: tz = lon / 15 if lon is not None else 0.0
    t = b.get("time_local")
    prec = b.get("time_precision") or ""
    hour_ok = None
    if t:
        hh, mm = map(int, t.split(":"))
        mins = hh * 60 + mm
        dist = min(abs(mins - (k * 120 + 60)) for k in range(-1, 13))   # 离奇数整点（时辰交界）的分钟数
        hour_ok = "shichen" in prec or "minute" in prec or "hour-as" in prec or "half-hour" in prec or dist >= 45
    out.append(dict(name=r["name_zh"], name_en=r["name"], desc=r.get("desc", ""), date=g, calendar="gregorian", time=t, tz=round(tz, 3), lon=lon,
                    sex="女" if r["name_zh"] in FEMALE else "男", time_precision=prec, time_reliability=b.get("time_reliability"),
                    hour_certain=hour_ok, lunar=b.get("lunar", ""), death=r.get("death"), sources=r.get("sources", []), place=b.get("place")))
json.dump(out, open(os.path.join(HERE, "figures.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(out), "figures;", sum(1 for x in out if x["date"]), "with full date;", sum(1 for x in out if x["time"]), "with time")
