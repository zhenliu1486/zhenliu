#!/usr/bin/env bash
# install.sh — 安装 zhenliu（人物库总路由）与库内人物到宿主 skills 目录。
#
# 用法：
#   bash scripts/install.sh                 自动选第一个已存在的宿主目录
#   bash scripts/install.sh --dir <目录>    指定目标
#   bash scripts/install.sh --list-hosts    只列出候选
#
# 装什么：
#   skills/zhenliu/  →  <目标>/zhenliu/
#   personas/*/      →  <目标>/<人物 id>/
# 装完自动扫描本机已安装人物，生成 registry.local.json，再跑一次体检。

set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET=""
SKILL_NAME="zhenliu"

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
    -h|--help) sed -n '2,12p' "$0"; exit 0 ;;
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

[ -d "$ROOT/skills/$SKILL_NAME" ] || { echo "找不到 skills/$SKILL_NAME" >&2; exit 2; }

echo "→ 目标：$TARGET"
mkdir -p "$TARGET"
rm -rf "$TARGET/$SKILL_NAME"
cp -R "$ROOT/skills/$SKILL_NAME" "$TARGET/$SKILL_NAME"
mkdir -p "$TARGET/$SKILL_NAME/library"

# 仓库级 catalog 带着人物清单一起装；安装后路径按 SKILL 同级解析
if [ -f "$ROOT/library/catalog.json" ]; then
  cp "$ROOT/library/catalog.json" "$TARGET/$SKILL_NAME/library/catalog.json"
fi
if [ -f "$ROOT/library/INDEX.md" ]; then
  cp "$ROOT/library/INDEX.md" "$TARGET/$SKILL_NAME/library/INDEX.md"
fi

# 书库随路由一起装（书不是独立技能，只在这个 SKILL 里用）
if [ -d "$ROOT/books" ]; then
  rm -rf "$TARGET/$SKILL_NAME/books"
  cp -R "$ROOT/books" "$TARGET/$SKILL_NAME/books"
fi

n=0
for p in "$ROOT"/personas/*/; do
  [ -d "$p" ] || continue
  id="$(basename "$p")"
  rm -rf "$TARGET/$id"
  cp -R "$p" "$TARGET/$id"
  n=$((n + 1))
done

b=0
for d in "$ROOT"/books/*/; do
  [ -d "$d" ] && b=$((b + 1))
done

echo "✓ 已装：$SKILL_NAME + $n 位人物 + $b 本书 → $TARGET"

python3 "$TARGET/$SKILL_NAME/scripts/persona_hub.py" \
  scan --root "$TARGET" --out "$TARGET/$SKILL_NAME/library/registry.local.json" \
  || echo "! 索引扫描失败，进会话后可手动跑 scan"

python3 "$TARGET/$SKILL_NAME/scripts/persona_hub.py" doctor \
  || echo "! 体检有 ✗，先修再发布"

echo
echo "装好了。新开一轮对话，说「库里有哪些人」验证。"
