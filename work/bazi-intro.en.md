# What is bazi? A short introduction

**Bazi** (八字, "eight characters") is a traditional Chinese system that describes a person by the moment of their birth and then reasons about their life from that description. This page explains where it comes from and what the main books are. It does not claim that the system predicts anything.

## The data structure

The Chinese calendar labels years, months, days and two-hour periods with a repeating cycle of 60 names. Each name pairs one of 10 "stems" with one of 12 "branches". A birth time therefore becomes four pairs (year, month, day, hour), or eight characters. Two of the eight are determined by the others, so there are at most 518,400 distinct charts.

On top of this encoding sits a set of written rules: how the symbols support or oppose each other, which one counts as dominant, and what that is said to imply.

## Where and when it began

- **About 1250 BCE.** The 60-name cycle already appears on Shang-dynasty oracle bones from north-central China, where it is used to count days. It was a calendar tool long before it was used for fate.
- **Tang dynasty, around 800 CE.** The official Li Xuzhong (762–813) is the first person credited with reading fate from a birth date written in stems and branches. His method centred on the year.
- **10th century.** A figure known as Xu Ziping is traditionally credited with the form used today: four pillars, with the day stem standing for the person. Little is known about him, but the method still carries his name (*Ziping*).
- **13th to 19th centuries.** The method was written down, argued over and refined by scholars in the Song, Ming and Qing dynasties. Most of what survives is from this period.

## The main books

| Book | Date | What it is |
|---|---|---|
| *Yuanhai Ziping* 渊海子平 | Song, 13th c. (surviving editions are Ming) | The earliest systematic textbook |
| *Sanming Tonghui* 三命通会 | 1578 | An encyclopedia of earlier methods |
| *Di Tian Sui* 滴天髓 | Disputed; circulating by the Ming | A short theoretical poem, heavily commented on |
| *Ziping Zhenquan* 子平真诠 | 18th c. | A compact, rule-based treatment of chart types |
| *Ditiansui Chanwei* 滴天髓阐微 | Ren Tieqiao, born 1773 | A commentary on the *Di Tian Sui* with 512 worked cases |
| *Qianli Minggao* 千里命稿 | 1935 | A modern practitioner's casebook |

## Why an AI researcher might care

It is a large symbolic rule system built entirely by hand: a finite state space, explicit rules with exceptions, authors who disagree with each other, and hundreds of worked cases that show the reasoning step by step. That makes it a useful corpus for studying rule systems and case-based reasoning.

## What is not claimed

There is no good evidence that bazi predicts personality or life events. Controlled tests of comparable systems, such as Western astrology, have come out negative. The stems, branches and "five phases" are classification conventions, not physical quantities. This site studies the texts and the structure of the rules, and leaves the question of validity to empirical testing.
