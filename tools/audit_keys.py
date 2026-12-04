#!/usr/bin/env python3
"""Аудит ключей конфига: gui_config.example.json vs чтения Cfg.get в коде.

Две сверки: (1) ключи справочника, которые код не читает (мёртвые —
чистить справочник), (2) ключи, читаемые кодом, но отсутствующие в
справочнике (пользователь не увидит их в документации настроек).
Динамические ключи (вкладки строят имена конкатенацией «base_суффикс»)
распознаются по суффиксам — список суффиксов в конце файла.

Запуск: python tools/audit_keys.py
Код 0 — мёртвых ключей нет (справочник полон); 1 — есть мёртвые
ключи. Секция «не в справочнике» — advisory: остаток после фильтров
— кандидаты для триажа человеком (dict.get чужих словарей —
осознанная цена простого регекса), на код возврата не влияет.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# код: корневые py/pyw + core + tools + wrappers (без archive/external/test)
code_files = [p for p in ROOT.glob("*.py*") if p.is_file()]
for d in ("core", "tools", "wrappers"):
    code_files += [p for p in ROOT.glob(f"{d}/**/*.py") if p.is_file()]
code_files = [p for p in code_files if "__pycache__" not in p.parts]
text = "\n".join(p.read_text(encoding="utf-8", errors="replace")
                 for p in code_files)

example = json.loads(
    (ROOT / "gui_config.example.json").read_text(encoding="utf-8"))

# все строки-ключи в вызовах .get("...")/set("...")
get_keys = set(re.findall(r'\.get\(\s*["\']([\w.]+)["\']', text))
set_keys = set(re.findall(r'\.set\(\s*["\']([\w.]+)["\']', text))
# ключи, встречающиеся как литерал где-либо (tab-файлы строят ключи
# конкатенацией)
literal = set(re.findall(
    r'["\'](\w*(?:_input|_check|_entry|_mode|_list|_words|_text|_path|'
    r'_vault|_dict|_flag|_unit|_value|_time|_min|_max|_btn|_bar|_sound|'
    r'_pulse|_font|_theme|_color|_recent)\w*)["\']', text))

# под-ключи вложенных значений справочника (pomo.stats → day,
# work_done, work_seconds) — они не плоские ключи CFG
subkeys = set()
for v in example.values():
    if isinstance(v, dict):
        subkeys.update(v.keys())

problems = 0
print("== Ключи справочника, НЕ читаемые кодом ==")
dead = []
for k in sorted(example):
    if k == "_note":
        continue  # документационная строка справочника, не ключ настроек
    if k.startswith("script_") and k[7:] in text:
        continue  # ключ строится конкатенацией "script_" + имя из _SCRIPT_KEYS
    if k in get_keys:
        continue
    # динамические ключи: base-имя без суффикса поля
    base = re.sub(
        r"_(input|check|entry|mode|list|words|text|path|vault|dict|flag|"
        r"unit|value|time|min|max|btn|bar|sound|pulse|font|theme|color)$",
        "", k)
    if k in literal or (base and base in text and f'"{base}' in text):
        continue
    dead.append(k)
for k in dead:
    problems += 1
    print(f"  {k}  (default={example[k]!r})")
print(f"  итог: {len(dead)} из {len(example)}")

print("\n== Читаемые кодом ключи, которых НЕТ в справочнике ==")
# фильтр правдоподобных ключей конфига: точка-namespace ("pomo.work_min")
# или подчёркивание ("text_lang"); прочее — dict.get чужих объектов
# (os.environ.get("DISPLAY"), числа и т.п.) — не ключи настроек
missing = sorted(
    k for k in get_keys | set_keys
    if k not in example
    and k not in literal
    and k not in subkeys
    and ("." in k or "_" in k) and not k.isupper())
for k in missing:
    problems += 1
    print(f"  {k}")
print(f"  итог: {len(missing)} (advisory)")

# питон-переменные ключей (конкатенация): вкладки строят "section_key"
print("\n== Динамические ключи (f-строки/конкатенации .get) ==")
dyn = sorted(set(re.findall(
    r'\.get\(\s*f?["\']([\w{}+ ]*["\'][\s]*\+[\s]*\w+)', text)))
for d in dyn[:40]:
    print(f"  {d}")

sys.exit(1 if dead else 0)
