# 结构化知识：从已复盘的《滴天髓阐微》命例起步（试做）

按「四个系统 / 六层 / 八种知识对象」的架构说明搭的第一块：先把最确定的一层做实，再往上叠。
公开站上已有三处用到这里的东西：命例复盘汇总页的卡片墙、「对照命例」页、「结构化知识（试做）」页。

## 文件

| 文件 | 内容 | 认识类型 |
|---|---|---|
| `facts.py` | 确定性事实层（L1–L2）：十神、藏干、干合干冲、六冲六合、三合三会、半合拱合、刑害、通根、透干。只查表，不判强弱格局用神；不设任何力量权重 | mathematical / conventional |
| `claims.py` | 从原批里按句式抽出能机器核对的断言（冲、合、三合三会、「无某行」），给出四种结果：satisfied / not_satisfied / unknown / conflicting | textual_claim |
| `build_cases.py` | 把站上 144 个已复盘命例组装成 `cases.jsonl` | — |
| `cases.jsonl` | 每例一行：`input`（四柱、性别、核定大运）· `facts` · `claims_checked` · `observations`（书载生平，逐字引文）· `luck_judgements`（复盘第 4 段各段大运的吉/平/凶）· `summary` | 各段自带 `_epistemic` |
| `drafts/cards.json` | 卡片初稿（含 obs） | modern_interpretation（草稿） |
| `drafts/cards-reviewed.json` | 卡片文字逐条对照原批与复盘复核后的版本（who / height / tier / life / 特别标出 / 大运分段）；站点 `data/fupan-cards.yml` 即此 | modern_interpretation（模型复核，待作者过目） |
| `graphs.py` | 推理图（L3–L5）的核对：原批引文逐字、复盘引文逐字、premises 只指向本例步骤、structural 步骤对着事实层重算 | — |
| `graphs-checked.jsonl` | 核对后的推理图：`author_stated`（原批步骤，九类）/ `rules` / `reconstructed`（复盘补出）/ `modern`（现代类比）/ `yongshen` / `differs` / `open_questions` | 分层标明 |
| `rules-raw.json`、`graphs-flagged.json`、`graphs-stats.json` | 各例提炼的规则（未归并）、复核不符的步骤、统计 | — |
| `similar.py` | 相似盘面：把四柱换成以日干为原点的十神坐标比较；另按「同日干同季 / 同日干同月令 / 月柱日柱同 / 四柱全同」分层，标出大运所走的方 | modern_interpretation（度量是建模选择） |
| `similar-pairs.json`、`similar-levels.json` | 上面两种比较的结果 | — |
| `pairs.py` | 书中成对比较的命例：22 组人工挑出（引文逐字核对），差几个字、大运是否相同由程序算；另找出相差不超过两字而书中没明说的 5 组。写站点的 `data/duizhao.yml` | textual_claim + 计算 |
| `figures_pillars.js` | 名人库排盘：用站点 `bazi.js` 的历法算四柱与大运；儒略历日期先换算；不知时刻不排时柱，交节当天标「临界」 | mathematical / conventional |
| `examples/DTS-04-01.yaml` | 手工搭的推理图样板 | — |

重新生成：

```
python3 facts.py && python3 build_cases.py <站点仓库> && python3 similar.py && python3 pairs.py <站点仓库>
python3 graphs.py <站点仓库> <推理图 json 所在目录>
```

## 已经核过的

- `facts.py` 自检：十神表对十个日干各是一个全排列；六冲相隔六位；六合两支序数和模 12 余 1；藏干共 28 个。
- `observations` 与卡片的每条原批引文都是原批的逐字连续子串；大运分段里的干支都在该例核定大运列表内，无重复。
- 推理图：原批步骤与明说规则的引文逐字核对；复盘补出与现代类比的引文对复盘正文逐字核对（忽略 markdown 记号）。
- `figures_pillars.js` 用书中自带生日的两例回测：乾隆（康熙五十年八月十三日子时）、任铁樵自造（乾隆三十八年四月十八日辰时）四柱与核定大运都对得上。
- 「对照命例」里，书上说「只换一字」的 6 组，逐位比有 2 组确是一字，其余是两柱对调或换了时辰（时干随之而定）。

## 试做中看到的

- 任铁樵说「无某行」时，至少一部分不计藏干：抽到的「无某」里，字面无、藏干有的占多数（如乾隆造「五行无土」而午中藏己）。约定要先定下来，规则才写得成。
- 书中 21·01 / 21·02 一组，原批说「只因前造运行西北，此造运走东南」；程序按地支方位算出两人前六步大运为「北北北西西西」与「东东南南南西」，与原批一致。
- 复盘对 807 步大运的吉平凶判断，按日主五行 × 大运方位数一遍，木日主走西方金运多判凶、走南方火运多判吉。这是口径，不是检验：结局在先、判断在后，例子是书作者挑的。

## 还没做的

- 推理图在陆续拆，规则还没有跨例归并成规则库（同一条规则在不同例里的说法要合并、编号、记证据）。
- 断言抽取只覆盖最规整的几种句式；旺衰、通根、透干、得令失令之类的说法还靠推理图里的 structural 步骤。
- 名人库：生辰资料在收集，要逐条核来源、历法与时刻可靠性后才排盘；只收已故的历史人物。
- 卡片文字、`tier`、大运吉凶三分、推理图的拆法，都还没经作者逐条确认。
