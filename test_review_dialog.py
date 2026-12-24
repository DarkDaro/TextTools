# -*- coding: utf-8 -*-
"""Живой сценарий витрины выбора (review_dialog, 24.12).

Витрина не входила в клик-приёмку: её кнопки открываются поверх окна
и живут отдельным Toplevel. Проверяем то, чего не видели аудиты:
  - счётчик «выбрано N из M» не учитывает мастер-галочки групп;
  - мастер-галочка «все» снимает/ставит строки своей группы;
  - «Применить» при пустом выборе не закрывает окно;
  - «Применить» с выбором закрывает окно и доносит пары до on_apply;
  - «Отмена» закрывает окно; callback не падает.
Запуск: python test_review_dialog.py (нужен дисплей).
"""
import os
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

_tmp_cfg = Path(tempfile.gettempdir()) / "textools_review_cfg.json"
os.environ.setdefault("TEXTOOLS_CONFIG", str(_tmp_cfg))

import customtkinter as ctk  # noqa: E402
import gui_config  # noqa: E402
from core.i18n import tr  # noqa: E402

failures = []


def check(name, cond, detail=""):
    print(("  ok  " if cond else "  FAIL ") + name
          + ("" if cond else f" :: {detail}"))
    if not cond:
        failures.append(name)


def walk(w):
    yield w
    for c in w.winfo_children():
        yield from walk(c)


def pump(app, seconds=0.25):
    end = time.time() + seconds
    while time.time() < end:
        app.update()
        time.sleep(0.02)


def labels(win):
    return [str(w.cget("text")) for w in walk(win)
            if isinstance(w, ctk.CTkLabel)]


def buttons(win):
    return [w for w in walk(win) if isinstance(w, ctk.CTkButton)]


def checkbox(win, text):
    for w in walk(win):
        if isinstance(w, ctk.CTkCheckBox) and str(w.cget("text")) == text:
            return w
    return None


def main():
    import importlib.util
    from importlib.machinery import SourceFileLoader
    loader = SourceFileLoader("gui_ctk", str(HERE / "gui_ctk.pyw"))
    spec = importlib.util.spec_from_loader("gui_ctk", loader)
    gui = importlib.util.module_from_spec(spec)
    sys.modules["gui_ctk"] = gui
    loader.exec_module(gui)

    import review_dialog
    app = gui.App()
    pump(app, 0.4)
    try:
        hits = [
            ("фраза", "замена", "f1.md", 1, "…фраза один…"),
            ("фраза", "замена", "f2.md", 2, "…фраза два…"),
            ("вторая", "", "f3.md", 3, "…вторая…"),
        ]
        applied = []
        win = review_dialog.show(
            app, hits, lambda pairs: (applied.append(list(pairs)),
                                      ["ok\n", "ok"])[1])
        pump(app, 0.3)
        want_all = tr("rv.selected").format(n=3, t=3)
        txts = labels(win)
        check("счётчик выбранного без двойного счёта групп",
              want_all in txts, str(txts[:8]))

        masters = [w for w in walk(win)
                   if isinstance(w, ctk.CTkCheckBox)
                   and str(w.cget("text")) == tr("rv.all")]
        check("мастер-галочки нарисованы", len(masters) == 2,
              str(len(masters)))
        if masters:
            masters[0].toggle()
            pump(app, 0.2)
            want_one = tr("rv.selected").format(n=1, t=3)
            check("снятие «все» выключает строки группы",
                  want_one in labels(win), str(labels(win)))
            masters[0].toggle()
            pump(app, 0.2)

        for m in masters:
            if not m.get():
                m.toggle()
        pump(app, 0.2)
        apply_btn = next((b for b in buttons(win)
                          if str(b.cget("text")) == tr("rv.apply_btn")), None)
        cancel_btn = next((b for b in buttons(win)
                           if str(b.cget("text")) == tr("rv.cancel")), None)
        check("кнопки «Применить» и «Отмена» на месте",
              apply_btn is not None and cancel_btn is not None)
        if apply_btn is not None:
            # пустой выбор: окно остаётся, on_apply не зовётся
            for w in walk(win):
                if isinstance(w, ctk.CTkCheckBox):
                    if w.get():
                        w.toggle()
            pump(app, 0.2)
            apply_btn.invoke()
            pump(app, 0.2)
            check("пустой выбор не закрывает витрину",
                  win.winfo_exists() == 1 and not applied,
                  f"applied={applied}")
            # выбор одной строки и применение
            row = next((w for w in walk(win)
                        if isinstance(w, ctk.CTkCheckBox)
                        and w not in masters), None)
            if row is not None:
                row.toggle()
            pump(app, 0.1)
            apply_btn.invoke()
            deadline = time.time() + 3
            while time.time() < deadline and not applied:
                app.update()
                time.sleep(0.05)
            check("«Применить» закрывает витрину и отдаёт пары",
                  bool(applied) and len(applied[0]) == 1,
                  str(applied))
            check("окно витрины уничтожено после применения",
                  not win.winfo_exists() if applied else True)

        # отмена закрывает окно
        win2 = review_dialog.show(
            app, [("фраза", "", "f.md", 1, "…фраза…")],
            lambda pairs: ["ok\n"])
        pump(app, 0.25)
        cancel2 = next((b for b in buttons(win2)
                        if str(b.cget("text")) == tr("rv.cancel")), None)
        if cancel2 is not None:
            cancel2.invoke()
        pump(app, 0.2)
        check("«Отмена» закрывает витрину", not win2.winfo_exists())
    finally:
        try:
            app.destroy()
        except Exception:
            pass
        gui_config.reset()
        try:
            _tmp_cfg.unlink()
        except OSError:
            pass

    print("ИТОГ:", "витрина в порядке" if not failures
          else f"ПРОВАЛЫ: {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
