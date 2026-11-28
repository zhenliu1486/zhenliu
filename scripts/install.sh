#!/usr/bin/env bash
# install.sh — 安装 persona-hub 与人物库到宿主 skills 目录。
#
# 用法：
#   bash scripts/install.sh                 自动选第一个已存在的宿主目录
#   bash scripts/install.sh --dir <目录>    指定目标
#   bash scripts/install.sh --list-hosts    只列出候选
#
# 装什么：
#   skills/persona-hub/  →  <目标>/persona-hub/
#   personas/*/          →  <目标>/<人物 id>/
# 装完自动扫描本机已安装人物，生成 registry.local.json，再跑一次体检。

set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET=""

hosts=(
  "$HOME/.doubao/agent_mode/workspace/.user_skills"
  "$HOME/.claude/skills"
  "$HOME/.openclaw/skills"
  "$HOME/.agents/skills"
)

while [ $# -gt 0 ]; do
  case "$1" in
    --dir) TARGET="${2:-}"; shift 2 ;;
    --list-hosts)
      for h in "${hosts[@]}"; do
        [ -d "$h" ] && echo "存在  $h" || echo "未建  $h"
      done
      exit 0 ;;
    -h|--help) sed -n '2,14p' "$0"; exit 0 ;;
    *) echo "未知参数: $1" >&2; exit 2 ;;
  esac
done

if [ -z "$TARGET" ]; then
  for h in "${hosts[@]}"; do
    if [ -d "$h" ]; then TARGET="$h"; break; fi
  done
fi
if [ -z "$TARGET" ]; then
  TARGET="${hosts[3]}"
  echo "没有找到现成的宿主目录，将创建 $TARGET"
  mkdir -p "$TARGET"
fi

[ -d "$ROOT/skills/persona-hub" ] || { echo "找不到 skills/persona-hub" >&2; exit 2; }

echo "→ 目标：$TARGET"
mkdir -p "$TARGET"
rm -rf "$TARGET/persona-hub"
cp -R "$ROOT/skills/persona-hub" "$TARGET/persona-hub"
mkdir -p "$TARGET/persona-hub/library"

# 仓库级 catalog 带着人物清单一起装；安装后路径按 SKILL.md 同级解析
if [ -f "$ROOT/library/catalog.json" ]; then
  cp "$ROOT/library/catalog.json" "$TARGET/persona-hub/library/catalog.json"
fi
if [ -f "$ROOT/library/INDEX.md" ]; then
  cp "$ROOT/library/INDEX.md" "$TARGET/persona-hub/library/INDEX.md"
fi

n=0
for p in "$ROOT"/personas/*/; do
  [ -d "$p" ] || continue
  id="$(basename "$p")"
  rm -rf "$TARGET/$id"
  cp -R "$p" "$TARGET/$id"
  n=$((n + 1))
done

echo "✓ 已装：persona-hub + $n 位人物"

python3 "$TARGET/persona-hub/scripts/persona_hub.py" \
  scan --root "$TARGET" --out "$TARGET/persona-hub/library/registry.local.json" \
  || echo "! 索引扫描失败，进会话后可手动跑 scan"

python3 "$TARGET/persona-hub/scripts/persona_hub.py" doctor \
  || echo "! 体检有 ✗，先修再发布"

echo
echo "用法：说「用松下幸之助的视角看这件事」「库里有哪些人」。"
