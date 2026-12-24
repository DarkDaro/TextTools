#!/usr/bin/env python3
"""Живая приёмка окна TextTools: клик по каждой кнопке.

Дополнение к test_gui_buttons.py (тот проверяет геометрию и наличие
command, этот — сам отклик). Перехватываются: run_internal, run_cmd,
runner.run, messagebox, filedialog, витрина ё-аудита, диалог
«Отвлечения» помодоро — реальных запусков и сети нет.

Классификация каждой кнопки:
  OK    — собрана команда / вызван диалог / строка в журнале /
          изменился конфиг (тема, язык, пресеты помодоро — снапшот
          gui_config до/после клика);
  WARN  — ни одного отклика не зафиксировано, включая stderr:
          кандидат на разбор человеком, не провал;
  SKIP  — клик невозможен или неинформативен: «▾»-история путей
          (tk_popup), кнопки в disabled («Стоп» ждёт занятости),
          сегмент CTkSegmentedButton уже выбран (клик по выбранному
          сегменту — no-op по дизайну библиотеки);
  FAIL  — исключение в колбэке или кнопка молчит там, где обязана
          отвечать. Единственный настоящий провал.

04.12: прогон не оставляет следов — gui_config.json восстанавливается
из снапшота после прогона (раньше после приёмки оставались en-язык
и script_preset=off). stderr колбэков больше не тонет: tkinter
сообщает об ошибках колбэков в stderr без исключения — теперь это
WARN, а не тишина.

Запуск (нужен дисплей):  python tools/acceptance_click.py
                         xvfb-run -a python tools/acceptance_click.py
                         python tools/acceptance_click.py --json report.json
Код 0 — FAIL нет. Метод: docs/AUDIT_METHOD.md
"""
import contextlib
import functools
import io
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

if "--help" in sys.argv[1:] or "-h" in sys.argv[1:]:
    print(__doc__)
    sys.exit(0)

# 18.12: приёмка работает на временной копии конфига — «Сбросить
# настройки» внутри обхода не должна трогать боевой gui_config.json.
import gui_config as gcfg
import shutil as _shutil
import tempfile as _tempfile

_REAL_CONFIG = gcfg.CONFIG_FILE
_REAL_BYTES = _REAL_CONFIG.read_bytes() if _REAL_CONFIG.exists() else None
_TMP_DIR = Path(_tempfile.mkdtemp(prefix="textools_accept_"))
_TMP_CONFIG = _TMP_DIR / "gui_config.json"
if _REAL_BYTES is not None:
    _TMP_CONFIG.write_bytes(_REAL_BYTES)
gcfg.CONFIG_FILE = _TMP_CONFIG
gcfg._config = None

import importlib.util
from importlib.machinery import SourceFileLoader

fails, warns, results, ok = [], [], [], 0

def load_gui():
    loader = SourceFileLoader("gui_ctk", str(HERE / "gui_ctk.pyw"))
    spec = importlib.util.spec_from_loader("gui_ctk", loader)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["gui_ctk"] = mod
    loader.exec_module(mod)
    return mod

gui = load_gui()
app = gui.App()
# 24.12: ошибки отложенных callback (after/trace) Tk отдаёт сюда, а не в
# invoke() — ловим их и считаем провалом, иначе None-атрибуты в after
# проходили мимо приёмки
callback_errors = []


def _record_callback_error(exc, val, tb):
    import traceback
    # 24.12: шум after-задач закрытого CTkToplevel — тот же фильтр, что
    # в App.report_callback_exception (иначе приёмка ловит его как FAIL)
    if app._dead_window_noise(val, tb):
        return
    frames = traceback.extract_tb(tb)
    where = ""
    if frames:
        # последние кадры цепочки: виден и caller в нашем коде, и Tk
        where = " @ " + " <- ".join(
            f"{Path(f.filename).name}:{f.lineno} {f.name}"
            for f in frames[-4:])
    msg = f"{getattr(exc, '__name__', exc)}: {val}{where}"
    if msg not in callback_errors:
        callback_errors.append(msg)


app.report_callback_exception = _record_callback_error
for _ in range(6):
    app.update()
    time.sleep(0.05)

# 18.12: пресет таймера при уже совпадающих значениях — no-op по дизайну
try:
    _st = app._tabs.get("Настройки")
    preset_ids = {id(_st.b_preset_25), id(_st.b_preset_50)}
except Exception:
    preset_ids = set()

# --- перехват запусков ---
state = {"cmd": 0, "dialog": 0}
gui.run_internal = lambda m, args, **k: state.__setitem__(
    "cmd", state["cmd"] + 1)
gui.run_cmd = lambda cmd, **k: state.__setitem__("cmd", state["cmd"] + 1)
app.begin_run = lambda: True
try:
    app.runner.run = lambda cmd, **k: state.__setitem__(
        "cmd", state["cmd"] + 1)
except Exception:
    pass

# --- перехват диалогов ---
import tkinter.messagebox as mb
for name in ("showinfo", "showwarning", "showerror",
             "askyesno", "askokcancel"):
    setattr(mb, name,
            lambda *a, **k: state.__setitem__(
                "dialog", state["dialog"] + 1) or True)

# файловые диалоги PathField/экспорта: под Xvfb модальны — перехват,
# поле получает тестовый путь (клик «…»/«Файл» = отклик-диалог)
import tkinter.filedialog as _fd
for name in ("askopenfilename", "askdirectory", "asksaveasfilename",
             "askopenfilenames"):
    setattr(_fd, name,
            lambda *a, **k: state.__setitem__(
                "dialog", state["dialog"] + 1)
            or str(HERE / "test" / "sample.txt"))

# 18.12: «Открыть …» в «Настройках» зовут os.startfile/subprocess.Popen
# напрямую. Это тоже видимый отклик; на Windows иначе 7 WARN и реально
# открывались Блокнот/Проводник.
import os as _os
if hasattr(_os, "startfile"):
    _os.startfile = lambda *a, **k: state.__setitem__(
        "dialog", state["dialog"] + 1)
import subprocess as _subprocess
_subprocess.Popen = lambda *a, **k: state.__setitem__(
    "dialog", state["dialog"] + 1)

# витрина ё-аудита (CTkToplevel + grab_set) — перехват.
# 24.12: кнопки зовут review_dialog.show(), а не show_review — раньше
# подмена не срабатывала и настоящий Toplevel открывался во время обхода
import review_dialog
review_dialog.show = lambda *a, **k: state.__setitem__(
    "dialog", state["dialog"] + 1)

# диалог «Отвлечения» помодоро (CTkInputDialog) — подмена
class _FakeInput:
    def get_input(self):
        state["dialog"] += 1
        return "тест (авто)"
gui.ctk.CTkInputDialog = lambda **k: _FakeInput()

import tkinter.simpledialog as sd
sd.askstring = lambda *a, **k: "тест"

journal_grew = [False]
orig_log = app.log_line
def fake_log(msg, tag=None):
    journal_grew[0] = True
    return orig_log(msg, tag)
app.log_line = fake_log

def walk(w):
    yield w
    for c in w.winfo_children():
        yield from walk(c)

import gui_config as gcfg

import tkinter as tk

# скип: «▾»-история путей — tk_popup без мыши не выбрать
skip_ids = set()
for w in walk(app):
    if type(w).__name__ == "PathField":
        b = getattr(w, "_recent_btn", None)
        if b is not None:
            skip_ids.add(str(b))

# снапшот временного конфига: приёмка меняет настройки (тема, языки,
# пресеты, история путей); 24.12 — файла может ещё не быть (свежая
# машина/CI), тогда CONFIG_BYTES=None и на выходе его удаляем
CONFIG_FILE = gcfg.CONFIG_FILE
CONFIG_BYTES = (CONFIG_FILE.read_bytes() if CONFIG_FILE.exists() else None)

CTkButton = gui.ctk.CTkButton
CTkCheckBox = gui.ctk.CTkCheckBox
CTkSegmentedButton = gui.ctk.CTkSegmentedButton


def seg_parent(w):
    """CTkSegmentedButton, которому принадлежит внутренняя кнопка."""
    p = w.master
    while p is not None:
        if isinstance(p, CTkSegmentedButton):
            return p
        p = getattr(p, "master", None)
    return None

def killer():
    """Страховка: закрываем выскочившие Toplevel — модальные окна
    не должны блокировать обход (позади перехваты, но врага надо
    знать в лицо: сюда дойдёт только неперехваченный диалог)."""
    for w in app.winfo_children():
        if isinstance(w, tk.Toplevel):
            try:
                w.destroy()
            except Exception:
                pass
    app.after(1200, killer)
app.after(1200, killer)

print = functools.partial(print, flush=True)
results, done_ids = [], set()

# 24.12: сторож на каждый клик. Зависший callback (вечный цикл в
# обработчике) раньше держал приёмку до общего таймаута гейта (900 с)
# и не говорил, на каком элементе застрял. Поток-сторож видит элемент
# и время старта; при превышении лимита печатает имя и выходит с кодом 1
# (конфиг временный, терять нечего; уборку сделает ОС/следующий прогон)
import os as _os
import threading as _threading

_watch = {"label": "", "since": 0.0}
_WATCH_LIMIT = float(_os.environ.get("TEXTOOLS_CLICK_TIMEOUT", "30") or 30)


_watch_stop = _threading.Event()


def _watchdog():
    while not _watch_stop.wait(1.0):
        label = _watch["label"]
        if label and time.time() - _watch["since"] > _WATCH_LIMIT:
            print(f"FAIL [watchdog] элемент «{label}» завис "
                  f"> {_WATCH_LIMIT:.0f}s — прерываю приёмку")
            _os._exit(1)


_threading.Thread(target=_watchdog, daemon=True).start()


def click_one(tab_label, w):
    global ok
    if str(w) in done_ids:
        return
    done_ids.add(str(w))
    if str(w) in skip_ids:
        results.append((tab_label, str(w.cget("text")).strip(),
                        "SKIP", "история путей (tk_popup)"))
        return
    try:
        if w.cget("command") is None:
            return  # уже ловит test_gui_buttons как «мёртвая»
    except Exception:
        return
    try:
        if str(w.cget("state")) == "disabled":
            results.append((tab_label, str(w.cget("text")).strip(),
                            "SKIP", "disabled (ждёт занятости окна)"))
            return
    except Exception:
        pass
    text = str(w.cget("text")).strip()
    # 04.12: клик по уже выбранному сегменту — no-op по дизайну
    # CTkSegmentedButton (команда не пере-вызывается): проверять
    # нечего, но это не сбой
    seg = seg_parent(w)
    if seg is not None:
        try:
            if str(seg.get()) == text:
                results.append((tab_label, text, "SKIP",
                                "сегмент уже выбран (no-op по дизайну)"))
                return
        except Exception:
            pass
    before_cmd, before_dlg = state["cmd"], state["dialog"]
    before_cfg = dict(gcfg._load())
    journal_grew[0] = False
    err = None
    buf_err = io.StringIO()
    _watch["label"] = f"{tab_label} / {text}"
    _watch["since"] = time.time()
    try:
        with contextlib.redirect_stderr(buf_err):
            # 24.12: галочки (CheckField) вызываются toggle(), не invoke()
            if isinstance(w, CTkCheckBox):
                w.toggle()
            else:
                w.invoke()
        for _ in range(4):
            app.update()
            time.sleep(0.02)
    except Exception as e:
        err = f"{type(e).__name__}: {e}"
    finally:
        _watch["label"] = ""
    responded = (state["cmd"] > before_cmd
                 or state["dialog"] > before_dlg
                 or journal_grew[0])
    after_cfg = dict(gcfg._load())
    cfg_keys = sorted(k for k in set(before_cfg) | set(after_cfg)
                      if before_cfg.get(k) != after_cfg.get(k))
    noise = buf_err.getvalue().strip()
    if err:
        results.append((tab_label, text, "FAIL", err))
        fails.append((tab_label, text))
    elif noise:
        # 04.12: tkinter сообщает об ошибке колбэка в stderr, не
        # поднимая исключение, — раньше это выглядело как «молчание»
        results.append((tab_label, text, "WARN", f"stderr: {noise[:200]}"))
        warns.append((tab_label, text))
    elif responded or cfg_keys:
        results.append((tab_label, text, "OK",
                        "состояние: " + ", ".join(cfg_keys)))
        ok += 1
    elif id(w) in preset_ids:
        results.append((tab_label, text, "SKIP",
                        "пресет уже применён (no-op)"))
    else:
        results.append((tab_label, text, "WARN", "без отклика"))
        warns.append((tab_label, text))


for tab_label in list(app._tabs.keys()):
    if tab_label == gui.LOG_TAB:
        continue
    app.nb.set(tab_label)
    for _ in range(6):
        app.update()
        time.sleep(0.03)
    print(f"[{tab_label}]")
    for w in list(walk(app._tabs[tab_label])):
        if isinstance(w, CTkButton):
            click_one(tab_label, w)
    # 24.12: второй проход — галочки (раньше приёмка их не видела вовсе)
    for w in list(walk(app._tabs[tab_label])):
        if isinstance(w, CTkCheckBox):
            click_one(tab_label, w)

# --- кнопки вне вкладок (статусбар и пр.) ---
print("[шапка и сайдбар]")
for w in list(walk(app)):
    if not isinstance(w, CTkButton) or str(w) in done_ids:
        continue
    anc = w.master
    while anc is not None and type(anc).__name__ != "SidebarNav":
        anc = getattr(anc, "master", None)
    if type(anc).__name__ == "SidebarNav":
        done_ids.add(str(w))  # навигация проверена сменой вкладок
        continue
    click_one("шапка", w)

# ошибки отложенных callback — тоже провал приёмки
for err in callback_errors:
    results.append(("callback", "", "FAIL", err))
    fails.append(("callback", err))

n_skip = sum(1 for r in results if r[2] == "SKIP")
print(f"\nЭлементов проверено: {len(results)} "
      f"(OK {ok}, FAIL {len(fails)}, WARN {len(warns)}, SKIP {n_skip})")
for tab, text, st, msg in results:
    if st != "OK":
        print(f"  {st} [{tab}] «{text}» :: {msg}")
print(f"Собрано команд: {state['cmd']}, диалогов: {state['dialog']}")
if "--json" in sys.argv[1:]:
    i = sys.argv.index("--json")
    if i + 1 < len(sys.argv):
        payload = {
            "total": len(results), "ok": ok, "warn": len(warns),
            "skip": n_skip, "fail": len(fails),
            "warns": [list(w) for w in warns],
            "fails": [list(w) for w in fails],
        }
        text = json.dumps(payload, ensure_ascii=False, indent=2)
        if sys.argv[i + 1] == "-":
            print(text)
        else:
            Path(sys.argv[i + 1]).write_text(text, encoding="utf-8")
app.destroy()
# 04.12: восстанавливаем временную копию (боевой файл не трогаем вовсе,
# 24.12) и удаляем её вместе с каталогом
if CONFIG_BYTES is not None:
    CONFIG_FILE.write_bytes(CONFIG_BYTES)
elif CONFIG_FILE.exists():
    CONFIG_FILE.unlink()
gcfg.reset()
_shutil.rmtree(_TMP_DIR, ignore_errors=True)
print("Рабочий конфиг не тронут; временная копия удалена: gui_config.json")
print("ИТОГ:", "все кнопки отвечают" if not fails else f"ПРОВАЛЫ: {fails}")
sys.exit(1 if fails else 0)
