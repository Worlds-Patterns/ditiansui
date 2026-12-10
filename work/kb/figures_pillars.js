// 名人库排盘：读 figures.json（生日、历法、时刻、经度），用站点的历法代码算四柱。
// 用法：node figures_pillars.js <站点仓库路径> <figures.json>   → 标准输出 JSON
// 约定：1582-10-15 之前或标明 julian 的日期按儒略历读入，换成儒略日数再算；
//       出生时刻按当地钟表时间；没有标准时区的年代用地方平时（经度 / 15 小时）。
//       不知道时刻的不排时柱；离交节不到 0.6°（约半天多）的标「临界」，年柱或月柱可能差一位。
const path = require("path"), fs = require("fs");
const B = require(path.join(process.argv[2], "docs/assets/js/bazi.js"));
const jdnJulian = (y, m, d) => { const a = Math.floor((14 - m) / 12), yy = y + 4800 - a, mm = m + 12 * a - 3; return d + Math.floor((153 * mm + 2) / 5) + 365 * yy + Math.floor(yy / 4) - 32083; };
const fromJdn = (J) => { const a = J + 32044, b = Math.floor((4 * a + 3) / 146097), c = a - Math.floor(146097 * b / 4), d = Math.floor((4 * c + 3) / 1461), e = c - Math.floor(1461 * d / 4), m = Math.floor((5 * e + 2) / 153);
  return [100 * b + d - 4800 + Math.floor(m / 10), m + 3 - 12 * Math.floor(m / 10), e - Math.floor((153 * m + 2) / 5) + 1]; };
const rows = JSON.parse(fs.readFileSync(process.argv[3], "utf8"));
const out = rows.map((r) => {
  let [y, m, d] = r.date.split("-").map(Number);
  if (r.date.startsWith("-")) { const p = r.date.slice(1).split("-").map(Number); y = -p[0]; m = p[1]; d = p[2]; }
  const julian = r.calendar === "julian";
  const g = julian ? fromJdn(jdnJulian(y, m, d)) : [y, m, d];
  const known = r.time != null && r.time !== "";
  const [hh, mi] = known ? r.time.split(":").map(Number) : [null, 0];
  const tz = r.tz != null ? r.tz : (r.lon != null ? r.lon / 15 : 0);
  const p = B.pillars(g[0], g[1], g[2], hh, mi, tz);
  const pillars = [p.year, p.month, p.day].map(B.name).concat(known ? [B.name(p.hour)] : []);
  // 不知时刻时，当天 0 点与 24 点的月柱、年柱是否一致
  let edge = p.toTerm < 0.03;
  if (!known) { const a = B.pillars(g[0], g[1], g[2], 0, 1, tz), b = B.pillars(g[0], g[1], g[2], 22, 59, tz); edge = B.name(a.month) !== B.name(b.month) || B.name(a.year) !== B.name(b.year); }
  // 起运：到下一个（顺排）或上一个（逆排）节的天数 / 3
  const fwd = (p.year[0] % 2 === 0) === (r.sex === "男");
  const jd0 = B.jdn(g[0], g[1], g[2]) - 0.5 + ((known ? hh + mi / 60 : 12) - tz) / 24;
  const target = ((p.mIdx + (fwd ? 1 : 0)) * 30 + 315) % 360;
  let lo = fwd ? jd0 : jd0 - 33, hi = fwd ? jd0 + 33 : jd0;
  const ahead = (jd) => ((B.sunLongitude(jd) - target + 540) % 360) - 180;   // <0 未到，>=0 已过
  for (let k = 0; k < 50; k++) { const mid = (lo + hi) / 2; (ahead(mid) >= 0 ? (hi = mid) : (lo = mid)); }
  const days = Math.abs(lo - jd0);
  const luck = []; let s = p.month[0], b2 = p.month[1];
  for (let k = 0; k < 8; k++) { s = (s + (fwd ? 1 : 9)) % 10; b2 = (b2 + (fwd ? 1 : 11)) % 12; luck.push(B.STEMS[s] + B.BRANCHES[b2]); }
  return Object.assign({}, r, { gregorian: g.join("-"), pillars, luck, luck_forward: fwd, luck_start_age: Math.round(days / 3 * 10) / 10, near_term: edge, to_term_deg: Math.round(p.toTerm * 100) / 100 });
});
process.stdout.write(JSON.stringify(out, null, 1));
