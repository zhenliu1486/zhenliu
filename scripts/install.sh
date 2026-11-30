#!/usr/bin/env bash
# install.sh — 安装 zhenliu（人物 + 书的总路由）与库内人物到宿主 skills 目录。
#
# 用法：
#   bash scripts/install.sh                 更新所有已有 zhenliu 副本；一个都没有时装到默认宿主
#   bash scripts/install.sh --dir <目录>    只装到指定目录
#   bash scripts/install.sh --list-hosts    只列出候选
#
# 装什么：
#   skills/zhenliu/  →  <目标>/zhenliu/（含 library/ 与 books/）
#   personas/*/      →  <目标>/<人物 id>/
#
# 两条硬规则（都是踩出来的）：
#   1. 已有副本必须全部更新：只更新第一个宿主，其余会停在旧版，形成「三个版本并存」。
#   2. 旧名字 persona-hub 必须清掉：它和 zhenliu 触发词完全相同，会互相抢路由。

set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET=""
SKILL_NAME="zhenliu"
LEGACY_NAMES=("persona-hub")
BACKUP_ROOT="${ZHENLIU_INSTALL_BACKUP:-$HOME/.zhenliu-backups}"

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
        if [ -d "$h" ]; then
          [ -d "$h/$SKILL_NAME" ] && echo "存在  $h（已装 $SKILL_NAME）" || echo "存在  $h"
        else
          echo "未建  $h"
        fi
      done
      exit 0 ;;
    -h|--help) sed -n '2,16p' "$0"; exit 0 ;;
    *) echo "未知参数: $1" >&2; exit 2 ;;
  esac
done

[ -d "$ROOT/skills/$SKILL_NAME" ] || { echo "找不到 skills/$SKILL_NAME" >&2; exit 2; }

# 目标：--dir 优先；否则所有已有副本；再否则默认宿主
TARGETS=()
if [ -n "$TARGET" ]; then
  TARGETS=("$TARGET")
else
  for h in "${hosts[@]}"; do
    [ -d "$h/$SKILL_NAME" ] && TARGETS+=("$h")
  done
  if [ "${#TARGETS[@]}" -eq 0 ]; then
    for h in "${hosts[@]}"; do
      [ -d "$h" ] && { TARGETS=("$h"); break; }
    done
  fi
  if [ "${#TARGETS[@]}" -eq 0 ]; then
    TARGETS=("${hosts[0]}")
    echo "没有现成宿主目录，将创建 ${hosts[0]}"
  fi
fi

STAMP="$(date +%Y%m%d-%H%M%S)-$$"

install_into() {
  local target="$1"
  local n=0 b=0 id p d legacy host_slug
  mkdir -p "$target"
  host_slug="$(printf '%s' "$target" | sed 's|^/||; s|/|_|g')"

  # 清旧名字（备份而不是直接删，万一还要回看）
  for legacy in "${LEGACY_NAMES[@]}"; do
    if [ -e "$target/$legacy" ]; then
      mkdir -p "$BACKUP_ROOT/$STAMP/$host_slug"
      mv "$target/$legacy" "$BACKUP_ROOT/$STAMP/$host_slug/$legacy"
      echo "  🗑 旧名字 $legacy 已移出 → $BACKUP_ROOT/$STAMP/$host_slug/$legacy"
    fi
  done

  rm -rf "$target/$SKILL_NAME"
  cp -R "$ROOT/skills/$SKILL_NAME" "$target/$SKILL_NAME"
  mkdir -p "$target/$SKILL_NAME/library"

  # 仓库级清单带着人物与书一起装；安装后路径按 SKILL 同级解析
  [ -f "$ROOT/library/catalog.json" ] && cp "$ROOT/library/catalog.json" "$target/$SKILL_NAME/library/catalog.json"
  [ -f "$ROOT/library/INDEX.md" ] && cp "$ROOT/library/INDEX.md" "$target/$SKILL_NAME/library/INDEX.md"

  # 书库随路由一起装（书不是独立技能，只在这个 SKILL 里用）
  if [ -d "$ROOT/books" ]; then
    rm -rf "$target/$SKILL_NAME/books"
    cp -R "$ROOT/books" "$target/$SKILL_NAME/books"
  fi

  for p in "$ROOT"/personas/*/; do
    [ -d "$p" ] || continue
    id="$(basename "$p")"
    rm -rf "$target/$id"
    cp -R "$p" "$target/$id"
    n=$((n + 1))
  done

  for d in "$ROOT"/books/*/; do
    [ -d "$d" ] && b=$((b + 1))
  done

  echo "  ✓ $target ← $SKILL_NAME + $n 位人物 + $b 本书"

  python3 "$target/$SKILL_NAME/scripts/persona_hub.py" \
    scan --root "$target" --out "$target/$SKILL_NAME/library/registry.local.json" \
    || echo "  ! 索引扫描失败，进会话后可手动跑 scan"

  python3 "$target/$SKILL_NAME/scripts/persona_hub.py" doctor \
    || echo "  ! 体检有 ✗，先修再发布"
}

echo "→ 安装到 ${#TARGETS[@]} 个目录"
for t in "${TARGETS[@]}"; do
  echo "## $t"
  install_into "$t"
done

echo
echo "装好了。新开一轮对话，说「库里有哪些人」/「书库里有什么」验证。"
