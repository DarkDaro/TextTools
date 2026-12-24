# -*- coding: utf-8 -*-
"""Живой сценарий виджетов и диалогов, которые не видели аудиты (24.12).

  - PathField: меню «▾» (построение, выбор пути, пустая история),
    попадание набранного пути в историю по FocusOut;
  - EntryField: ввод с клавиатуры (KeyRelease) доносится до конфига;
  - HelpBox: сворачивание/разворачивание по клику, запоминание состояния;
  - Помодоро: диалог «Отвлечение» (причина и отмена) и окно отчёта
    (кнопка «Закрыть», закрытие раньше отложенного lift без TclError).
Запуск: python test_gui_widgets.py (нужен дисплей).
"""
import importlib.util
import os
import shutil
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

_TMP_CFG_DIR = Path(tempfile.mkdtemp(prefix="tt_widgets_"))
if not os.environ.get("TEXTOOLS_CONFIG"):
    os.environ["TEXTOOLS_CONFIG"] = str(_TMP_CFG_DIR / "gui_config.json")

import customtkinter as ctk  # noqa: E402
import gui_config  # noqa: E402
import widgets_ctk as wc  # noqa: E402
from core.i18n import tr  # noqa: E402

failures = []


def check(name, cond, detail=""):
    print(("  ok  " if cond else "  FAIL ") + name
          + ("" if cond else f" :: {detail}"))
    if not cond:
        failures.append(name)


def pump(app, seconds=0.25):
    end = time.time() + seconds
    while time.time() < end:
        app.update()
        time.sleep(0.02)


def walk(w):
    yield w
    for c in w.winfo_children():
        yield from walk(c)


class _FakeMenu:
    """Ловит пункты меню вместо реального tk_popup (без мыши)."""
    last = None

    def __init__(self, *a, **k):
        self.commands = []
        self.popup = None
        _FakeMenu.last = self

    def add_command(self, **kw):
        self.commands.append(kw)

    def tk_popup(self, x, y):
        self.popup = (x, y)

    def grab_release(self):
        pass


def main():
    from importlib.machinery import SourceFileLoader
    loader = SourceFileLoader("gui_ctk", str(HERE / "gui_ctk.pyw"))
    spec = importlib.util.spec_from_loader("gui_ctk", loader)
    gui = importlib.util.module_from_spec(spec)
    sys.modules["gui_ctk"] = gui
    loader.exec_module(gui)

    app = gui.App()
    pump(app, 0.4)
    callback_errors = []
    app.report_callback_exception = lambda exc, val, tb: callback_errors.append(
        f"{getattr(exc, '__name__', exc)}: {val}")
    try:
        print("[1] PathField: история «▾» и FocusOut")
        pf = wc.PathField(app, "Тест", "test.widgets_path", gui_config.CFG,
                          file_mode="dir")
        pump(app, 0.1)
        orig_menu = wc.tk.Menu
        wc.tk.Menu = _FakeMenu
        try:
            pf._show_recent()
            m = _FakeMenu.last
            check("пустая история: один неактивный пункт",
                  len(m.commands) == 1
                  and m.commands[0].get("state") == "disabled"
                  and m.popup is not None, str(m.commands))

            d1 = str(HERE / "test")
            d2 = str(HERE / "tools")
            pf._remember(d1)
            pf._remember(d2)
            pf._remember(d1)  # повтор поднимает наверх, без дубля
            rec = pf._history_list()
            check("история: свежие сверху, дублей нет",
                  rec == [d1, d2], str(rec))

            pf._show_recent()
            m = _FakeMenu.last
            check("меню истории строится по записям",
                  [c["label"] for c in m.commands] == [d1, d2],
                  str([c["label"] for c in m.commands]))
            m.commands[1]["command"]()
            pump(app, 0.1)
            check("выбор пункта меню ставит путь в поле и конфиг",
                  pf.get() == d2
                  and gui_config.CFG.get("test.widgets_path") == d2,
                  pf.get())
            check("кнопка «▾» привязана к меню истории",
                  callable(pf._recent_btn._command))
        finally:
            wc.tk.Menu = orig_menu

        pf.var.set(str(HERE / "docs"))
        # CTkEntry.bind вешает обработчик на внутренний tk.Entry
        pf.entry._entry.event_generate("<FocusOut>")
        pump(app, 0.1)
        check("FocusOut запоминает набранный путь в истории",
              pf._history_list()[:1] == [str(HERE / "docs")],
              str(pf._history_list()))

        print("[2] EntryField: ввод с клавиатуры")
        ef = wc.EntryField(app, "Тест", "test.widgets_entry",
                           gui_config.CFG, placeholder="подсказка")
        pump(app, 0.1)
        ef.entry.insert(0, "новое значение")
        ef.entry.event_generate("<KeyRelease>")
        pump(app, 0.15)
        check("KeyRelease обновляет var и конфиг",
              ef.get() == "новое значение"
              and gui_config.CFG.get("test.widgets_entry")
              == "новое значение",
              f"{ef.get()!r} / {gui_config.CFG.get('test.widgets_entry')!r}")

        print("[3] HelpBox: сворачивание и запоминание")
        gui_config.CFG.set("ui.help.test_widgets", False)
        hb = wc.HelpBox(app, "Пояснение для проверки сворачивания.",
                        key="test_widgets")
        pump(app, 0.15)
        check("HelpBox стартует свёрнутым",
              not hb._body.winfo_ismapped()
              and hb._arrow.cget("text") == "▸"
              and bool(hb._hint.cget("text")),
              f"mapped={hb._body.winfo_ismapped()} arrow={hb._arrow.cget('text')}")
        hb._toggle()
        pump(app, 0.15)
        check("клик разворачивает и пишет состояние",
              hb._body.winfo_ismapped()
              and hb._arrow.cget("text") == "▾"
              and not hb._hint.cget("text")
              and gui_config.CFG.get("ui.help.test_widgets") is True,
              f"mapped={hb._body.winfo_ismapped()} cfg={gui_config.CFG.get('ui.help.test_widgets')}")
        top = ctk.CTkToplevel(app)
        top.geometry("700x300")
        hb2 = wc.HelpBox(top, "Пояснение для проверки сворачивания.",
                         key="test_widgets")
        pump(app, 0.25)
        check("новый HelpBox помнит раскрытое состояние",
              hb2._body.winfo_ismapped() and hb2._arrow.cget("text") == "▾",
              f"mapped={hb2._body.winfo_ismapped()} "
              f"arrow={hb2._arrow.cget('text')} "
              f"cfg={gui_config.CFG.get('ui.help.test_widgets')!r} "
              f"key={hb2._cfg_key} manager={hb2._body.winfo_manager()!r}")
        hb2._toggle()
        pump(app, 0.1)
        check("повторный клик сворачивает и пишет False",
              not hb2._body.winfo_ismapped()
              and gui_config.CFG.get("ui.help.test_widgets") is False,
              f"mapped={hb2._body.winfo_ismapped()} "
              f"cfg={gui_config.CFG.get('ui.help.test_widgets')!r}")
        hb.pack_forget()
        top.destroy()

        print("[3b] HelpBox без явного ключа: ключ стабилен между запусками")
        import hashlib
        txt = "Стабильный ключ справки"
        want_key = "ui.help.h" + hashlib.sha1(
            txt[:60].encode("utf-8")).hexdigest()[:8]
        check("help_key_for не зависит от PYTHONHASHSEED",
              wc.help_key_for(txt) == want_key.split(".")[-1],
              wc.help_key_for(txt))
        hb3 = wc.HelpBox(app, txt)
        pump(app, 0.1)
        check("HelpBox без key получает стабильный ключ",
              hb3._cfg_key == want_key, hb3._cfg_key)
        hb3.pack_forget()

        print("[4] Помодоро: диалог «Отвлечение»")
        p = app._tabs["Помодоро"]
        orig_dialog = ctk.CTkInputDialog

        class _FakeDialog:
            answer = None

            def __init__(self, **k):
                pass

            def get_input(self):
                return _FakeDialog.answer

        ctk.CTkInputDialog = _FakeDialog
        try:
            before = len(p.engine.interruptions)
            _FakeDialog.answer = None
            p._on_interrupt()
            check("отмена диалога ничего не записывает",
                  len(p.engine.interruptions) == before,
                  str(p.engine.interruptions[-2:]))

            _FakeDialog.answer = "  телефон  "
            p._on_interrupt()
            check("причина отвлечения записана без пробелов",
                  len(p.engine.interruptions) == before + 1
                  and p.engine.interruptions[-1] == "телефон",
                  str(p.engine.interruptions[-2:]))

            _FakeDialog.answer = "   "
            p._on_interrupt()
            check("пустая причина пишется как «без причины»",
                  len(p.engine.interruptions) == before + 2
                  and p.engine.interruptions[-1] == "без причины",
                  str(p.engine.interruptions[-2:]))
        finally:
            ctk.CTkInputDialog = orig_dialog

        print("[5] Помодоро: окно отчёта и его «Закрыть»")
        p._show_report_window("Проверка отчёта", ["строка 1", "строка 2"])
        pump(app, 0.1)
        dlgs = [w for w in walk(app) if isinstance(w, ctk.CTkToplevel)]
        check("окно отчёта создано", len(dlgs) == 1, str(dlgs))
        if dlgs:
            dlg = dlgs[0]
            btns = [w for w in walk(dlg) if isinstance(w, ctk.CTkButton)]
            check("в окне отчёта одна кнопка «Закрыть»",
                  len(btns) == 1
                  and str(btns[0].cget("text")) == tr("pomo.close"),
                  str([str(b.cget("text")) for b in btns]))
            if btns:
                btns[0].invoke()
            pump(app, 0.1)
            check("«Закрыть» уничтожает окно отчёта",
                  not dlg.winfo_exists())

        # окно закрывают раньше отложенного lift (200 мс)
        p._show_report_window("Быстрое закрытие", ["строка"])
        pump(app, 0.05)
        quick = [w for w in walk(app) if isinstance(w, ctk.CTkToplevel)]
        if quick:
            quick[-1].destroy()
        pump(app, 0.4)
        check("закрытие окна до отложенного lift — без ошибок callback",
              not callback_errors, str(callback_errors))

        print("[6] отложенные after CTkToplevel после закрытия — не шумят")
        tl = ctk.CTkToplevel(app)
        pump(app, 0.1)
        tl.destroy()
        try:
            tl._set_scaled_min_max()
            dead_val, dead_tb = None, None
        except Exception:
            import sys as _sys
            _, dead_val, dead_tb = _sys.exc_info()
        check("падение after закрытого CTkToplevel распознаётся как шум",
              dead_val is not None
              and app._dead_window_noise(dead_val, dead_tb) is True,
              repr(dead_val))
        try:
            raise RuntimeError("не шум")
        except RuntimeError:
            import sys as _sys
            _, real_val, real_tb = _sys.exc_info()
        check("обычная ошибка шумом не считается",
              app._dead_window_noise(real_val, real_tb) is False)
    finally:
        try:
            app.destroy()
        except Exception:
            pass
        gui_config.reset()
        if os.environ.get("TEXTOOLS_CONFIG") == str(
                _TMP_CFG_DIR / "gui_config.json"):
            shutil.rmtree(_TMP_CFG_DIR, ignore_errors=True)

    print("ИТОГ:", "виджеты и диалоги в порядке" if not failures
          else f"ПРОВАЛЫ: {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
