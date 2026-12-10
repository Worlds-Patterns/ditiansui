# 对勘裁决 brief（滴天髓闡微，1947 大東書局本）

## What this is

We are transcribing a scanned book verbatim. The scan is the 底本 (authority):
`/root/.claude/uploads/ad8cf66a-68ca-5191-a659-a99ae892425a/048c0196-SSID-11335994_______1.pdf`
(no text layer; vertical print, columns read right to left; traditional characters with printed 句讀).

A transcription of some pages already exists (`out-AAA-BBB.md`, AAA–BBB are PDF page numbers).
A script compared it, character by character, with an independent e-text found online and listed
every difference in `collate-AAA-BBB.md`. Your job is to look at the scan at each listed spot and
decide what the print actually reads.

Neither side is trusted. The e-text is a modernised recension: it rewrites, drops and adds
sentences, and has many typos of its own. The transcription was made by reading page images and
can misread look-alike characters (戊/戌/戍, 己/已/巳, 壬/王, 天/夭, 未/末, 土/士, 日/曰, 干/千/于,
入/人, 刃/刄, 木/水/本, 官/宮, 子/予, 令/今, 比/此, 太/大, 微/徵, 傷/陽, 財/才, 生/主).
Do not decide by which reading "makes more sense" — decide by the ink. If the print has an
obvious typo, the transcription must keep the typo.

## Reading the collation file

Each line looks like:

    - [卷一·三三] …库逢冲则发者后人之谬也【录:墓｜参:暮】者坟墓之意库者木…

- `[卷一·三三]` is the printed page (卷 and page number) where the spot is.
- The text is shown **normalised**: simplified characters, punctuation removed. The transcription
  file itself is in traditional characters with punctuation; find the spot there by context.
- `录:` is what the transcription has, `参:` what the e-text has, `∅` means nothing there.
- Printed page → PDF page: 卷一·N is PDF page 50+N; 卷二·N is PDF page 142+N.
  Check the printed page number in the page's margin to confirm.

## Method

- Render with `pdftoppm -r 300 -f P -l P -png` (use 400–600 dpi crops when a glyph is still
  unclear), crop with PIL, and look at the image with the Read tool. Keep images in a new
  directory `/tmp/claude-0/s/399445708928/scratchpad/dts/vAAA/`.
- A page has roughly 13 columns; work out which column the context is in from its position in
  the transcription's text for that page, so you crop a few columns rather than whole pages.
- Several differences on one page can share one crop.
- Where `参` has extra text and `录` has `∅` (or the reverse), check whether the print has those
  characters at that spot. E-text additions are common; so are transcription eye-skips of a
  whole column — look carefully at column boundaries.
- While a crop is open, also read the two or three columns around the spot against the
  transcription. Fix any other misreading you see and list it under "其他改正".

## What to change

- If the transcription is wrong, fix it in place in `out-AAA-BBB.md` with the Edit tool:
  traditional characters and punctuation exactly as printed. Change nothing else — not the
  formatting, not the chart blocks' structure, not the comments.
- If the transcription is right, leave it.
- Chart blocks (`::: 命例`): if a difference touches a chart's 四柱 or 大运 line, verify the
  printed chart too and fix the header fields if they are wrong.
- Existing `<!-- 疑：… -->` comments and `〔?〕` marks inside your page range: look at each once
  at high resolution. If you can now read it with confidence, fix the text and update or remove
  the comment; otherwise leave it.

## Output

Write `/tmp/claude-0/s/399445708928/scratchpad/dts/verify-AAA-BBB.md`:

1. One line per collation entry, in the same order:
   `- [page] 录:X｜参:Y → 底本作 Z ｜ 裁决: 录是 / 参是 / 皆非 / 不可辨 ｜ 备注`
   (Z in traditional characters as printed.)
2. `## 已改正`: every edit made to the transcription file (page, before → after).
3. `## 其他改正`: misreadings found that were not in the collation list.
4. `## 底本疑误`: places where the print itself looks like a typo and the e-text (or context)
   suggests the intended reading — page, printed reading, suggested reading, one-line reason.
   These are not changed in the transcription.

Then report back briefly: counts per verdict, how many edits you made, the 其他改正 list, the
底本疑误 list, and anything you could not settle.
