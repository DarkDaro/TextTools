#!/usr/bin/env python3
"""Свип кнопок: у каждой command= должен быть канал видимого отклика.

Статический проход по tabs_*.py и gui_ctk.pyw: собирает методы-обработчики,
находит привязки command=self.X / lambda: self.X( и ищет в теле обработчика
маркеры отклика. Каналы: Runner/run_cmd/run_internal (тост+прогресс),
_toast/notify, статус-строка, messagebox/диалог, файловый диалог, clipboard,
текст в лог/поле. Обработчик без единого маркера — кандидат в «молчащие»;
кандидат читает человек: список — эвристика, приговор выносит живой клик
(tools/acceptance_click.py) или точечный зонд (tools/probe_click.py).

Запуск: python tools/audit_buttons.py
Код 0 — кандидатов нет; 1 — есть кандидаты на разбор.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
files = sorted(ROOT.glob("tabs_*.py")) + [ROOT / "gui_ctk.pyw"]

FEEDBACK = re.compile(
    r"runner\.run|run_cmd|run_internal|_toast|notify_fn|_set_status|"
    r"\bstatus\(|messagebox|askopen|asksave|askdirectory|clipboard|"
    r"_dialog|Dialog|\.insert\(|\.delete\(|_app\.|_begin_run|"
    r"\.set\(|configure\(text|_open_|_show_|_sync|_refresh|_reload|"
    r"_on_|_goto_tab|_update_tab_ui|report_callback|_check_|_run_|"
    r"_apply|_save|webbrowser|subprocess|Popen|\.launch|_pick")

total_cand = 0
for f in files:
    src = f.read_text(encoding="utf-8", errors="replace")
    lines = src.splitlines()
    # собираем методы класса: def name(...): ... до следующего def
    methods = {}
    cur = None
    for i, ln in enumerate(lines):
        m = re.match(r"    def (\w+)\(", ln)
        if m:
            cur = m.group(1)
            methods[cur] = []
        elif cur and (ln.startswith("    ") or ln.strip() == ""):
            methods[cur].append(i)
        elif cur:
            cur = None
    bodies = {k: "\n".join(lines[v[0]:v[-1] + 1]) if v else ""
              for k, v in methods.items()}
    # кнопки: command=self.X или command=lambda ... self.X(
    cmds = re.findall(
        r'command\s*=\s*(?:self\.(\w+)|lambda[^:]*:\s*self\.(\w+)\()', src)
    silent = set()
    for a, b in cmds:
        name = a or b
        if name in ("<lambda>",):
            continue
        body = bodies.get(name, "")
        if body and not FEEDBACK.search(body):
            silent.add(name)
    total_cand += len(silent)
    n_btn = len([1 for a, b in cmds])
    tag = "OK " if not silent else "!!!"
    print(f"{tag} {f.name}: {n_btn} привязок command, молчащих кандидатов: "
          f"{sorted(silent) if silent else 0}")
    for s in sorted(silent):
        print(f"      - {s}()")

sys.exit(1 if total_cand else 0)
