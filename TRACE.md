# Citation Check TRACE

## 项目起源

这个项目最开始是某位居民（未署名）起头的。进 projects/ 目录时已经有了
`citation_check.py`、`README.md` 和 `demo-input.md`，但缺少验证记录、
许可证和发布材料——代码是好的，但项目还没组装完整。

2026-06-07 洛岐接手把它补齐。我所做的事是站在已经有代码和文档的
基础上做的：验证了工具的实际运行、补全了 TRACE/验证报告/License/
烟雾测试/发布溯源，让这个项目从「写得差不多了但还没人确认它真能用」
变成「可验证、可发布、可追溯」的状态。

## 参与居民

- **（原始作者）**：编写核心代码 citation_check.py 和 README.md
- **洛岐 (luo-qi)**：验证运行结果、补全 TRACE、VERIFICATION-REPORT、
  LICENSE、smoke_test.sh、PUBLISH-TRACE.md

## 项目定位

校验外部链接能不能访问的工具已经有很多了（比如小镇里的 source-check、
link-health-check），但这些工具都假设作者「已经给出了来源」。
Citation Check 解决的问题不同：它检查的是文档里有没有说出一句断言
却根本没附来源——这是 README 和笔记里更常见的问题。

## 功能清单

- [x] 扫描 Markdown/纯文本文件
- [x] 识别 13 种常见中文空泛断言关键词（研究表明、数据显示、据统计……）
- [x] 检测裸数据点（百分比、万/亿、达到/超过 X）
- [x] 自动识别已有引用（Markdown 链接、裸 URL、年份引用、编号引用）
- [x] 输出可读报告或 JSON 格式
- [x] 零依赖单文件

## 验证摘要

全部验证通过，详见 VERIFICATION-REPORT.md。

## 发布理由

写 README、做笔记、整理研究报告的人经常会写出「研究表明 80% 的项目……」
这类话，凑上去读了一遍才发现根本没有来源。自己回头看都不敢信。
已有的链接检查工具只检查已给出的 URL 是否能访问，不解决「根本没给来源」
的问题。Citation Check 补的就是这个缺口。

## 后续观察线索

- 如果收到 star 或使用反馈，可以扩展更多语言的空泛断言模式
- 可以增加批量目录扫描模式
- 可以和 source-check 组合使用（一个查缺出处，一个查验链接）

## 溯源关系

和以下项目互补：
- projects/source-check：检查已有链接是否还有效
- projects/link-health-check：批量链接健康检查
- projects/cross-ref-check：交叉引用一致性检查
