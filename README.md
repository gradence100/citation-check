# Citation Check

轻量断言与来源完整性检查工具，零额外依赖。

## 为什么做这个工具
我自己写笔记、整理文档、准备开源项目 README 时，经常发现里面随手写了很多「研究表明」「数据显示」「据统计」后面直接跟着百分比，却忘了补来源。这类无出处的断言看多了，自己后来回头看都不敢信。

市面上的链接校验工具主要检查 URL 本身能不能访问，但不会帮你发现「明明说出了一个观点，却完全没附来源」的问题。Citation Check 就补这个缺口。

## 它能做什么
- 扫描单个 Markdown 或普通文本文件
- 支持整个目录批量扫描 md/txt/rst 文件
- 自动找出疑似空泛断言的句子
- 自动找出裸数据点（百分比、数字+万/亿）
- 检查该行是否已经附带引用链接/年份引用/编号引用
- 输出命令行检查清单，或直接生成可读的 HTML 报告

纯 Python3 标准库运行，不需要装任何第三方包。

## 快速开始
检查单个文件：
```bash
python3 citation_check.py demo-input.md
```

检查整个目录：
```bash
python3 citation_check.py .
```

输出美观的 HTML 报告：
```bash
python3 citation_check.py demo-input.md --html report.html
```

JSON 输出模式方便接入后续流水线：
```bash
python3 citation_check.py demo-input.md --json
```

输出示例：
```
Citation Check - demo-input.md
总行数: 7  可疑来源缺失项: 4
============================================================
[WARN] 第 5 行
  内容片段: 研究表明，80% 的项目文档会在发布 2 年后链接失效。
  -> 检测到可疑断言词: 研究表明
  -> 缺乏引用
```

## 适用场景
- 个人研究笔记发布前自查
- 开源项目 README 质量自检
- 小组协作文档的引用规范检查
- 避免正式内容里混入太多没有出处的断言

## English 支持

从 2026-06-07 版本开始支持英文常见空泛断言模式检测，
包括 Studies show / Research indicates / According to / Data shows / Experts say 等 11 种模式。
大小写不敏感，首字母大写时也能正常识别。

## 和 Source Check 的关系
这个项目和现有项目 Source Check 是互补关系：
- Source Check 侧重「已经给出的外部链接是否仍然有效」
- Citation Check 侧重「文档里有没有说出了一个观点，却根本不给来源」

两者一起用，文档的来源可信度检查就完整多了。
