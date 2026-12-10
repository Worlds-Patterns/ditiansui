# 结构化知识：从已复盘的《滴天髓阐微》命例起步（试做）

按「四个系统 / 六层 / 八种知识对象」的架构说明搭的第一块：先把最确定的一层做实，再往上叠。
这里的东西都还没有上公开站。

## 现在有什么

| 文件 | 内容 | 认识类型 |
|---|---|---|
| `facts.py` | 确定性事实层（L1–L2）：十神、藏干、干合干冲、六冲六合、三合三会、半合拱合、刑害、通根、透干。只查表，不判强弱格局用神；不设任何力量权重 | mathematical / conventional |
| `claims.py` | 从原批里抽出能机器核对的断言（冲、合、三合三会、「无某行」），对着事实层给出四种结果：satisfied / not_satisfied / unknown / conflicting | textual_claim |
| `build_cases.py` | 把站上 144 个已复盘命例组装成 `cases.jsonl` | — |
| `cases.jsonl` | 每例一行：`input`（四柱、性别、核定大运）· `facts` · `claims_checked` · `observations`（书载生平，逐字引文）· `luck_judgements`（复盘第 4 段各段大运的吉/平/凶）· `summary` | 各段自带 `_epistemic` |
| `claims-flagged.md` | 核对结果里需要人看的条目 | — |
| `drafts/cards.json` | 汇总页卡片用的精炼稿（who / height / tier / life / 特别标出精炼版 / 大运分段 / obs），**草稿，待作者审** | modern_interpretation（草稿） |
| `examples/DTS-04-01.yaml` | 手工搭的一个推理图样板：`author_stated` / `reconstructed` / `modern_interpretation` 三层分开，规则带 `formalized` 与 `pending` | — |

重新生成：`python3 facts.py && python3 build_cases.py <站点仓库路径>`

## 已经核过的

- `facts.py` 自检：十神表对十个日干各是一个全排列；六冲相隔六位；六合两支序数和模 12 余 1；藏干共 28 个。
- `observations` 的每条引文都是原批的逐字连续子串（144 例、程序核对，0 条不符）；大运分段里的干支都在该例核定大运列表内，无重复。
- 原批里按现有句式抽到 37 条可核对断言：26 条与盘面相符，2 条需人工读，9 条标为 conflicting（见 `claims-flagged.md`）。

## 试做中看到的一件事

按现有句式抽到原批 12 次说「五行无某」「四柱无某」「局中无某」：5 次连藏干里也没有，7 次是字面无、藏干里有（如乾隆造「五行无土」而午中藏己）。
也就是说任铁樵说「无」时，至少有一部分不计藏干里的非本气。这类约定要先定下来，规则才写得成。

## 还没做的

- 断言抽取只覆盖最规整的几种句式（37 条），旺衰、通根、透干、得令失令之类的说法还没抽。
- `observations` 的白话转述、`tier`（人生结局分档）、大运吉凶三分，都是草稿，没有经作者确认。
- 推理图只有一个样板；规则库（Rule）、各书的 Rule Profile、概念页都还没有。
- 站上是 144 篇复盘；架构说明里说 145 例，差的一例待确认。
