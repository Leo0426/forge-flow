#!/usr/bin/env bash
# Run in the observer's terminal. Only the verdict is written to stdout.
set -eu

if [ "$#" -lt 3 ]; then
  printf '用法: bash %s 正常结果 确切症状 操作步骤 [后续步骤...]\n' "$0" >&2
  exit 2
fi

expected=$1
symptom=$2
shift 2

unknown() {
  printf 'RESULT=unknown\n'
  exit 2
}

for instruction in "$@"; do
  printf '%s\n完成请按 Enter，无法完成请输入 ?。\n' "$instruction" >&2
  IFS= read -r confirmation || unknown
  [ -z "$confirmation" ] || unknown
done

printf 'red   观察到症状「%s」\ngreen 观察到正常结果「%s」\n其他或无法判断请输入 unknown。\n' "$symptom" "$expected" >&2
IFS= read -r verdict || unknown
case "$verdict" in
  red)   printf 'RESULT=red\n'; exit 1 ;;
  green) printf 'RESULT=green\n'; exit 0 ;;
  *)     unknown ;;
esac
