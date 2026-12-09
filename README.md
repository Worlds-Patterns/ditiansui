# 滴天髓：结构化研读 / Di Tian Sui: A Structural Reading

把《滴天髓》作为一个前现代符号规则系统来研读：文献、结构与规则。中英双语。

Reading the *Di Tian Sui* as a pre-modern symbolic rule system: text, structure, and rules. Chinese and English.

属于 [Worlds Patterns](https://github.com/Worlds-Patterns) 古籍研究项目。

在线阅读：<https://sundekun.com/ditiansui/>

## 目录结构

```
docs/
  index.md          首页
  tongshen/         通神论
  liuqin/           六亲论
  guide/            写作指南与篇目模板
  about.md          关于
  method.md         方法与边界
  formal.md         形式结构
  *.en.md           英文版
formal/structure.py 形式结构断言的机器验证（CI 中运行）
mkdocs.yml          站点配置与导航
.github/workflows/  推送到 main 后自动构建并发布到 GitHub Pages
```

## 本地预览

```bash
pip install -r requirements.txt
mkdocs serve
```

## 许可

原文属公有领域；本仓库撰写的释义与按语采用 CC BY-NC-SA 4.0。
