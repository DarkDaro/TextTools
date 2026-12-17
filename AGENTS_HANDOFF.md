---
description: "TextTools — состояние проекта 26.10.2026, что сделано, что дальше. Для передачи другому агенту."
project: TextTools
author: DarkDaro (Nicolas)
date: 2026-10-26
---

# TextTools — метафайл передачи (26.10.2026)

> **Архив 26.10.2026.** Числа ниже (версия 1.0.0, 6 вкладок) устарели.
> Актуальное состояние — docs/STATUS.md и docs/AUDIT_2026-12-18_HANDOFF.md.

## Что это

Настольный набор текстовых утилит (Obsidian .md / .txt / .docx):
реестр персонажей с падежами (pymorphy3), консистентность имён,
матрица упоминаний, MOC, orphan/broken/merge, валидатор метафайлов
Obsidian (obsidian-check), поиск иероглифов и порчи кодировки,
чистка (штампы ИИ, пробелы, эмодзи, типографика), массовые замены,
бэкапы. Версия 1.0.0. Windows, Python 3.10+ (рабочий: 3.14.6).

## Структура

- `textools.py` — CLI, единая точка входа (argparse), `__version__`
- `gui_ctk.pyw` — GUI на CustomTkinter, 6 вкладок (имена, хранилище,
  чистка, замены, настройки, журнал). Запуск: `textools_gui.bat`
  или ярлык «TextTools GUI» (pythonw 3.14)
- `core/` — движки: text_parser, docx_io, encoding, morph,
  name_registry, vault_scanner
- `tools/` — 23 инструмента (consistency, obsidian_check,
  phrase_check, orphan_finder, merge_finder, integrity_check,
  registry_builder, registry_merge, character_matrix, moc_builder,
  morph_forms, text_stats, style_report, typography, utf8_convert,
  whitespace_clean, backup_* и др.) + yaml-словари (parasites,
  phrases, phrases_clean)
- `wrappers/` — обёртки внешних скриптов; 25.10 добавлен автопоиск
  по знакомым раскладкам (TEXTOOLS_SCRIPTS_DIR / рядом с проектом),
  пресеты `script_preset: auto/manual/off` в gui_config.json
- `tabs_*.py` — вкладки GUI; `widgets_ctk.py` — виджеты;
  `gui_config.py` — конфиг (gui_config.json рядом, атомарная запись)
- `archive/` — тесты (test_engines.py: 170 проверок, test_gui.py
  старый) + corpus (регенерируется gen_corpus.py)
- `test/` — юнит-тесты: test_obsidian_check.py, test_gui.py (текущий),
  test_script_presets.py, demo_garbage/ демо-хранилище
- `docs/` — рабочие заметки (игнор): all-buttons, gui-demo-run 26.10
- Дока для людей: README.md, MANUAL.md (46 KB), GUI_GUIDE.md (79 KB),
  CHANGELOG.md, UI_DESIGN.md (игнор)

## Свежее (24-26.10)

- 24.10: UI по стандарту, obsidian-check в GUI, вкладка настроек,
  версия 1.0.0 в pyproject, метаданные
- 25.10: пресеты внешних скриптов с автопоиском (см. CHANGELOG),
  подписи скриптов (SCRIPT_SIGNATURES) против одноимённых чужих файлов
- 26.10: полный проклик кнопок GUI + прогон на демо-полигоне
  (docs/all-buttons*, gui-demo-run*), оба прогона зелёные
- 26.10: фикс core/docx_io.py:178 `tp_src.backup_once` →
  `text_parser.backup_once` (актуально, не закоммичено — коммитит юзер)
- 26.10: починен archive/test_engines.py (строка ~312: после 25.10
  wrappers.DEFAULTS удалён; заглушка clean_text теперь через
  TEXTOOLS_SCRIPTS_DIR + _stub_scripts/scripts/Archive/herodata/
  clean_text_files.py с маркерами автопоиска). Тест: 170 PASS, 0 FAIL

## Что сделано 26.10 (эта сессия)

1. .gitignore дополнен: dist/, *.spec, build_artifacts*/, .idea/,
   docs/ (перенесён из .git/info/exclude — теперь портабельно), *.lnk
2. Уборка: __pycache__ удалены по всему проекту; одноразовые
   _tmp_* файлы и папки из archive/ сгруппированы в archive/_junk/
   (не удалены)
3. Ярлыки «TextTools GUI.lnk»: в корне проекта и на рабочем столе.
   Target: pythonw.exe (3.14) + аргумент gui_ctk.pyw, рабочая папка —
   проект. Проверено: GUI поднялся, BUILD DONE + MAINLOOP в логе
4. Тесты прогнаны: test_engines 170/0, test_script_presets ok,
   test_obsidian_check ok

## Сборка exe (26.10) — сделано

**Рабочая релизная сборка: `release/TextTools/`** (one-dir, ~97 MB):
`TextTools.exe` + `_internal/` (Python, tkinter, словарь pymorphy3).
Запуск двойным кликом / ярлыком. Рядом с exe создаются gui_config.json,
logs/, reports/ (APP_DIR-патч). Данные не покидают машину.

**Frozen-патчи (работают и в обычном запуске — поведение не меняют):**
- `gui_ctk.pyw`: BUNDLE_DIR (_MEIPASS) vs APP_DIR (папка exe).
  chdir(APP_DIR); REPORTS_DIR/HISTORY_FILE/STOP_FILE/логи = APP_DIR.
- `run_internal`: frozen → [exe, --tool-run, modname, *args] self-run.
- `tool_cmd()` helper: find_cjk/phrase_check → self-run в exe.
- `gui_ctk.main()`: early-dispatch `--tool-run <mod> [args...]` —
  импорт tools.<mod> (или find_cjk) и вызов main(args), без GUI.
- `core/text_parser.py`: STOP_FILE от папки exe при frozen.
- `gui_config.py`: CONFIG_FILE от папки exe при frozen.
- `tabs_settings.py`: DOC_DIR (доки в _MEIPASS) vs APP_DIR.
- `tabs_vault.py`: все 5 subprocess-вызовов через tool_cmd().

**PyInstaller one-file на Python 3.14 сломан** (известный баг 6.x:
"Failed to load Python DLL python314.dll / LoadLibrary" — instaloader
issue 2636, gallery-dl #9345). One-dir работает стабильно. Если появится
PyInstaller с фиксом — one-file собирается той же спекой
(textools.spec, заменить onedir на one-file). Диагностические сборки:
archive/build_artifacts_2026-10-26/{dist_debug,dist_of,dist_dir,...}.

**Команда пересборки:**
py -3.14 -m PyInstaller gui_ctk.pyw --onedir --name TextTools --windowed --collect-all customtkinter --collect-all tkinterdnd2 --collect-all pymorphy3 --add-data "tools/*.yaml;tools" --hidden-import find_cjk --distpath release --workpath build_release

**Ярлыки** («TextTools GUI.lnk», рабочий стол + корень проекта):
target = release\TextTools\TextTools.exe.

**Проверки после чистки кода (26.10, все зелёные):**
pyflakes 0 замечаний; test_engines 170/0; test_script_presets ok;
test_obsidian_check ok; GUI smoke (exe и pythonw) — BUILD DONE +
MAINLOOP; CLI: integrity/obsidian-check/orphan-finder на демо-полигоне.

**Мёртвый код 26.10 — отключён комментариями (не удалён):**
shutil x5, Counter, defaultdict, re, yaml, tp, read_text, hashlib,
FONT, sys; consistency.terms_lower, phrase_check.k, yo_audit.idx+
by_wrong, merge_finder f-string. Все — осиротевшие после рефакторинга
01.10-25.10, функционал не задет.

## Дальше (TODO)

1. Обновить память агента под актуальный формат (textools-meta)
2. git: юзер коммитит сам (.gitignore, 17 файлов правок,
   AGENTS_HANDOFF.md, textools.spec - новые)
3. Икономия размера: numpy (20 MB) приходит с pymorphy3 — заменить
   движок словаря нельзя, но можно чистить dist от лишних PIL/numpy
   субмодулей, если понадобится
4. Если захочется one-file: ждать фикс PyInstaller на py3.14 или
   собирать с py3.13 (исходники совместимы, нужны пакеты в 3.13)

## Запуск

- Релиз: release/TextTools/TextTools.exe (или ярлык «TextTools GUI»)
- Разработка: `textools_gui.bat` или `pythonw gui_ctk.pyw`
