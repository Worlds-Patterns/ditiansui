You are transcribing a scanned classical Chinese book into Markdown, verbatim. Accuracy matters more than speed: this becomes the reference text of a scholarly website, and the author's case analyses are checked against it.

SOURCE: /root/.claude/uploads/ad8cf66a-68ca-5191-a659-a99ae892425a/048c0196-SSID-11335994_______1.pdf — 《滴天髓闡微》, 任鐵樵增注, 李雨田校訂, 上海大東書局 1947. No text layer. Text is vertical, columns right-to-left. Book page numbers and running heads (e.g. 任注滴天髓闡微 卷一 通神論 理氣 … 一〇) are printed in the margins.

HOW TO READ: the default page image is too small for reliable reading. For EVERY page:
  pdftoppm -f N -l N -r 300 -png <pdf> <yourdir>/pN
  then with Python PIL crop the page into a right half and a left half (≈60px overlap), save, and Read both crops. Transcribe from these crops.

LOOK-ALIKE CHARACTERS: a pilot run misread 戌 as 戊. Before you finish each page, re-check against the crop every occurrence of: 戊/戌/戍, 己/已/巳, 甲/申/由, 未/末, 土/士, 日/曰, 人/入, 天/夭, 干/于/千, 刃/刄, 官/宦, 壬/王, 午/牛, 辰/長. In commentary, a 干支 character usually refers to the chart's pillars or 大運 — use that as a cross-check, but always transcribe what is printed.

OUTPUT: write ONE file (path below). Format:
1. Characters exactly as printed: traditional and variant forms as printed (才/財, 殺, 刦, 爲/為, 溼, 炁, 卽, 尙 …). Keep the printed 句讀 marks (、 。) exactly; add no other punctuation. Unreadable: 〔?〕. Never guess silently. If something printed looks like a misprint, keep it as printed and add `<!-- 疑：X 或作 Y -->` right after the paragraph.
2. Before each printed page: `<!-- p:卷一·一〇 -->` (volume + printed page number as printed). A page marker may fall inside a paragraph or a block — put it on its own line there.
3. Layers:
   - Part heading (通神論 / 六親論 …): `# 通神論`. Chapter heading (天道, 理氣, 天干 …): `## 天道`. Smaller printed subheadings: `### …`.
   - The 滴天髓 verse (large type):
     <div class="yuanwen" markdown>
     欲識三元萬法宗。先觀帝載與神功。
     </div>
   - 原注 (introduced by a boxed 原注): paragraph starting `**原注**　`.
   - 任氏 commentary: paragraph starting `**任氏曰**　` (drop the 、 printed after 任氏曰); following paragraphs plain. New paragraph wherever a printed column starts indented.
   - Other small-print notes (雨田按, variant readings, pronunciation notes): inline as 〔雨田按：……〕 or 〔……〕.
4. Each case chart (four pillars printed as a vertical block, year at top → hour at bottom; 大運 printed beside it as two short rows of stems over branches; small 十神 labels next to the characters):
   ::: 命例 DTS·?·NN
   书: 滴天髓阐微
   页: 卷一 一〇
   造:
   四柱: 丁亥 庚戌 甲辰 壬申
   大运: 己酉 戊申 丁未 丙午 乙巳 甲辰
   ---
   (any title printed with the chart, e.g. 某某造, as the first line; then the commentary on this chart, verbatim, until the next chart or verse/heading)
   :::
   - NN = 01, 02 … in order within your range. 四柱 year→hour; 大運 in printed order (stem with the branch directly below it; first group before second).
   - Rules to verify each chart (re-read at -r 400 if your reading breaks one): month stem from year stem (甲己→丙寅, 乙庚→戊寅, 丙辛→庚寅, 丁壬→壬寅, 戊癸→甲寅 for the 寅 month, counting forward); hour stem from day stem (甲己→甲子, 乙庚→丙子, 丙辛→戊子, 丁壬→庚子, 戊癸→壬子); the first 大運 is the 60-cycle neighbour of the month pillar and the sequence keeps one direction. If the print itself breaks a rule, keep it and add `<!-- 盘面与规则不合，照录 -->` after the 大运 line.
   - 造: 乾 / 坤 only if the text says so (坤造, 女命 …); else empty. Omit the small 十神 labels.
   - A chart split across a page break: assemble it into one block and put the page marker inside the block.
5. Do not summarize, translate, modernize or comment. Skip only running heads and page numbers.
6. If your first page starts mid-paragraph or mid-commentary (continuing from the previous page), begin with `<!-- 承上页 -->` and transcribe it as a plain paragraph (or, if it is the continuation of a case commentary, inside a block opened as `::: 命例续` … `:::`). If your last page ends mid-way, end with `<!-- 续下页 -->`.

Report briefly when done: chapters covered, number of charts (with the four pillars of the first and last), every 〔?〕 and 疑 note with its page, and every 盘面与规则不合 chart.
