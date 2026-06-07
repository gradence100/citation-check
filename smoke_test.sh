#!/usr/bin/env bash
# Citation Check smoke test
# Run: bash smoke_test.sh
# Expect: ALL TESTS PASSED

set -u
PASS=0
FAIL=0

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
CHECKER="$SCRIPT_DIR/citation_check.py"

assert_contains() {
    local label="$1" expected="$2" output="$3"
    if echo "$output" | grep -Fq "$expected"; then
        echo "  [PASS] $label"
        PASS=$((PASS + 1))
    else
        echo "  [FAIL] $label (expected: $expected)"
        echo "    got: $(echo "$output" | head -3 | tr '\n' ' ')"
        FAIL=$((FAIL + 1))
    fi
}

echo "=== Citation Check smoke test ==="
echo ""

# Test 1: Demo input
OUTPUT=$(python3 "$CHECKER" "$SCRIPT_DIR/demo-input.md" 2>&1)
assert_contains "demo-input: detects 4 issues" "可疑来源缺失项: 4" "$OUTPUT"

# Test 2: JSON mode
OUTPUT=$(python3 "$CHECKER" "$SCRIPT_DIR/demo-input.md" --json 2>&1)
assert_contains "JSON mode: issues_count=4" '"issues_count": 4' "$OUTPUT"

# Test 3: File not found
OUTPUT=$(python3 "$CHECKER" /tmp/nonexistent_cc_file.md 2>&1)
assert_contains "file not found: exit message" "文件不存在" "$OUTPUT"

# Test 4: Clean file (no issues)
TMPFILE=$(mktemp /tmp/cc_smoke_XXXXXX.md)
echo "This is a normal sentence without any claims." > "$TMPFILE"
echo "Another normal line with [reference](https://example.com)." >> "$TMPFILE"
OUTPUT=$(python3 "$CHECKER" "$TMPFILE" 2>&1)
assert_contains "clean file: 0 issues" "可疑来源缺失项: 0" "$OUTPUT"
assert_contains "clean file: all clear" "未发现明显缺来源" "$OUTPUT"
rm -f "$TMPFILE"

echo ""
echo "=== Result: $PASS passed, $FAIL failed ==="
if [ "$FAIL" -gt 0 ]; then
    exit 1
fi
