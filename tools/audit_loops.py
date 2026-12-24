#!/usr/bin/env python3
"""audit_loops — статический поиск потенциально вечных циклов (24.12).

Что проверяет (AST, без запуска кода):
  1. `while True:` (и `while 1:`) без break/return/raise в собственном
     теле цикла — такой цикл нечем прервать (break во вложенном цикле
     или функции не считается);
  2. цикл с пустым телом (`pass`/`continue`/`...`) — не двигает состояние.

Запуск: python tools/audit_loops.py [путь ...]
Коды: 0 — подозрительных циклов нет; 1 — есть список.
"""
import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {"archive", "external", "dist", "release", "release_src",
             "__pycache__", ".git", ".pytest_cache", ".ruff_cache",
             ".audit_tmp", "data", "logs", "reports"}
EXITS = (ast.Break, ast.Return, ast.Raise, ast.Yield)


def _is_true(node):
    return isinstance(node, ast.Constant) and bool(node.value)


def _own_nodes(body):
    """Узлы тела цикла без вложенных функций и циклов."""
    stack = list(body)
    while stack:
        n = stack.pop()
        yield n
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef,
                          ast.Lambda, ast.While, ast.For, ast.AsyncFor)):
            continue
        stack.extend(ast.iter_child_nodes(n))


def scan_source(src, name="<src>"):
    issues = []
    try:
        tree = ast.parse(src, filename=name)
    except SyntaxError as e:
        return [f"{name}:{e.lineno}: SyntaxError: {e.msg}"]
    for node in ast.walk(tree):
        if not isinstance(node, ast.While):
            continue
        own = list(_own_nodes(node.body))
        trivial = bool(node.body) and all(
            isinstance(st, (ast.Pass, ast.Continue, ast.Expr))
            and not (isinstance(st, ast.Expr)
                     and not isinstance(st.value, ast.Constant))
            for st in own)
        if trivial:
            issues.append(f"{name}:{node.lineno}: цикл с пустым/холостым "
                          f"телом")
        if _is_true(node.test) and not any(isinstance(n, EXITS)
                                           for n in own):
            issues.append(f"{name}:{node.lineno}: while True без "
                          f"break/return/raise")
    return issues


def iter_files(paths):
    if paths:
        for p in paths:
            p = Path(p)
            if p.is_file():
                yield p
            else:
                yield from iter_py(p)
    else:
        yield from iter_py(ROOT)


def iter_py(base):
    for p in sorted(base.rglob("*")):
        if p.suffix not in (".py", ".pyw"):
            continue
        rel = p.relative_to(ROOT) if p.is_relative_to(ROOT) else p
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        yield p


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    files = list(iter_files(argv))
    issues = []
    for f in files:
        try:
            src = f.read_text(encoding="utf-8", errors="replace")
        except OSError as e:
            issues.append(f"{f}: не читается: {e}")
            continue
        rel = f.relative_to(ROOT) if f.is_relative_to(ROOT) else f
        issues.extend(scan_source(src, str(rel)))
    if issues:
        for i in issues:
            print("!!!", i)
        print(f"Провал: подозрительных циклов {len(issues)}")
        return 1
    print(f"Циклы чисты: проверено файлов {len(files)}, "
          f"вечных/холостых нет")
    return 0


if __name__ == "__main__":
    sys.exit(main())
