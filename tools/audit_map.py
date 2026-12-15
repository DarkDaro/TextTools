#!/usr/bin/env python3
"""Аудит консистентности TextTools: CLI ↔ GUI ↔ движки ↔ карта.

Проверяет три обещания docs/CLI_GUI_MAP.md:
1. каждая подкоманда CLI существует и упомянута в карте;
2. каждая строка-карточка карты ведёт к живому модулю-движку
   (tools/*.py или core/*.py) и к живому CLI-имени (флаги --x
   игнорируются — это ключи, не команды);
3. каждый движок, вызываемый из GUI (run_internal/tool_cmd в
   tabs_*.py), существует как файл, умеет main() и упомянут в карте.
4. (14.12, TD-13) флаги аргументов GUI-вызовов: каждый литеральный
   "--x" в вызове run_internal/tool_cmd должен быть объявлен
   argparse в файле движка. Вызовы с переменными (не литералы)
   пропускаются; движок без argparse не проверяется.

Плюс грубые ловушки «молчаливых поломок»: command=None у кнопок,
except/pass вокруг колбэков (инвентарь — выводится списком, решение
за человеком: «защита не имеет права сломать запуск» — законно).

Запуск:  python tools/audit_map.py
Код 0 — проблем нет, 1 — есть. Подробности метода: docs/AUDIT_METHOD.md
"""
import ast
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
problems = []

# --- 1. Все подкоманды CLI из textools.py ---
src = (REPO / "textools.py").read_text(encoding="utf-8")
sub_cmds = {}  # имя -> строка регистрации
for m in re.finditer(r'add_parser\(\s*"([^"]+)"\s*(,\s*aliases=\[([^\]]*)\])?', src):
    name = m.group(1)
    sub_cmds[name] = src[:m.start()].count("\n") + 1
    if m.group(3):
        for a in re.findall(r'"([^"]+)"', m.group(3)):
            sub_cmds[a] = sub_cmds[name]
# vault-команды регистрируются циклом for name, desc in (...)
for m in re.finditer(r'for name, desc in \(((?:\([^)]*\),?\s*)+)\):', src):
    for name in re.findall(r'\(\s*"([a-z-]+)"', m.group(1)):
        sub_cmds.setdefault(name, src[:m.start()].count("\n") + 1)
print(f"CLI: {len(sub_cmds)} имён подкоманд")

# --- 2. Вызовы движков из GUI ---
gui_calls = {}  # модуль -> [файл:строка]
GUI_FILES = ["tabs_writers.py", "tabs_clean.py", "tabs_names.py",
             "tabs_settings.py", "tabs_vault.py", "tabs_replace.py",
             "tabs_pomodoro.py", "gui_ctk.pyw", "widgets_ctk.py",
             "review_dialog.py", "gui_config.py"]
for tab in GUI_FILES:
    p = REPO / tab
    if not p.exists():
        continue
    for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        for m in re.finditer(r'run_internal\(\s*"([a-z_0-9]+)"'
                             r'|tool_cmd\(\s*"([a-z_0-9]+)"', line):
            mod = m.group(1) or m.group(2)
            gui_calls.setdefault(mod, []).append(f"{tab}:{i}")
print(f"GUI вызывает движки: {len(gui_calls)}")

# --- 3. Таблицы-карточки CLI_GUI_MAP.md (6 секций) ---
map_md = (REPO / "docs" / "CLI_GUI_MAP.md").read_text(encoding="utf-8")
CARD_SECTIONS = ("## Имена персонажей", "## Писателям", "## Хранилище",
                 "## Чистка", "## Настройки", "## Помодоро")
valid_rows = []
section = None
for line in map_md.splitlines():
    if line.startswith("## "):
        section = line if line.startswith(CARD_SECTIONS) else None
    if (section and line.startswith("|") and "---" not in line
            and not line.startswith("| Карточка GUI")
            and not line.startswith("| Старт")):
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) >= 3:
            valid_rows.append((section, cells))
print(f"Карта: {len(valid_rows)} строк-карточек в 6 секциях")

# --- 4a. каждая подкоманда упомянута в карте (включая таблицу
# «что осознанно только у одного канала» — clean-chars и пр.) ---
map_blob = " ".join(" ".join(r) for _s, r in valid_rows) + " " + map_md
for name in sorted(sub_cmds):
    if name not in map_blob:
        problems.append(f"CLI '{name}' отсутствует в docs/CLI_GUI_MAP.md")

# --- 4b. карта -> живые движки и живые CLI-имена ---
for sec, r in valid_rows:
    for mod in re.findall(r"[a-z_0-9]+\.py", r[1]):
        if not (REPO / "tools" / mod).exists() \
                and not (REPO / "core" / mod).exists():
            problems.append(f"Карта[{sec}]: движок '{mod}' ('{r[0]}') "
                            f"— файла нет")
    cli_cell = re.sub(r"--\S+", " ", r[2] if len(r) > 2 else "")
    for cm in re.findall(r"[a-z][a-z0-9-]+", cli_cell):
        if cm in ("нет", "alias"):
            continue
        if cm not in sub_cmds:
            problems.append(f"Карта[{sec}]: CLI '{cm}' ('{r[0]}') "
                            f"не найден в textools.py")

# --- 4c. GUI -> карта и файлы движков ---
for mod, sites in sorted(gui_calls.items()):
    if mod not in map_blob and mod != "pomodoro":
        problems.append(f"GUI-движок '{mod}' ({sites[0]}) не упомянут в карте")
    for cand in (REPO / "tools" / f"{mod}.py", REPO / "core" / f"{mod}.py"):
        if cand.exists():
            body = cand.read_text(encoding="utf-8")
            if not re.search(r"^def main\(", body, re.M) \
                    and mod != "pomodoro":
                problems.append(f"{cand.name}: нет def main() — "
                                f"run_internal не сможет вызвать")
            break
    else:
        problems.append(f"GUI-движок '{mod}' — нет tools/{mod}.py "
                        f"и core/{mod}.py")

# --- 4d. tool_cmd: пути файлов существуют ---
gw = (REPO / "gui_ctk.pyw").read_text(encoding="utf-8")
m = re.search(r"paths = \{(.*?)\}", gw, re.S)
if m:
    for mm in re.finditer(r'"([a-z_0-9]+)": HERE / "([^"]+)" / "([^"]+)"',
                          m.group(1)):
        if not (REPO / mm.group(2) / mm.group(3)).exists():
            problems.append(f"tool_cmd: '{mm.group(1)}' → файл не существует")

# --- 4f. TD-13 (14.12): флаги GUI-вызовов ↔ argparse движков ---
# Каждый литеральный "--x" внутри вызова run_internal/tool_cmd обязан
# быть объявлен add_argument в файле движка. Переменные-списки
# (run_internal("mod", args)) и движки без argparse не проверяются.

def _declared_flags(path):
    """Флаги, объявленные add_argument в файле; None — argparse нет."""
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except SyntaxError:
        return None
    flags = set()
    for node in ast.walk(tree):
        if (isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr == "add_argument"):
            for a in node.args:
                if (isinstance(a, ast.Constant)
                        and isinstance(a.value, str)
                        and a.value.startswith("--")):
                    flags.add(a.value)
    return flags or None

checked_sites = 0
for tab in GUI_FILES:
    p = REPO / tab
    if not p.exists():
        continue
    try:
        tree = ast.parse(p.read_text(encoding="utf-8"))
    except SyntaxError:
        continue
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id in ("run_internal", "tool_cmd")):
            continue
        if not (node.args and isinstance(node.args[0], ast.Constant)
                and isinstance(node.args[0].value, str)):
            continue
        mod = node.args[0].value
        lit_flags = [a.value for a in ast.walk(node)
                     if isinstance(a, ast.Constant)
                     and isinstance(a.value, str)
                     and a.value.startswith("--")]
        if not lit_flags:
            continue
        eng = None
        for cand in (REPO / "tools" / f"{mod}.py",
                     REPO / "core" / f"{mod}.py"):
            if cand.exists():
                eng = cand
                break
        if eng is None:
            m = re.search(rf'"{mod}": HERE / "([^"]+)" / "([^"]+)"', gw)
            if m:
                cand = REPO / m.group(1) / m.group(2)
                if cand.exists():
                    eng = cand
        if eng is None:
            continue  # существование файла уже проверено в 4c/4d
        declared = _declared_flags(eng)
        if declared is None:
            continue  # движок без argparse — сверять не с чем
        checked_sites += 1
        for f in lit_flags:
            if f not in declared:
                problems.append(
                    f"{tab}: {node.func.id}('{mod}') передаёт {f}, "
                    f"но в {eng.name} такой флаг не объявлен")
print(f"Флаги GUI-вызовов сверены с argparse: {checked_sites} сайтов")

# --- 4e. грубые ловушки молчаливых поломок ---
silent = []
for tab in GUI_FILES:
    p = REPO / tab
    if not p.exists():
        continue
    lines = p.read_text(encoding="utf-8").splitlines()
    for i, line in enumerate(lines):
        if re.search(r"command\s*=\s*None", line) \
                and "def __init__" not in line \
                and "configure" not in lines[min(i + 1, len(lines) - 1)]:
            problems.append(f"{tab}:{i + 1}: command=None")
        if (re.match(r"\s*except Exception:\s*$", line)
                or re.match(r"\s*except:\s*$", line)):
            nxt = lines[i + 1] if i + 1 < len(lines) else ""
            if re.match(r"\s*pass\s*$", nxt):
                silent.append(f"{tab}:{i + 1}")

print(f"\nexcept/pass в GUI-модулях: {len(silent)} шт. "
      f"(инвентарь — ниже; законность решает человек)")
for s in silent:
    print("  " + s)

print("\n=== ИТОГ ===")
if problems:
    print(f"Проблем: {len(problems)}")
    for p in problems:
        print("!", p)
    sys.exit(1)
print("Проблем не найдено: CLI, GUI, карта и движки согласованы.")
sys.exit(0)
