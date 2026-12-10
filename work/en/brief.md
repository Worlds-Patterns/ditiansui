# Translation brief: case reviews of 《滴天髓阐微》 into English

You are translating Chinese essays ("case reviews", 复盘) into English. Each essay analyses one
birth chart from a Qing-dynasty book on *bazi* (four pillars), 任铁樵's 《滴天髓阐微》. The essays
were written by a modern author who explains the book's reasoning with software-engineering
metaphors. They are published on a research site whose readers are AI researchers: technically
minded, curious, with no Chinese and no background in the subject. The site presents the
material as a hand-built symbolic rule system and does not claim that it predicts anything.

## Files

- Source: `tone/cases/CC-NN.md` (read-only).
- Write: `en/cases/CC-NN.md` (create with the Write tool). Nothing else may be created or changed.

## Structure: mirror the source exactly

- Line 1 `## …` is the chart's title. Line 2 `### 滴天髓经典案例复盘录：…` is the review's subtitle.
  Line 3 is blank. Then six sections.
- Translate line 1 as `## <English title>` and line 2 as `### Case review: <English subtitle>`.
- **The six section heading lines must be copied unchanged, in Chinese, character for character**
  (for example `**1. 原批判断逻辑：**`, `**2. 八字原局核心做功方式**`). The site's renderer finds
  the sections by these Chinese names and prints the English names itself. Do not translate,
  reformat or renumber these six lines.
- Keep the Markdown as it is: the same paragraphs, bullets, nesting and indentation, numbered
  lists, bold spans, code spans, block quotes, arrows (➔). One source paragraph or bullet becomes
  one English paragraph or bullet, in the same order.

## What to write

- Translate completely, sentence by sentence. Do not summarise, skip, merge or add.
- Plain modern English, the register of a careful technical blog. Short sentences are fine.
- Keep the author's engineering metaphors (deadlock, failover, cooling loop, patch, single point
  of failure, and so on) and use the normal English term. English technical words already in the
  source stay as they are.
- The Chinese was recently edited to remove hype. Do not put it back: no added intensifiers
  ("extremely", "perfectly", "absolutely", "fatal" where the source has none), no exclamation
  marks unless the source has one.
- The essays state what the book and the author judge to be favourable or unfavourable. Translate
  these as their judgements, without endorsing and without adding hedges of your own.
- Do not add explanations, footnotes or translator's notes. The one exception is a short gloss
  in square brackets, at most a few words, where an allusion or an official title would
  otherwise mean nothing to the reader. Use it sparingly, once per term per essay.

## Stems, branches and pillars: never translate

The ten stems (甲乙丙丁戊己庚辛壬癸), the twelve branches (子丑寅卯辰巳午未申酉戌亥) and every
pair (丙申, 甲子 …) stay in Chinese characters, exactly as in the source, wherever they occur.
No pinyin, no animal names. Write "庚 metal", "子 water", "the 丙申 luck period", "the 午 month",
"子 clashes with 午", "卯 and 酉 clash". Every stem, branch and pair in a source sentence must
appear in the English sentence.

## Quotations from the book

The source quotes the book inside “ ” or 「 」. Translate the quotation into English inside
double quotation marks. If it is a short set phrase or maxim of twelve characters or fewer, give
the Chinese after it in parentheses the first time it appears in the essay:
"fire tempering autumn metal" (火炼秋金). Longer quotations are translated only.

## Titles (line 1)

Pattern: `## 庚 metal, mid-autumn chart (…)`. The first words say the day stem, its phase and the
season; the parenthesis translates the rest of the title plainly.
Seasons: 孟春 early spring, 仲春 mid-spring, 季春 late spring, 孟夏 early summer, 仲夏 midsummer,
季夏 late summer, 孟秋 early autumn, 仲秋 mid-autumn, 季秋 (深秋) late autumn, 孟冬 (初冬) early
winter, 仲冬 midwinter, 季冬 late winter.

## Terminology (fixed)

| Chinese | English |
|---|---|
| 八字 / 四柱 / 命造 / 造 / 局 | chart (四柱: four pillars) |
| 原局 | natal chart |
| 原批 / 批注 | the original commentary (Ren Tieqiao's) |
| 任铁樵 / 任氏 | Ren Tieqiao |
| 《滴天髓》 / 《滴天髓阐微》 | *Di Tian Sui* / *Ditiansui Chanwei* |
| 俗论 / 俗师 | the conventional reading / conventional practitioners |
| 日主 / 日元 / 身 | day master |
| 月令 / 提纲 | month branch (the season in command) |
| 大运 / 运 | luck period(s) |
| 流年 / 岁 | year (annual pillar) |
| 五行 | five phases: wood, fire, earth, metal, water |
| 气 | *qi* |
| 十神 | Ten Gods |
| 比肩 / 劫财 / 比劫 | Peer / Rob Wealth / Peers |
| 食神 / 伤官 / 食伤 | Eating God / Hurting Officer / output stars |
| 偏财 / 正财 / 财 | Indirect Wealth / Direct Wealth / Wealth |
| 七杀（煞） / 正官 / 官杀 | Seven Killings / Direct Officer / Officer and Killings |
| 偏印（枭） / 正印 / 印 | Indirect Seal (Owl) / Direct Seal / Seal |
| 羊刃（阳刃） | Yang Blade |
| 用神 / 喜神 / 忌神 / 功用神 | useful god / favourable god / unfavourable god / functional and useful gods |
| 病 / 药 | illness / remedy |
| 做功 | how the chart works; the work a chart does |
| 格局 / 格 | pattern |
| 身强（旺） / 身弱（衰） | strong / weak day master |
| 生 / 克 | generates / controls |
| 泄 / 制 / 化 | drains / restrains / transforms |
| 冲 / 合 / 刑 / 害 / 会 | clash / combine / punish / harm / meet (three branches of one direction or one frame) |
| 三合局 / 半合 / 拱 | three-branch frame / half frame / arch (two branches implying the third) |
| 通根 / 透（干） | is rooted in / appears among the stems |
| 长生 / 禄 / 帝旺 / 墓库 / 绝 | Long Life / Prosperity (禄) / Peak / Tomb-store / Extinction |
| 得令 / 失令 / 当令 | in season / out of season / in command |
| 从格 / 化格 / 专旺 | following pattern / transformation pattern / single-phase dominance |
| 调候 | climate adjustment |
| 通关 | bridging |
| 寒 暖 燥 湿 | cold, warm, dry, damp |
| 进气 / 退气 | advancing *qi* / retreating *qi* |
| 喜 / 忌 / 吉 / 凶 | favourable / unfavourable / good / bad |
| 不禄 | died |

Imperial careers: 县令 county magistrate; 州牧 department magistrate; 郡守 / 黄堂 prefect; 司马
sub-prefect; 观察 circuit intendant; 藩臬 provincial administration or judicial commissioner;
封疆 governor or governor-general; 翰苑 Hanlin Academy; 入泮 / 采芹 passed the entry-level exam;
乡榜 / 秋闱 provincial exam (*juren*); 进士 / 甲榜 / 春闱 metropolitan exam (*jinshi*); 科甲 the exam
degrees. If the source adds a modern comparison in parentheses, translate it as written.

A term without a settled English form (金神, 两气成象, 天覆地载 …) is translated literally with the
Chinese in parentheses at its first mention in the essay.

## Settled in the pilot (use these too)

- Relations between two branches or stems are written with an en dash: "the 子–午 clash", "the 申–辰 half frame",
  "the 乙–庚 combination". Scare quotes around a bare stem or branch (“子水”) are dropped: 子 water.
- A stem and a branch from different pillars written together in the source (庚申金, 壬亥水) stay adjacent:
  "庚申 metal", "壬亥 water".
- 水火既济 / 既济 "water and fire in completion"; 四正 "the four cardinal branches"; 泄秀 "drains its refined *qi*";
  破局 "breaks the impasse" (死锁 stays "deadlock"); 假神 / 真神 "false god" / "true god"; 三奇 "Three Wonders";
  拱贵 "arching nobility"; 各立门户 "each keeping its own house"; 儿能救母 "the child can rescue the mother";
  三会局 "three-branch meeting"; 生化有情 "generation and transformation with affinity"; 克功 "the work of control";
  刑妻克子 "harm to wife and children"; 内耗 "internal friction"; 金盖木头 "metal sits on top of wood";
  青云 "a steep rise"; 寒衿 "poor licentiate"; 助暴 "aiding its violence".
- Finished examples to imitate for layout and register: `en/cases/04-01.md` and `en/cases/05-01.md`
  (their sources are `tone/cases/04-01.md` and `tone/cases/05-01.md`). Read one pair before you start.

## Before you finish each file

- Lines 1–2 and the six Chinese heading lines are in place; the file has the same number of
  bullets and paragraphs as the source.
- No Chinese is left except stems, branches, pairs, the six heading lines, and Chinese given in
  parentheses after a translated phrase.
- Every stem/branch pair of the source appears in the English.

## Report

One line per file: `CC-NN: done` plus, only if any, the terms you had to coin beyond the table
and any sentence whose sense you were unsure of (quote it). Nothing else.
