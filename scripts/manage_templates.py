#!/usr/bin/env python3
"""
Portable SJTU & Academic LaTeX Templates Manager (cross-platform, zero hardcoded paths).

Template store resolution priority:
  1. --store <path> CLI argument
  2. LATEX_TEMPLATES_DIR environment variable
  3. ~/Documents/LaTeX-Templates (if ~/Documents exists)
  4. ~/.local/share/latex-templates (fallback)

Subcommands:
  where                                      Show resolved template store directory
  list [--json]                              List all templates and local cache status
  search <keyword> [--json]                  Search templates by Chinese/English keyword
  init <id> <target_dir> [--force] [--no-fetch] [--json]
                                             Copy template to <target_dir> (auto-clones from
                                             GitHub if not yet cached locally)
  sync [--all] [--workers N]                 git pull cached templates (--all also clones missing)
"""
import argparse
import concurrent.futures
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
CATALOG_PATH = SKILL_DIR / "catalog.json"
IGNORE_NAMES = {".git", ".github", "__pycache__", ".DS_Store", "Thumbs.db"}


def resolve_store(cli_store: str | None = None) -> Path:
    if cli_store:
        return Path(cli_store).expanduser().resolve()
    env_store = os.environ.get("LATEX_TEMPLATES_DIR")
    if env_store:
        return Path(env_store).expanduser().resolve()
    docs = Path.home() / "Documents"
    if docs.exists():
        return (docs / "LaTeX-Templates").resolve()
    return (Path.home() / ".local" / "share" / "latex-templates").resolve()


def load_catalog() -> dict:
    return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))


def template_path(store: Path, item: dict) -> Path:
    return store / item["category"] / item["folder"]


def find_entry_files(project_dir: Path) -> list[str]:
    candidates = []
    for ext in ("*.tex", "*.typ"):
        for p in sorted(project_dir.glob(ext)):
            candidates.append(p.name)
    if not candidates:
        for ext in ("*.tex", "*.typ"):
            for p in sorted(project_dir.rglob(ext)):
                rel = p.relative_to(project_dir).as_posix()
                if not any(part.startswith(".") for part in p.relative_to(project_dir).parts):
                    candidates.append(rel)
                    if len(candidates) >= 6:
                        break
    return candidates[:8]


def compile_hint(compiler: str, entry: str = "main.tex") -> str:
    c = compiler.lower()
    if "xelatex" in c and "pandoc" not in c:
        return f"latexmk -xelatex -interaction=nonstopmode {entry}"
    if "pdflatex" in c:
        return f"latexmk -pdf -interaction=nonstopmode {entry}"
    if "typst" in c:
        return f"typst compile {entry}"
    if "pandoc" in c:
        return "pandoc input.md -o output.pdf --from markdown --template eisvogel --pdf-engine=xelatex"
    return f"latexmk -xelatex {entry}"


def clone_repo(url: str, dest: Path) -> tuple[bool, str]:
    dest.parent.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["GIT_TERMINAL_PROMPT"] = "0"
    proc = subprocess.run(
        ["git", "clone", "--depth", "1", "--single-branch", url, str(dest)],
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode == 0:
        return True, ""
    return False, (proc.stderr or proc.stdout).strip()[:300]


def cmd_where(args, store: Path) -> int:
    info = {
        "skill_dir": str(SKILL_DIR),
        "catalog": str(CATALOG_PATH),
        "store": str(store),
        "store_exists": store.exists(),
        "env_override": os.environ.get("LATEX_TEMPLATES_DIR") or None,
    }
    if args.json:
        print(json.dumps(info, ensure_ascii=False, indent=2))
    else:
        for k, v in info.items():
            print(f"{k:14}: {v}")
    return 0


def cmd_list(args, store: Path) -> int:
    data = load_catalog()
    categories = data["categories"]
    if args.json:
        out = []
        for t in data["templates"]:
            p = template_path(store, t)
            out.append({**t, "local_path": str(p), "cached": p.exists()})
        print(json.dumps({"store": str(store), "templates": out}, ensure_ascii=False, indent=2))
        return 0

    print(f"Template Store: {store}")
    by_cat: dict[str, list[dict]] = {}
    for t in data["templates"]:
        by_cat.setdefault(t["category"], []).append(t)

    for cat_key, cat_title in categories.items():
        items = by_cat.get(cat_key, [])
        if not items:
            continue
        print(f"\n=== {cat_key}: {cat_title} ({len(items)}) ===")
        for t in items:
            status = "CACHED" if template_path(store, t).exists() else "REMOTE"
            print(f"  [{status:6}] {t['id']:26} | {t['compiler']:14} | {t['name']}")
    return 0


def cmd_search(args, store: Path) -> int:
    data = load_catalog()
    kw = args.keyword.lower().strip()
    matches = []
    for t in data["templates"]:
        haystack = " ".join([
            t["id"],
            t["name"],
            t["category"],
            t["description"],
            " ".join(t.get("tags", [])),
            t["repo"],
        ]).lower()
        if kw in haystack:
            p = template_path(store, t)
            matches.append({**t, "local_path": str(p), "cached": p.exists()})

    if args.json:
        print(json.dumps(matches, ensure_ascii=False, indent=2))
        return 0

    if not matches:
        print(f"No templates matched: {args.keyword}")
        return 1

    for t in matches:
        status = "CACHED" if t["cached"] else "REMOTE"
        print(f"[{status}] {t['id']} — {t['name']}")
        print(f"     Compiler: {t['compiler']} | Repo: {t['repo']}")
        print(f"     Path: {t['local_path']}")
        print(f"     Desc: {t['description']}")
    return 0


def cmd_init(args, store: Path) -> int:
    data = load_catalog()
    item = next((t for t in data["templates"] if t["id"] == args.template_id), None)
    if not item:
        print(f"Error: unknown template_id '{args.template_id}'. Run 'list' to see valid IDs.", file=sys.stderr)
        return 1

    src = template_path(store, item)
    fetched = False
    if not src.exists():
        if args.no_fetch:
            print(f"Error: template not cached locally ({src}) and --no-fetch was set.", file=sys.stderr)
            return 1
        if not args.json:
            print(f"Template '{item['id']}' not cached locally. Cloning {item['repo']} into {src} ...")
        ok, err = clone_repo(item["url"], src)
        if not ok:
            print(f"Error cloning {item['url']}: {err}", file=sys.stderr)
            return 1
        fetched = True

    dest = Path(args.target_dir).expanduser().resolve()
    if dest.exists():
        if not args.force:
            print(f"Error: target directory already exists: {dest} (pass --force to overwrite)", file=sys.stderr)
            return 1
        shutil.rmtree(dest)

    def ignore_fn(_dir, names):
        return [n for n in names if n in IGNORE_NAMES]

    shutil.copytree(src, dest, ignore=ignore_fn)
    entries = find_entry_files(dest)
    primary = entries[0] if entries else "main.tex"
    result = {
        "status": "ok",
        "template_id": item["id"],
        "template_name": item["name"],
        "fetched_on_demand": fetched,
        "cache_path": str(src),
        "destination": str(dest),
        "compiler": item["compiler"],
        "entry_files": entries,
        "compile_command": compile_hint(item["compiler"], primary),
    }

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        mode = "fetched & initialized" if fetched else "initialized from cache"
        print(f"Project {mode}: [{item['id']}] {item['name']}")
        print(f"  Destination : {dest}")
        print(f"  Compiler    : {item['compiler']}")
        if entries:
            print(f"  Entry files : {', '.join(entries)}")
        print(f"  Build hint  : {result['compile_command']}")
    return 0


def sync_one(store: Path, item: dict, clone_missing: bool) -> dict:
    dest = template_path(store, item)
    env = os.environ.copy()
    env["GIT_TERMINAL_PROMPT"] = "0"

    if not (dest / ".git").exists():
        if not clone_missing:
            return {"id": item["id"], "status": "remote", "detail": ""}
        ok, err = clone_repo(item["url"], dest)
        return {"id": item["id"], "status": "cloned" if ok else "error", "detail": err}

    try:
        proc = subprocess.run(
            ["git", "-C", str(dest), "pull", "--ff-only"],
            env=env,
            capture_output=True,
            text=True,
            timeout=120,
            encoding="utf-8",
            errors="replace",
        )
        out = (proc.stdout or "").strip()
        err = (proc.stderr or "").strip()
        if proc.returncode == 0:
            if "Already up to date" in out:
                return {"id": item["id"], "status": "up-to-date", "detail": ""}
            return {"id": item["id"], "status": "updated", "detail": out.splitlines()[-1] if out else ""}
        return {"id": item["id"], "status": "error", "detail": (err or out)[:200]}
    except Exception as e:
        return {"id": item["id"], "status": "error", "detail": str(e)}


def cmd_sync(args, store: Path) -> int:
    data = load_catalog()
    templates = data["templates"]
    print(f"Syncing {len(templates)} templates with store: {store}")

    counts = {"up-to-date": 0, "updated": 0, "cloned": 0, "remote": 0, "error": 0}
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(sync_one, store, t, args.all) for t in templates]
        for fut in concurrent.futures.as_completed(futs):
            res = fut.result()
            counts[res["status"]] = counts.get(res["status"], 0) + 1
            extra = f" -> {res['detail']}" if res["detail"] else ""
            print(f"[{res['status'].upper():10}] {res['id']}{extra}", flush=True)

    print(
        f"\nDone: {counts['updated']} updated, {counts['up-to-date']} up-to-date, "
        f"{counts['cloned']} cloned, {counts['remote']} uncached-remote, {counts['error']} failed."
    )
    return 0 if counts["error"] == 0 else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Portable LaTeX template library manager.")
    parser.add_argument("--store", help="Override local template cache directory (default: LATEX_TEMPLATES_DIR or ~/Documents/LaTeX-Templates)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_where = sub.add_parser("where", help="Show resolved paths")
    p_where.add_argument("--json", action="store_true")
    p_where.set_defaults(func=cmd_where)

    p_list = sub.add_parser("list", help="List all templates")
    p_list.add_argument("--json", action="store_true")
    p_list.set_defaults(func=cmd_list)

    p_search = sub.add_parser("search", help="Search templates by keyword")
    p_search.add_argument("keyword")
    p_search.add_argument("--json", action="store_true")
    p_search.set_defaults(func=cmd_search)

    p_init = sub.add_parser("init", help="Initialize a clean project from a template (auto-fetches if missing)")
    p_init.add_argument("template_id")
    p_init.add_argument("target_dir")
    p_init.add_argument("--force", action="store_true")
    p_init.add_argument("--no-fetch", action="store_true", help="Fail instead of cloning when template is not cached")
    p_init.add_argument("--json", action="store_true")
    p_init.set_defaults(func=cmd_init)

    p_sync = sub.add_parser("sync", help="Update cached templates (pass --all to download all missing ones)")
    p_sync.add_argument("--all", action="store_true", help="Clone all uncached templates from catalog.json")
    p_sync.add_argument("--workers", type=int, default=6)
    p_sync.set_defaults(func=cmd_sync)

    args = parser.parse_args()
    store = resolve_store(args.store)
    return args.func(args, store)


if __name__ == "__main__":
    raise SystemExit(main())
