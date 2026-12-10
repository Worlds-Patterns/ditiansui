"""名人命盘：把 figures_charts.json + zh_desc.json + author_notes.json 合成站点用的 data/figures.json。
usage: python export_site.py SITE_DIR"""
import json, sys, os
H = os.path.dirname(os.path.abspath(__file__))
ch = json.load(open(os.path.join(H, "figures_charts.json"), encoding="utf-8"))
zh = json.load(open(os.path.join(H, "zh_desc.json"), encoding="utf-8"))
raw = {r["name_zh"] if r.get("name_zh") else r["name"]: r for r in json.load(open(os.path.join(H, "figures_raw.json"), encoding="utf-8"))}
notes = json.load(open(os.path.join(H, "author_notes.json"), encoding="utf-8"))
out = []
for x in ch:
    r = raw.get(x["name"]) or next((v for v in raw.values() if v.get("name") == x["name_en"]), {})
    b = r.get("birth", {})
    out.append(dict(name=x["name"], en=x["name_en"], field=zh[x["name"]]["field"], what=zh[x["name"]]["what"], rel=zh[x["name"]]["rel"],
                    date=x["date"], julian=b.get("date_julian") or "", lunar=x.get("lunar") or b.get("lunar") or "", time=x.get("time") or "",
                    hour_certain=x.get("hour_certain"), death=x.get("death") or "", place=x.get("place") or "", sex=x.get("sex"),
                    pillars=x["pillars"], luck=x["luck"], forward=x["luck_forward"], start=x["luck_start_age"],
                    near_term=x["near_term"], sources=x.get("sources", [])))
json.dump(dict(figures=out, author_notes=notes), open(os.path.join(sys.argv[1], "data", "figures.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(out), sum(1 for o in out if o["julian"]), sum(1 for o in out if len(o["pillars"]) == 4))
