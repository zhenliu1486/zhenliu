#!/usr/bin/env python3
"""persona_hub.py — 人物库的索引与体检工具。

子命令：
    catalog                重建 library/catalog.json 与 library/INDEX.md（读仓库 personas/ 与 books/）
    scan                   扫描本机已安装的人物，生成 library/registry.local.json
    doctor                 体检：缺文件、id 重复、not_for 不足、描述超长、绝对路径
    recommend "<问题>"     按关键词给 1–3 个候选人物（命令行用，不替代运行时判断）

用法：
    python3 scripts/persona_hub.py catalog
    python3 scripts/persona_hub.py scan --root ~/.claude/skills --root ~/work/zhenliu/personas
    PERSONA_HUB_ROOTS="~/.claude/skills:~/.agents/skills" python3 scripts/persona_hub.py scan
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = Path(__file__).resolve().parents[3]
PERSONAS_DIR = REPO_ROOT / "personas"
BOOKS_DIR = (REPO_ROOT / "books") if (REPO_ROOT / "books").is_dir() else (SKILL_DIR / "books")
LIB_DIR = (REPO_ROOT / "library") if PERSONAS_DIR.is_dir() else (SKILL_DIR / "library")

DEFAULT_ROOTS = [
    "~/.doubao/agent_mode/workspace/.user_skills",
    "~/.claude/skills",
    "~/.openclaw/skills",
    "~/.agents/skills",
]

ABS_PATH = re.compile(r"(/Users/[^\s/`)]+/|/home/[^\s/`)]+/)")
DESC_HARD = 300
LINES_SOFT = 350


# ---------------------------------------------------------------- 基础读取

def read_frontmatter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8", errors="replace")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.DOTALL)
    if not m:
        return {}
    data, key = {}, None
    for line in m.group(1).split("\n"):
        km = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if km and not line.startswith(" "):
            key = km.group(1)
            val = km.group(2).strip()
            data[key] = "" if val in ("|", ">", "|-", ">-") else val.strip("\"'")
        elif key and line.startswith(" "):
            data[key] = (data[key] + " " + line.strip()).strip()
    return data


def split_list(s: str) -> list[str]:
    """frontmatter 里的列表写成「甲、乙、丙」，按中文顿号/分号拆开。"""
    return [x.strip() for x in re.split(r"[、；;]", s or "") if x.strip()]


def display_path(p: Path) -> str:
    """把本机绝对路径写成 ~/…，不把家目录写进可提交文件。"""
    try:
        home = str(Path.home())
        s = str(p.resolve())
        if s.startswith(home):
            return "~" + s[len(home):]
        return s
    except Exception:
        return str(p)


def resolve_persona_dir(p: dict) -> Path:
    """catalog 里存仓库相对路径；安装后与人物包同级。三处依次找。"""
    raw = p.get("path", "")
    candidates = []
    if raw.startswith("~"):
        candidates.append(Path(os.path.expanduser(raw)))
    else:
        candidates.append(REPO_ROOT / raw)
        candidates.append(SKILL_DIR.parent / p.get("id", ""))
    for c in candidates:
        if c and c.is_dir():
            return c
    return candidates[0]


def load_persona(pdir: Path, source: str = "repo") -> dict | None:
    skill = pdir / "SKILL.md"
    if not skill.exists():
        return None
    fm = read_frontmatter(skill)
    manifest = {}
    pj = pdir / "persona.json"
    if pj.exists():
        try:
            manifest = json.loads(pj.read_text(encoding="utf-8"))
        except Exception as exc:
            print(f"! {pdir.name}/persona.json 解析失败：{exc}", file=sys.stderr)

    pid = manifest.get("id") or pdir.name
    entry = {
        "id": pid,
        "display_name": manifest.get("display_name") or fm.get("name") or pdir.name,
        "version": manifest.get("version", "0.0.0"),
        "summary": manifest.get("summary") or (fm.get("description", "")[:40]),
        "domains": manifest.get("domains", []),
        "best_for": manifest.get("best_for", []),
        "not_for": manifest.get("not_for", []),
        "triggers": manifest.get("triggers", []),
        "era": manifest.get("era", ""),
        "status": manifest.get("status", "active"),
        "verification": manifest.get("verification", {}),
        "stats": manifest.get("stats", {}),
        "entry": manifest.get("entry", "SKILL.md"),
        "casebook": manifest.get("casebook", "references/casebook.md"),
        "voice": manifest.get("voice", "references/voice.md"),
        "source": source,
        "path": display_path(pdir),
        "has_persona_json": bool(manifest),
    }
    return entry


# ---------------------------------------------------------------- catalog

def collect_repo_personas() -> list[dict]:
    out = []
    if not PERSONAS_DIR.is_dir():
        return out
    for pdir in sorted(PERSONAS_DIR.iterdir()):
        if not pdir.is_dir():
            continue
        e = load_persona(pdir, source="repo")
        if e:
            e["path"] = f"personas/{pdir.name}"   # 仓库相对路径，可安全提交
            out.append(e)
    return out


def load_book(bdir: Path, source: str = "repo") -> dict | None:
    """书库条目：books/<id>/SKILL.md，元数据写在 frontmatter（列表用「、」分隔）。"""
    skill = bdir / "SKILL.md"
    if not skill.exists():
        return None
    fm = read_frontmatter(skill)
    desc = fm.get("description", "")
    auto = re.sub(r"^《[^》]+》的?\s*(?:可调用脑|R3 深度版)[：:]\s*", "", desc).split("。")[0].strip()
    return {
        "id": bdir.name,
        "kind": "book",
        "title": fm.get("title") or fm.get("name") or bdir.name,
        "author": fm.get("author", ""),
        "version": fm.get("version", "0.0.0"),
        "category": fm.get("category", ""),
        "depth": fm.get("depth", "card"),
        "capabilities": int(fm["capabilities"]) if str(fm.get("capabilities", "")).isdigit() else 0,
        "summary": fm.get("summary") or (auto[:60] if auto else desc[:40]),
        "domains": split_list(fm.get("domains")),
        "best_for": split_list(fm.get("best_for")),
        "not_for": split_list(fm.get("not_for")),
        "triggers": split_list(fm.get("triggers")),
        "status": fm.get("status", "active"),
        "origin": fm.get("source", ""),
        "source": source,
        "path": f"books/{bdir.name}",
    }


def collect_repo_books() -> list[dict]:
    out = []
    if not BOOKS_DIR.is_dir():
        return out
    for bdir in sorted(BOOKS_DIR.iterdir()):
        if not bdir.is_dir():
            continue
        e = load_book(bdir, source="repo")
        if e:
            out.append(e)
    return out


def cmd_catalog(args) -> int:
    personas = collect_repo_personas()
    books = collect_repo_books()
    if not personas and not books:
        print("✗ personas/ 与 books/ 下都没有可用条目")
        return 1
    ids = [p["id"] for p in personas] + [b["id"] for b in books]
    dups = {i for i in ids if ids.count(i) > 1}
    if dups:
        print(f"✗ id 重复：{', '.join(sorted(dups))}")
        return 1

    LIB_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "schema": "persona-hub/2",
        "generated_at": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
        "count": len(personas),
        "book_count": len(books),
        "personas": personas,
        "books": books,
    }
    (LIB_DIR / "catalog.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    rows = ["# 库索引", "",
            f"人物 {len(personas)} 位、书 {len(books)} 本。由 `persona_hub.py catalog` 生成，不要手改。",
            "", "## 人物", "",
            "| 人物 | 一句话 | 擅长（节选） | 别拿他问 | 成熟度 | 目录 |",
            "|---|---|---|---|---|---|"]
    for p in personas:
        best = "、".join(p["best_for"][:2]) or "—"
        notf = "、".join(p["not_for"][:2]) or "—"
        blind = p.get("verification", {}).get("independent_blind_test")
        mature = "独立盲评" if blind else "自测"
        rows.append(f"| **{p['display_name']}** | {p['summary']} | {best} | {notf} | {mature} | `{p['id']}` |")
    rows += ["", "> 推荐时先看「别拿他问」，命中了就不要硬套。", ""]

    if books:
        rows += ["## 书", "",
                 "| 书 | 一句话 | 适合问 | 别拿它问 | 深度 | 作者 | 目录 |",
                 "|---|---|---|---|---|---|---|"]
        for b in books:
            best = "、".join(b["best_for"][:2]) or "—"
            notf = "、".join(b["not_for"][:2]) or "—"
            depth = (f"R3·{b['capabilities']} 卡"
                     if b.get("depth") == "r3" and b.get("capabilities") else "框架")
            rows.append(f"| **《{b['title']}》** | {b['summary']} | {best} | {notf} | {depth} | {b['author']} | `{b['id']}` |")
        rows += ["", "> 书给的是框架，不是人格：不扮演作者、不编原话。", ""]
    (LIB_DIR / "INDEX.md").write_text("\n".join(rows), encoding="utf-8")

    print(f"✓ catalog：{len(personas)} 位人物、{len(books)} 本书 → {display_path(LIB_DIR / 'catalog.json')}")
    return 0


# ---------------------------------------------------------------- scan

def default_roots() -> list[Path]:
    env = os.environ.get("PERSONA_HUB_ROOTS", "")
    raw = [r for r in re.split(r"[:;]", env) if r.strip()] or DEFAULT_ROOTS
    roots = [Path(os.path.expanduser(r.strip())) for r in raw]
    if PERSONAS_DIR.is_dir():
        roots.insert(0, PERSONAS_DIR)
    return [r for r in roots if r.is_dir()]


def cmd_scan(args) -> int:
    roots = [Path(os.path.expanduser(r)) for r in args.root] if args.root else default_roots()
    found: dict[str, dict] = {}
    for root in roots:
        for pdir in sorted(root.iterdir()):
            if not pdir.is_dir():
                continue
            if not (pdir / "SKILL.md").exists():
                continue
            if not (pdir.name.endswith("-perspective") or (pdir / "persona.json").exists()):
                continue
            src = "repo" if PERSONAS_DIR.is_dir() and pdir.parent == PERSONAS_DIR else "installed"
            e = load_persona(pdir, source=src)
            if not e:
                continue
            e["path"] = display_path(pdir)
            old = found.get(e["id"])
            if old is None:
                found[e["id"]] = e
            elif src == "repo" and old["source"] != "repo":
                e["shadows"] = [old["path"]] + old.get("shadows", [])
                found[e["id"]] = e
            else:
                old.setdefault("shadows", []).append(e["path"])

    if not found:
        print("✗ 没有扫到任何人物包；用 --root 指定目录，或先装一个")
        return 1

    LIB_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "schema": "persona-hub/1",
        "generated_at": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
        "roots": [display_path(r) for r in roots],
        "count": len(found),
        "personas": sorted(found.values(), key=lambda p: p["display_name"]),
    }
    out = Path(os.path.expanduser(args.out)) if args.out else (LIB_DIR / "registry.local.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"✓ scan：{len(found)} 位（{len(roots)} 个目录）→ {display_path(out)}")
    for p in payload["personas"]:
        flag = "" if p["status"] == "active" else f" [{p['status']}]"
        print(f"  - {p['display_name']} ({p['id']}){flag}")
    return 0


# ---------------------------------------------------------------- doctor

def cmd_doctor(args) -> int:
    rows, bad, warn = [], 0, 0

    def add(mark, name, msg, fix=""):
        nonlocal bad, warn
        rows.append((mark, name, msg, fix))
        bad += mark == "✗"
        warn += mark == "!"

    # 版本一致性：SKILL.md 的 metadata.version 是唯一事实源，CHANGELOG 顶部必须跟上
    skill_md = SKILL_DIR / "SKILL.md"
    changelog = SKILL_DIR / "CHANGELOG.md"
    ver = ""
    if skill_md.exists():
        text = skill_md.read_text(encoding="utf-8")
        import re as _re
        m = _re.search(r"^\s+version:\s*\"?([0-9.]+)\"?", text, _re.M)
        ver = m.group(1) if m else ""
    if not ver:
        add("!", "版本", "SKILL.md 缺 metadata.version", '在 frontmatter 补 metadata:\n  version: "x.y.z"')
    elif changelog.exists():
        m = _re.search(r"^##\s*v([0-9.]+)", changelog.read_text(encoding="utf-8"), _re.M)
        cv = m.group(1) if m else ""
        if cv and cv != ver:
            add("✗", "版本", f"CHANGELOG 最新 {cv} ≠ SKILL.md {ver}", "对齐两处版本号再发布")
        else:
            add("✓", "版本", f"SKILL.md {ver} = CHANGELOG {cv or '无条目'}")

    catalog_path = LIB_DIR / "catalog.json"
    if not catalog_path.exists():
        add("✗", "catalog", "缺少 library/catalog.json", "先跑 python3 scripts/persona_hub.py catalog")
        return report(rows, bad, warn)

    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    personas = catalog.get("personas", [])
    add("✓", "catalog", f"{len(personas)} 位") if personas else add("✗", "catalog", "库是空的")

    if PERSONAS_DIR.is_dir():
        ids = [p["id"] for p in personas]
        dup = {i for i in ids if ids.count(i) > 1}
        add("✗" if dup else "✓", "id 唯一", "重复：" + "、".join(sorted(dup)) if dup else "无重复")

    for p in personas:
        base = resolve_persona_dir(p)
        label = p["display_name"]
        miss = [f for f in ["SKILL.md", "persona.json", p["casebook"], p["voice"]] if not (base / f).exists()]
        if miss:
            add("✗", f"{label} 文件", "缺：" + "、".join(miss), "补齐或用女娲重跑")
        else:
            add("✓", f"{label} 文件", "齐")
        skill = base / "SKILL.md"
        if skill.exists():
            text = skill.read_text(encoding="utf-8", errors="replace")
            lines = text.count("\n") + 1
            if lines > LINES_SOFT:
                add("!", f"{label} 篇幅", f"{lines} 行，建议 {LINES_SOFT} 行内")
            fm = read_frontmatter(skill)
            if len(fm.get("description", "")) > DESC_HARD:
                add("✗", f"{label} description", f"{len(fm.get('description',''))} 字，超 {DESC_HARD}")
            hits = [f for f in [skill, base / p["casebook"], base / p["voice"]]
                    if f.exists() and ABS_PATH.search(f.read_text(encoding="utf-8", errors="replace"))]
            if hits:
                add("✗", f"{label} 绝对路径", "、".join(h.name for h in hits), "改成相对人物目录的路径")
        if len(p.get("not_for", [])) < 2:
            add("✗", f"{label} not_for", f"{len(p.get('not_for', []))} 条，至少 2 条", "写清他在哪会失准")
        if not p.get("has_persona_json"):
            add("!", f"{label} persona.json", "缺，靠推断生成", "照 persona-format.md 补一份")

    books = catalog.get("books", [])
    if books:
        add("✓", "书库", f"{len(books)} 本")
    for b in books:
        base = BOOKS_DIR / b["id"]
        label = f"《{b['title']}》"
        if not (base / "SKILL.md").exists():
            add("✗", f"{label} 文件", "缺 SKILL.md", "补齐或删掉该目录")
            continue
        text = (base / "SKILL.md").read_text(encoding="utf-8", errors="replace")
        lines = text.count("\n") + 1
        if lines > LINES_SOFT:
            add("!", f"{label} 篇幅", f"{lines} 行，建议 {LINES_SOFT} 行内")
        fm = read_frontmatter(base / "SKILL.md")
        if len(fm.get("description", "")) > DESC_HARD:
            add("✗", f"{label} description", f"{len(fm.get('description', ''))} 字，超 {DESC_HARD}")
        if len(b.get("not_for", [])) < 2:
            add("✗", f"{label} not_for", f"{len(b.get('not_for', []))} 条，至少 2 条", "写清它在哪会失准")
        if not b.get("best_for"):
            add("!", f"{label} best_for", "空", "补 3–8 条用户会问的问题形态")
        if ABS_PATH.search(text):
            add("✗", f"{label} 绝对路径", "正文里有本机绝对路径", "改成相对路径")

    idx = LIB_DIR / "INDEX.md"
    if not idx.exists():
        add("!", "INDEX.md", "缺", "跑 catalog 会重建")
    else:
        text = idx.read_text(encoding="utf-8")
        p_n = len(re.findall(r"^\| \*\*", text.split("## 书")[0], re.MULTILINE))
        b_n = len(re.findall(r"^\| \*\*", text.split("## 书")[1], re.MULTILINE)) if "## 书" in text else 0
        ok = (p_n == len(personas)) and (b_n == len(books))
        add("✓" if ok else "!", "INDEX.md", f"{p_n} 位人物 / {b_n} 本书，catalog {len(personas)} 位 / {len(books)} 本")

    return report(rows, bad, warn)


def report(rows, bad, warn) -> int:
    for mark, name, msg, fix in rows:
        print(f"  {mark} {name}：{msg}")
        if fix and mark != "✓":
            print(f"      → {fix}")
    print("-" * 56)
    print(f"{bad} 项必须修（✗），{warn} 项提醒（!）。" if bad else
          (f"结构没问题，{warn} 项提醒。" if warn else "结构没问题。"))
    return 1 if bad else 0


# ---------------------------------------------------------------- recommend

def bigrams(s: str) -> set[str]:
    s = re.sub(r"[\s，。、？！：；「」（）()]+", "", s)
    return {s[i:i + 2] for i in range(len(s) - 1)} or {s}


def cmd_recommend(args) -> int:
    path = LIB_DIR / "registry.local.json"
    if not path.exists():
        path = LIB_DIR / "catalog.json"
    if not path.exists():
        print("✗ 没有索引，先跑 catalog")
        return 1
    data = json.loads(path.read_text(encoding="utf-8"))
    items = list(data.get("personas", []))
    cat = LIB_DIR / "catalog.json"
    if cat.exists() and cat.resolve() != path.resolve():
        items += json.loads(cat.read_text(encoding="utf-8")).get("books", [])
    elif path.name == "catalog.json":
        items += data.get("books", [])
    q = bigrams(args.query)
    scored = []
    for p in items:
        if p.get("status") not in (None, "active"):
            continue
        corpus = bigrams(" ".join(
            [p.get("summary", ""), p.get("title", ""), " ".join(p.get("domains", [])),
             " ".join(p.get("best_for", [])), " ".join(p.get("triggers", []))]
        ))
        score = len(q & corpus)
        if score:
            scored.append((score, p))
    scored.sort(key=lambda x: -x[0])
    if not scored:
        print("库里没有对得上的书或人。两条路：现在造一个（女娲），或先用 dbs 做当下判断。")
        return 0
    for rank, (score, p) in enumerate(scored[:3], 1):
        if p.get("kind") == "book":
            name = f"书｜《{p['title']}》"
        else:
            name = p["display_name"]
        print(f"{rank}. {name}（匹配 {score}）— {p['summary']}")
        if p.get("not_for"):
            print(f"   它会失准：{'；'.join(p['not_for'][:2])}")
    return 0


# ---------------------------------------------------------------- main

def main() -> int:
    ap = argparse.ArgumentParser(description="人物库索引与体检")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("catalog")
    sp = sub.add_parser("scan")
    sp.add_argument("--root", action="append", help="扫描目录，可重复")
    sp.add_argument("--out", help="输出文件，默认 library/registry.local.json")
    sub.add_parser("doctor")
    rp = sub.add_parser("recommend")
    rp.add_argument("query")
    args = ap.parse_args()
    return {"catalog": cmd_catalog, "scan": cmd_scan,
            "doctor": cmd_doctor, "recommend": cmd_recommend}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
