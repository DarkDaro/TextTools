#!/usr/bin/env python3
"""Гейт GUI: вся проверка интерфейса одним прогоном (04.12).

Когда запускать: перед выпуском GUI-чанков, перед пушем и при разборе
«а что вообще сломалось» — вместо ручного обхода слоёв по одному.

Слои по порядку:
  1. статика: audit_map (CLI↔GUI↔движки), audit_buttons (канал
     отклика у каждой command=), audit_keys (справочник конфига),
     log_audit (записи журнала: ключи i18n, \n, теги);
  2. базелин: pytest test (с дисплем 406, без — 405+1 skipped);
  3. живые сценарии: 10 корневых test_*.py (настройки, помодоро,
     меню, fit, smoke, stale-guard, пресеты, прямой запуск…);
  4. клик-приёмка: tools/acceptance_click.py — все кнопки с
     классификацией OK/WARN/SKIP/FAIL; перед ней — log_audit --live:
     каждый ключ журнала рендерится в реальном окне, теги красятся.

Гигиена: gui_config.json снапшотится байтово до живого слоя (шаги 3-4)
и восстанавливается после него — прогон гейта не мутирует настройки
пользователя. Нужен дисплей: Xvfb :77 или живой рабочий стол.

Запуск:
  python tools/gui_gate.py            # полный гейт
  python tools/gui_gate.py --fast     # без клик-приёмки (быстрый контур)
  python tools/gui_gate.py --list     # список шагов без запуска
  python tools/gui_gate.py --only pytest   # только шаги, имя которых
                                           # содержит подстроку (через запятую)

Коды возврата: 0 — все шаги зелёные; 1 — есть провал (имена шагов в
журнале); 2 — нет дисплея для живого слоя.
"""
import os
import subprocess
import time
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

import gui_config

PY = sys.executable
STATIC = [
    ("audit_map (карта CLI↔GUI↔движки)", [PY, "tools/audit_map.py"]),
    ("audit_buttons (канал отклика command=)", [PY, "tools/audit_buttons.py"]),
    ("audit_keys (конфиг ↔ Cfg.get)", [PY, "tools/audit_keys.py"]),
    ("log_audit (записи журнала)", [PY, "tools/log_audit.py"]),
]
BASELINE = [
    ("pytest test (базелин)", [PY, "-m", "pytest", "test", "-q"]),
]
SCENARIOS = [
    (name, [PY, name])
    for name in (
        "test_gui.py", "test_gui_smoke.py", "test_gui_fit.py",
        "test_gui_buttons.py", "test_edit_menu.py",
        "test_pomodoro_gui.py", "test_settings.py",
        "test_stale_guard.py", "test_script_presets.py",
        "test_launch_alias.py",
    )
]
ACCEPTANCE = [
    ("log_audit --live (рендер журнала)", [PY, "tools/log_audit.py", "--live"]),
    ("acceptance_click (клик-приёмка)", [PY, "tools/acceptance_click.py"]),
]


def run_step(name, cmd, timeout):
    """Один шаг: печать дайджеста с временем, True при rc=0."""
    print(f"--- {name}")
    t0 = time.time()
    try:
        # 06.12: UTF-8 с обеих сторон — шаги гейта пишут русский текст,
        # без encoding на Windows cp1251-читатель умирает, вывод None
        p = subprocess.run(cmd, cwd=HERE, timeout=timeout,
                           capture_output=True, text=True,
                           encoding="utf-8", errors="replace",
                           env={**os.environ,
                                "PYTHONIOENCODING": "utf-8:replace"})
    except subprocess.TimeoutExpired:
        print(f"    ПРОВАЛ: таймаут {timeout}s")
        return False
    dt = time.time() - t0
    lines = [l for l in (p.stdout or "").splitlines() if l.strip()]
    tail = lines[-1] if lines else ""
    print(f"    rc={p.returncode}  [{dt:5.1f}s]  {tail[:120]}")
    if p.returncode != 0:
        print("    --- последние строки stdout:")
        for l in lines[-12:]:
            print(f"    | {l[:160]}")
        err = [l for l in (p.stderr or "").splitlines() if l.strip()]
        print("    --- последние строки stderr:")
        for l in err[-6:]:
            print(f"    | {l[:160]}")
        return False
    return True


def _arg_value(argv, flag):
    if flag in argv:
        i = argv.index(flag)
        if i + 1 < len(argv):
            return argv[i + 1]
    return ""


def _select_steps(steps, only):
    tokens = [t.strip().lower() for t in only.split(",") if t.strip()]
    if not tokens:
        return steps
    picked = []
    for idx, step in enumerate(steps, 1):
        name = step[0].lower()
        if any(tok == str(idx) or tok in name for tok in tokens):
            picked.append(step)
    return picked


def main():
    if "--help" in sys.argv[1:] or "-h" in sys.argv[1:]:
        print(__doc__)
        return 0
    fast = "--fast" in sys.argv
    steps = STATIC + BASELINE
    if not fast:
        steps += SCENARIOS + ACCEPTANCE
    only = _arg_value(sys.argv[1:], "--only")
    if only:
        steps = _select_steps(steps, only)
        if not steps:
            print(f"Нет шагов под --only {only!r}; список: --list")
            return 1
    if "--list" in sys.argv[1:]:
        for idx, (name, cmd) in enumerate(steps, 1):
            print(f"{idx:2d}. {name}  [{' '.join(cmd)}]")
        return 0
    need_display = not fast  # сценарии и приёмка требуют дисплей
    if need_display and sys.platform != "win32" and not os.environ.get("DISPLAY"):
        print("Нет DISPLAY: живой слой (сценарии, приёмка) не пойдёт.")
        print("Подними Xvfb: Xvfb :77 -screen 0 1280x900x24 &  и export DISPLAY=:77")
        return 2

    config = gui_config.CONFIG_FILE
    snapshot = config.read_bytes() if config.exists() else None
    failed = []
    timings = []
    gate_t0 = time.time()
    try:
        for name, cmd in steps:
            timeout = 900 if "acceptance_click" in cmd[-1] else 300
            s0 = time.time()
            if not run_step(name, cmd, timeout):
                failed.append(name)
            timings.append((time.time() - s0, name))
    finally:
        if snapshot is not None:
            config.write_bytes(snapshot)
        elif config.exists():
            config.unlink()
        gui_config.reload()

    total = len(steps)
    print(f"\n=== ИТОГ гейта GUI: {total - len(failed)}/{total} зелёные, "
          f"всего {time.time() - gate_t0:5.1f}s ===")
    # профиль времени: самые долгие шаги первыми — видно, что жрёт прогон
    for dt, name in sorted(timings, reverse=True)[:5]:
        print(f"    {dt:6.1f}s  {name}")
    if failed:
        print("Провалены:")
        for name in failed:
            print(f"  - {name}")
        return 1
    print("SYNC-качество: гейт GUI пройден.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
