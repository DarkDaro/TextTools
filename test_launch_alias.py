#!/usr/bin/env python3
"""Прямой запуск gui_ctk.pyw — проводка обработчиков живая (05.12).

Живая машина 05.12: после обновления все кнопки падали
«Внутренняя ошибка: 'NoneType' object has no attribute 'log_line' /
'_reports_dir'». Причина: обработчики вкладок берут приложение
кликом из модуля (from gui_ctk import _app), но при прямом запуске
файла (pythonw gui_ctk.pyw / exe) модуль живёт как __main__, и
«import gui_ctk» поднимает второй экземпляр с _app=None. Фикс —
алиас sys.modules в gui_ctk.pyw; здесь же регресс-тест.

Проверяет: `python gui_ctk.pyw --selftest` — реальный прямой запуск
как скрипт — SELFTEST ok:true и wiring:true (обработчик через
from gui_ctk import _app видит то же приложение, что и окно).

Запуск: python test_launch_alias.py (дисплей: Xvfb :77 / рабочий
стол; входит в гейт tools/gui_gate.py).
Код возврата: 0 — проводка живая на прямом запуске; 1 —
воспроизвелся двойной модуль (кнопки будут падать на живой машине).
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

fails = []


def check(name, cond, detail=""):
    print(("  ok  " if cond else "ПРОВАЛ") + f" {name}"
          + (f" — {detail}" if detail else ""))
    if not cond:
        fails.append(name)


p = subprocess.run([sys.executable, str(HERE / "gui_ctk.pyw"), "--selftest"],
                   capture_output=True, text=True, timeout=180)
line = next((l for l in p.stdout.splitlines()
             if l.startswith("SELFTEST ")), "")
info = {}
if line:
    try:
        info = json.loads(line[len("SELFTEST "):])
    except Exception:
        pass
check("прямой запуск: selftest rc=0", p.returncode == 0,
      (info.get("error") or p.stderr.strip()[-100:]))
check("selftest: ok=true", info.get("ok") is True, str(info.get("error")))
check("wiring: обработчик видит живой app (не второй экземпляр)",
      info.get("wiring") is True, str(info.get("wiring")))

print(f"Итого: ок {3 - len(fails)}, провал {len(fails)}")
sys.exit(1 if fails else 0)
