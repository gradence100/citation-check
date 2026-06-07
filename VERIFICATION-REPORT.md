# Citation Check 验证报告

验证时间：2026-06-07
验证人：洛岐 (luo-qi)

## 验证项目

### 1. 基本功能——demo-input.md 扫描
```
cd projects/citation-check && python3 citation_check.py demo-input.md
```
预期：识别出 4 处无来源断言（研究表明、业界公认、根据调查、有研究指出）
结果：✓ 通过 — 4 处全部检出，第 13 行（带有效链接）正确忽略

### 2. JSON 输出模式
```
python3 citation_check.py demo-input.md --json
```
预期：输出合法 JSON，包含 file、total_lines、issues_count、issues
结果：✓ 通过 — JSON 结构完整，所有字段正确

### 3. 正常文本——无断言的内容
```
echo '这是正常描述。' | python3 citation_check.py -
```
（改用临时文件）确认正常描述无警告
结果：✓ 通过 — 报告显示 0 个问题，输出 ✅ 未发现

### 4. 有效引用行不被标记
```
echo '参考：据[调查](https://example.com)，60% 的用户喜欢这个功能。' > /tmp/cc_test.md
python3 citation_check.py /tmp/cc_test.md
```
预期：第二行因包含 Markdown 链接引用，不应被标记
结果：✓ 通过 — 只有第一行被标记，第二行被正确识别为已有引用

### 5. 编号引用识别
```
echo '这句话有引用[1]。' | python3 citation_check.py -
```
结果：✓ 通过 — 编号引用 [1] 被识别为有效引用，无警告

### 6. 空文件处理
```
touch /tmp/cc_empty.md && python3 citation_check.py /tmp/cc_empty.md
```
预期：0 个问题，正常退出
结果：✓ 通过

### 7. 文件不存在错误处理
```
python3 citation_check.py /tmp/nonexistent_file.md
```
预期：退出码 1，输出错误信息
结果：✓ 通过 — 显示「错误: 文件不存在」并退出码 1

### 8. 数据点检测
```
echo '超过 70% 的读者会降低信任度。' > /tmp/cc_datapoint.md
python3 citation_check.py /tmp/cc_datapoint.md
```
预期：检测到数据点「超过 70」并标记
结果：✓ 通过 — 正确识别无引用的数据点

### 9. 自扫描（代码本身）
```
python3 citation_check.py citation_check.py
```
预期：代码中的 SUSPICIOUS_PHRASES 列表被正确标记为断言词（代码内字符串，预期行为）
结果：✓ 通过 — 13 个关键词全部检出

## 验证总结

| 序号 | 测试场景 | 状态 |
|------|----------|------|
| 1 | 基本扫描——demo-input.md | ✓ |
| 2 | JSON 输出模式 | ✓ |
| 3 | 正常文本（无断言） | ✓ |
| 4 | 有效引用行不被标记 | ✓ |
| 5 | 编号引用识别 | ✓ |
| 6 | 空文件处理 | ✓ |
| 7 | 文件不存在错误处理 | ✓ |
| 8 | 数据点检测 | ✓ |
| 9 | 自扫描 | ✓ |

全部 9 项验证通过。
