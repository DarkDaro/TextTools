#!/usr/bin/env python3
"""Точечный зонд одной кнопки GUI: что происходит при клике.

Дополнение к acceptance_click: тот — полный обход всех кнопок при
выпуске, этот — разбор конкретной кнопки при подозрении (WARN, «молчит»,
«что вообще делает?»). По клику печатает всё, что можно поймать:
рост счётчиков команд/диалогов, строки журнала, дельту gui_config,
stderr колбэка (tkinter сообщает об ошибке колбэка в stderr, не поднимая
исключение — без этого зонд глохнет как раз на «молчаливых»).
Реальных запусков и сети нет — все движки и диалоги перехвачены,
конфиг после прогона восстанавливается побайтово.

Запуск:
  python tools/probe_click.py --tab Настройки --button «Русский»
  python tools/probe_click.py --tab Помодоро            # без кликов:
                                                        # список кнопок
--tab/--button — подстроки без учёта регистра. Код возврата:
  0 — клик дал отклик (команда/диалог/журнал/конфиг);
  1 — тишина или ошибка колбэка (то, что ищем);
  2 — кнопка/вкладка не найдена.
Метод: docs/AUDIT_METHOD.md (уровень 4), реестр — docs/TOOLBOX.md.
"""
import contextlib
import functools
import io
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

# 24.12: зонд работает на временной копии конфига — боевой файл не трогаем
import os as _os  # noqa: E402
import shutil as _shutil  # noqa: E402
import tempfile as _tempfile  # noqa: E402

_OWN_CFG = not _os.environ.get("TEXTOOLS_CONFIG")
_TMP_CFG_DIR = Path(_tempfile.mkdtemp(prefix="tt_probe_"))
if _OWN_CFG:
    _os.environ["TEXTOOLS_CONFIG"] = str(_TMP_CFG_DIR / "gui_config.json")
    import atexit
    atexit.register(_shutil.rmtree, _TMP_CFG_DIR, True)

args = sys.argv[1:]
if "--help" in args or "-h" in args:
    print(__doc__)
    sys.exit(0)


def arg_value(name):
    return args[args.index(name) + 1] if name in args else None


want_tab = arg_value("--tab")
want_btn = arg_value("--button")

import importlib.util
from importlib.machinery import SourceFileLoader

loader = SourceFileLoader("gui_ctk", str(HERE / "gui_ctk.pyw"))
spec = importlib.util.spec_from_loader("gui_ctk", loader)
gui = importlib.util.module_from_spec(spec)
sys.modules["gui_ctk"] = gui
loader.exec_module(gui)

# --- перехват запусков и диалогов (как в acceptance_click) ---
state = {"cmd": 0, "dialog": 0}
gui.run_internal = lambda m, args, **k: state.__setitem__(
    "cmd", state["cmd"] + 1) or print(f"  run_internal: {m} {args}")
gui.run_cmd = lambda cmd, **k: state.__setitem__(
    "cmd", state["cmd"] + 1) or print(f"  run_cmd: {cmd}")
app = gui.App()
app.begin_run = lambda: True
try:
    app.runner.run = lambda cmd, **k: state.__setitem__(
        "cmd", state["cmd"] + 1) or print(f"  runner.run: {cmd}")
except Exception:
    pass

import tkinter.messagebox as mb
for name in ("showinfo", "showwarning", "showerror",
             "askyesno", "askokcancel"):
    setattr(mb, name, lambda *a, **k: state.__setitem__(
        "dialog", state["dialog"] + 1) or True)

import tkinter.filedialog as _fd
for name in ("askopenfilename", "askdirectory", "asksaveasfilename",
             "askopenfilenames"):
    setattr(_fd, name, lambda *a, **k: state.__setitem__(
        "dialog", state["dialog"] + 1) or str(HERE / "test" / "sample.txt"))

import review_dialog
review_dialog.show_review = lambda *a, **k: state.__setitem__(
    "dialog", state["dialog"] + 1)


class _FakeInput:
    def get_input(self):
        state["dialog"] += 1
        return "тест (зонд)"


gui.ctk.CTkInputDialog = lambda **k: _FakeInput()
import tkinter.simpledialog as sd
sd.askstring = lambda *a, **k: "тест (зонд)"

for _ in range(6):
    app.update()
    time.sleep(0.02)

# --- журнал и конфиг ---
log_lines = []
orig_log = app.log_line


def fake_log(msg, tag=None):
    log_lines.append(f"[{tag or 'info'}] {str(msg).strip()}")
    return orig_log(msg, tag)


app.log_line = fake_log

import gui_config as gcfg
import tkinter as tk

CONFIG_FILE = gcfg.CONFIG_FILE
CONFIG_BYTES = CONFIG_FILE.read_bytes() if CONFIG_FILE.exists() else None


def walk(w):
    yield w
    for c in w.winfo_children():
        yield from walk(c)


def restore_config():
    if CONFIG_BYTES is not None:
        CONFIG_FILE.write_bytes(CONFIG_BYTES)
    elif CONFIG_FILE.exists():
        CONFIG_FILE.unlink()
    gcfg.reload()


def find_tab():
    for lbl in app._tabs:
        if want_tab.lower() in lbl.lower():
            return lbl
    return None


CTkButton = gui.ctk.CTkButton

if want_tab is None:
    print("Вкладки:", ", ".join(app._tabs))
    restore_config()
    app.destroy()
    sys.exit(0)

tab = find_tab()
if tab is None:
    print(f"Вкладка с «{want_tab}» не найдена")
    restore_config()
    app.destroy()
    sys.exit(2)

app.nb.set(tab)
for _ in range(6):
    app.update()
    time.sleep(0.03)

buttons = []
for w in walk(app._tabs[tab]):
    if isinstance(w, CTkButton):
        try:
            if w.cget("command") is None:
                continue
            if str(w.cget("state")) == "disabled":
                continue
            buttons.append((str(w.cget("text")).strip(), w))
        except Exception:
            pass

if want_btn is None:
    print(f"[{tab}] кнопки без клика:")
    for text, _w in buttons:
        print(f"  «{text}»")
    restore_config()
    app.destroy()
    sys.exit(0)

targets = [(t, w) for t, w in buttons if want_btn.lower() in t.lower()]
if not targets:
    print(f"[{tab}] кнопка с «{want_btn}» не найдена")
    restore_config()
    app.destroy()
    sys.exit(2)

exit_code = 0
print = functools.partial(print, flush=True)
for text, w in targets:
    c0, d0 = state["cmd"], state["dialog"]
    before_cfg = dict(gcfg._load())
    log_lines.clear()
    buf = io.StringIO()
    err = None
    with contextlib.redirect_stderr(buf):
        try:
            w.invoke()
        except Exception as e:
            err = f"{type(e).__name__}: {e}"
        for _ in range(4):
            app.update()
            time.sleep(0.02)
    after_cfg = dict(gcfg._load())
    cfg_keys = sorted(k for k in set(before_cfg) | set(after_cfg)
                      if before_cfg.get(k) != after_cfg.get(k))
    noise = buf.getvalue().strip()
    responded = (state["cmd"] > c0 or state["dialog"] > d0
                 or log_lines or cfg_keys)
    print(f"\n== «{text}» == отклик: {'ДА' if responded else 'НЕТ'}")
    if state["cmd"] > c0:
        print(f"  команды: +{state['cmd'] - c0}")
    if state["dialog"] > d0:
        print(f"  диалоги: +{state['dialog'] - d0}")
    for ln in log_lines:
        print(f"  журнал: {ln}")
    if cfg_keys:
        print(f"  конфиг: {', '.join(cfg_keys)}")
    if noise:
        print(f"  stderr: {noise[:400]}")
        exit_code = 1
    if err:
        print(f"  исключение: {err}")
        exit_code = 1
    if not responded and not noise and not err:
        exit_code = 1

restore_config()
app.destroy()
print("\nКонфиг восстановлен из снапшота.")
sys.exit(exit_code)
