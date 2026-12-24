"""Автотест интерфейса textools (24.10, UI_DESIGN.md, раздел 10).

Проверяет: у каждой кнопки есть обработчик, безопасные кнопки реально
кликаются (запуск инструментов подменён заглушкой), вкладки и горячие
клавиши синхронизированы, история путей, журнал (поиск, очистка,
масштаб), тосты. С 05.11 — геометрия кнопок и сверка схемы
docs/BUTTONS.md с кодом (блок [11], test_gui_buttons.py).
Конфиг пользователя восстанавливается байт-в-байт.

Запуск: py -3.14 test_gui.py
"""
import importlib.util
import os
import shutil
import sys
import tempfile
import time
import traceback
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))

# 24.12: собственный временный конфиг вместо боевого gui_config.json
_TMP_CFG_DIR = Path(tempfile.mkdtemp(prefix="tt_gui_"))
if not os.environ.get("TEXTOOLS_CONFIG"):
    os.environ["TEXTOOLS_CONFIG"] = str(_TMP_CFG_DIR / "gui_config.json")

import customtkinter as ctk  # noqa: E402

import gui_config  # noqa: E402


def _load_gui_ctk():
    """gui_ctk лежит .pyw-файлом — обычный import его не видит
    (.pyw есть в суффиксах исходников только на Windows)."""
    from importlib.machinery import SourceFileLoader
    path = str(HERE / "gui_ctk.pyw")
    loader = SourceFileLoader("gui_ctk", path)
    spec = importlib.util.spec_from_loader("gui_ctk", loader)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["gui_ctk"] = mod
    loader.exec_module(mod)
    return mod


# 04.11: раньше test_gui требовал симлинк gui_ctk.py — без него падала
# даже коллекция pytest. Грузим тем же способом, что и test_settings.
gui_ctk = _load_gui_ctk()

CONFIG = gui_config.CONFIG_FILE

# 24.10: кнопки, которые запускают инструменты. Кликаем их, подменив
# run_internal/run_cmd — реальные процессы и запись файлов не нужны.
RUN_BUTTONS = {
    "Найти кандидатов", "Проверить имена", "Построить матрицу",
    "Показать недостающие падежи", "Добавить кандидатов в реестр",
    "MOC-заметки персонажей", "Построить статистику",
    "Построить стилистический отчёт", "Orphans",
    "Битые ссылки", "Дубликаты", "Целостность", "Найти штампы",
    "Проверить всё (6 проверок)",
    "Проверить заметки", "Найти иероглифы",
    "Почистить штампы", "Запустить чистку эмодзи",
    "Запустить чистку мусора", "Запустить чистку пробелов",
    "Проверить кодировки", "Запустить типографику", "Заменить иконки",
    "Экспорт в Word", "Найти эхо-фразы", "Найти пассив",
    "Заменить",
    "Найти проблемные символы", "Починить UTF-8", "Вырезать мусор",
    "Проверить", "Заменить слово", "Запустить", "Проверить пути",
    "Показать / восстановить бэкапы",
    "Показать старые бэкапы / Архивировать", "Сохранить сейчас",
    "Найти старые копии и ярлыки", "Создать свежий ярлык",
    "Полная проверка (doctor)",
}

# 24.10: служебные кнопки без запуска инструментов: кликаем и смотрим,
# что действие отработало без исключения (лог вырос).
UTILITY_BUTTONS = {"Проверить пути", "Сохранить сейчас",
                   "Зависимости", "Сведения в буфер",
                   "Найти скрипты",
                   # 23.11: таймер «Помодоро» — действия логируются,
                   # процессов не запускают
                   "Пропустить фазу", "Обнулить счётчик"}

# 24.10: опасные (запись/удаление/внешние программы) — только привязка
# обработчика, без клика
SKIP_BUTTONS = {
    "Сбросить всё", "Открыть конфиг", "Открыть журнал",
    "Открыть папку отчётов", "Открыть список паразитов",
    "Открыть инструкцию", "Сбросить размер окна", "Ё/Е-аудит (витрина)",
    "Стоп", "Отчёт", "...", "▾", "Файл", "Сброс", "Очистить",
    "Копировать всё", "Найти",
    # 23.11: «Старт»/«Пауза» — реальный отсчёт таймера «Помодоро»,
    # клик в тесте оставил бы тикающий after-цикл; сама логика фаз
    # покрыта test/test_pomodoro.py и test_pomodoro_gui.py
    "Старт", "Пауза",
}

failures = []


def check(name, cond, detail=""):
    if cond:
        print(f"  ok  {name}")
    else:
        failures.append(f"{name}: {detail}")
        print(f"  FAIL {name} {detail}")


def collect_buttons(w):
    if isinstance(w, ctk.CTkButton):
        yield w
    for child in w.winfo_children():
        yield from collect_buttons(child)


def main():
    app = None
    scripts_root = None
    try:
        # 04.11: изолированные условия. Заглушка внешнего скрипта —
        # раньше проверка «все» не уходит как имя» зависела от настроенных
        # внешних скриптов; старые пути <key>_recent — теперь они только
        # читаются как запасной вариант (миграция в gui.path_history).
        scripts_root = Path(tempfile.mkdtemp(prefix="tt_scripts_"))
        (scripts_root / "char_search.py").write_text(
            '"""Поиск персонажей (заглушка теста)."""\n'
            'import sys\n'
            'print("--vault", sys.argv)\n', encoding="utf-8")
        os.environ["TEXTOOLS_SCRIPTS_DIR"] = str(scripts_root)
        gui_config.CFG.set("names_input_recent",
                           [f"C:/old/path_{i}" for i in range(5)])
        app = gui_ctk.App()
        for _ in range(6):
            app.update()
            time.sleep(0.15)

        print("[1] кнопки")
        buttons = list(collect_buttons(app))
        check("кнопки найдены", len(buttons) > 40, f"всего {len(buttons)}")
        unbound = [b.cget("text") for b in buttons
                   if b.cget("command") is None]
        check("у всех кнопок есть command", not unbound, str(unbound[:5]))

        # 05.11: версия в заголовке окна — чтобы старую копию было видно
        # сразу; сверяется с единым источником textools.__version__
        import textools as _cli
        check("заголовок окна показывает версию",
              f"textools {_cli.__version__}" in app.title())

        print("[2] клики безопасных кнопок")
        calls = []
        orig_internal = gui_ctk.run_internal
        orig_cmd = gui_ctk.run_cmd
        orig_begin = app.begin_run

        def fake_internal(mod, args):
            calls.append(("internal", mod, tuple(args)))

        def fake_cmd(cmd):
            calls.append(("cmd", tuple(cmd)))

        gui_ctk.run_internal = fake_internal
        gui_ctk.run_cmd = fake_cmd
        app.begin_run = lambda: True
        skipped = set()
        try:
            for b in buttons:
                text = b.cget("text")
                if text in RUN_BUTTONS or text in UTILITY_BUTTONS:
                    before = len(calls)
                    log_before = len(app._log_panel.get_text())
                    try:
                        b.invoke()
                        app.update()
                        # запуск мог не состояться из-за незаполненного
                        # поля — тогда в журнале появляется подсказка
                        started = len(calls) > before
                        logged = len(app._log_panel.get_text()) > log_before
                        check(f"клик «{text}»", started or logged,
                              "ни запуска, ни сообщения")
                    except Exception as e:
                        check(f"клик «{text}»", False, repr(e))
                elif text in SKIP_BUTTONS:
                    if text not in skipped:
                        skipped.add(text)
                        check(f"опасная «{text}» только с обработчиком",
                              b.cget("command") is not None)
        finally:
            gui_ctk.run_internal = orig_internal
            gui_ctk.run_cmd = orig_cmd
            app.begin_run = orig_begin

        # 23.11: клик «Пропустить фазу» запускает перерыв (автостарт),
        # и динамическая подпись таймера остаётся «Пауза» — останавливаем
        # отсчёт, чтобы сверка docs/BUTTONS.md снова видела «Старт»
        try:
            _pomo = app._tabs["Помодоро"]
            _pomo.engine.reset()
            _pomo._refresh()
        except Exception:
            pass

        # 04.11: условие изолированное — заглушка char_search установлена
        # через TEXTOOLS_SCRIPTS_DIR, запуск прямой: «все» в поле
        # персонажа должно означать «проверить всех», а не имя.
        repl_tab = app._tabs["Замены"]
        gui_ctk.run_cmd = fake_cmd  # после цикла кликов подмена снята
        try:
            repl_tab.f_cs_vault.set("C:/tmp/cs_vault")
            repl_tab.f_cs_char.set("все")
            repl_tab._run_char_search()
        finally:
            gui_ctk.run_cmd = orig_cmd
        char_calls = [c for c in calls if c[0] == "cmd"
                      and any("char_search" in str(x) for x in c[1])]
        check("«все» не уходит как имя персонажа",
              bool(char_calls) and all("все" not in c[1] for c in char_calls),
              str(char_calls[:1]))
        repl_tab.f_cs_char.set("")
        repl_tab.f_cs_vault.set("")

        # 24.10: кнопка реальной записи краснеет по галочке «Применить»
        repl = app._tabs["Замены"]
        b_md = next(b for b in buttons if b.cget("text") == "Заменить")
        repl.c_apply.var.set(False)
        app.update()
        calm = b_md.cget("fg_color")
        repl.c_apply.var.set(True)
        app.update()
        hot = b_md.cget("fg_color")
        check("кнопка записи краснеет по галочке", calm != hot,
              f"{calm} -> {hot}")
        repl.c_apply.var.set(False)

        print("[3] вкладки и индикатор")
        for label in app._tabs:
            app._goto_tab(label)
            app.update()
            check(f"вкладка «{label}»", app.nb.get() == label
                  and app._current_tab == label
                  and app._tab_pill.cget("text") == label,
                  f"{app.nb.get()} / {app._current_tab}")

        print("[4] горячие клавиши")
        app._goto_tab("Имена персонажей")
        app.update()
        app.focus_force()
        app.nb.focus_set()
        app.update()
        third = list(app._tabs)[2]
        for _ in range(3):
            app.event_generate("<Control-Key-3>")
            app.update()
            time.sleep(0.05)
            if app._current_tab == third:
                break
        check(f"Ctrl+3 → «{third}»", app._current_tab == third,
              app._current_tab)
        # 05.11: с добавлением «Писателям» журнал стал седьмой вкладкой;
        # 23.11: добавилось «Помодоро» — журнал стал восьмой
        for _ in range(3):
            app.event_generate("<Control-Key-8>")
            app.update()
            time.sleep(0.05)
            if app._current_tab == gui_ctk.LOG_TAB:
                break
        check("Ctrl+8 → журнал", app._current_tab == gui_ctk.LOG_TAB,
              app._current_tab)

        # 24.10: быстрая смена вкладок не должна оставлять пустое окно
        app._goto_tab("Замены")
        app._goto_tab(gui_ctk.LOG_TAB)
        for _ in range(8):
            app.update()
            time.sleep(0.05)
        check("быстрая смена вкладок: журнал виден",
              app._log_panel.winfo_ismapped() == 1,
              f"mapped={app._log_panel.winfo_ismapped()}")

        app.runner.status_fn("выполняется: тест")
        app.update()
        check("статус обновляется", "тест" in app.status.cget("text"),
              app.status.cget("text"))
        app.status.configure(text="готов")

        print("[5] история путей")
        vault_tab = app._tabs["Хранилище"]
        field = vault_tab.f_vault
        for i in range(12):
            field._remember(f"C:/tmp/path_{i}")
        hist = field._history_list()
        check("история ограничена 10", len(hist) == 10, str(len(hist)))
        check("свежий путь сверху", hist[0] == "C:/tmp/path_11", hist[0])
        field._remember("C:/tmp/path_5")
        hist = field._history_list()
        check("дубль поднят наверх", hist[0] == "C:/tmp/path_5"
              and hist.count("C:/tmp/path_5") == 1, str(hist[:3]))
        stored = gui_config.CFG.get("gui.path_history")
        check("история в gui.path_history",
              isinstance(stored, dict) and stored.get("vault_input"),
              str(type(stored)))
        # 04.11: старый ключ <key>_recent больше не пишется, но должен
        # читаться: поле имён видит старую историю после обновления.
        names_hist = app._tabs["Имена персонажей"].f_input._history_list()
        check("старые 5 путей не потерялись",
              len(names_hist) == 5 and names_hist[0] == "C:/old/path_0",
              str(names_hist[:2]))

        print("[6] журнал")
        log = app._log_panel
        app._goto_tab(gui_ctk.LOG_TAB)
        app.update()
        log.clear()
        log.append("строка раз\n")
        log.append("строка два\n", "ok")
        check("запись в журнал", "строка два" in log.get_text())
        log.search_var.set("строка")
        log.run_search()
        app.update()
        check("поиск с подсветкой", "найдено: 2"
              in log.search_label.cget("text"),
              log.search_label.cget("text"))
        check("тег найденного существует",
              bool(log.text.tag_ranges("found")))
        log.clear_search()
        check("сброс поиска", not log.text.tag_ranges("found")
              and log.search_var.get() == "")
        old = log._font_size
        log.zoom(1)
        check("масштаб журнала", log._font_size == old + 1
              and gui_config.CFG.get("ui.log_font") == old + 1)
        log.zoom(-1)
        log.copy_all()
        check("копирование журнала", "строка" in app.clipboard_get())

        # 24.10: умный автоскролл — вверх не утаскивает, возврат вниз следит
        log.clear()
        for i in range(120):
            log.append(f"строка {i}\n")
        app.update()
        log._sync_follow()
        check("слежение у низа", log._follow is True,
              f"follow={log._follow}")

        log.text.yview_moveto(0)
        app.update()
        log._sync_follow()
        top = log.text.yview()[0]
        log.append("новая строка при прокрутке вверх\n")
        app.update()
        check("прокрутка вверх останавливает слежение",
              log._follow is False and abs(log.text.yview()[0] - top) < 0.01,
              f"follow={log._follow} top={log.text.yview()[0]}")

        log.text.yview_moveto(1.0)
        app.update()
        log._sync_follow()
        log.append("снова внизу\n")
        app.update()
        check("возврат вниз включает слежение",
              log._follow is True and log.text.yview()[1] > 0.99,
              f"follow={log._follow} bottom={log.text.yview()[1]}")

        log.clear()
        check("очистка журнала", log.get_text() == "")

        # 24.10: лимит строк применяется без перезапуска
        gui_config.CFG.set("ui.log_limit", 600)
        for i in range(1000):
            log.append(f"строка {i}\n")
        total = int(log.text.index("end-1c").split(".")[0])
        check("лимит строк журнала", total <= 900, f"строк {total}")
        gui_config.CFG.set("ui.log_limit", 5000)
        log.clear()

        print("[7] тема и тосты")
        app._on_theme_change("light")
        app.update()
        check("светлая тема", ctk.get_appearance_mode().lower() == "light")
        app._on_theme_change("dark")
        app.update()
        check("тёмная тема", ctk.get_appearance_mode().lower() == "dark")
        app.toast("проверка", "info", beep=False)
        app.update()
        check("тост показан", len(gui_ctk.App._toast_stack) > 0)
        for win in list(gui_ctk.App._toast_stack):
            try:
                win.destroy()
            except Exception:
                pass
        gui_ctk.App._toast_stack.clear()

        print("[8] настройки окна и журнала")
        settings = app._tabs["Настройки"]
        check("в настройках есть папка отчётов",
              hasattr(settings, "f_report_dir"))
        check("в настройках есть лимит журнала",
              hasattr(settings, "f_log_limit"))
        # 24.10: плейсхолдер должен быть виден и без textvariable
        settings.f_log_limit.set("")
        app.focus_set()
        app.update()
        try:
            settings.f_log_limit.entry._entry_focus_out()
        except Exception:
            pass
        app.update()
        check("плейсхолдер поля виден",
              settings.f_log_limit.entry._placeholder_text_active is True)
        settings.f_log_limit.entry.insert(0, "8888")
        settings.f_log_limit._on_edit()
        check("ввод без KeyRelease попадает в конфиг",
              str(gui_config.CFG.get("ui.log_limit")) == "8888",
              str(gui_config.CFG.get("ui.log_limit")))
        settings.f_log_limit.set("7000")
        check("лимит журнала сохранён",
              str(gui_config.CFG.get("ui.log_limit")) == "7000",
              str(gui_config.CFG.get("ui.log_limit")))

        # 25.10: «Выкл» — отдельный флаг script_preset, а не очистка полей.
        saved_preset = gui_config.CFG.get("script_preset", "auto")
        saved_fields = {key: field.get()
                        for key, field in settings._script_fields.items()}
        test_paths = {key: f"C:/tmp/{key}.py"
                      for key in settings._script_fields}
        for key, field in settings._script_fields.items():
            field.set(test_paths[key])
        settings._on_preset("Выкл")
        check("«Выкл» не стирает ручные пути",
              all(field.get() == test_paths[key]
                  for key, field in settings._script_fields.items()),
              str({key: field.get()
                   for key, field in settings._script_fields.items()}))
        from wrappers import script_path
        check("«Выкл» отключает запуск внешних скриптов",
              all(script_path(key) == "" for key in settings._script_fields),
              str({key: script_path(key) for key in settings._script_fields}))
        settings._on_preset("Вручную")
        check("«Вручную» возвращает сохранённые пути",
              all(field.get() == test_paths[key]
                  for key, field in settings._script_fields.items()),
              str({key: field.get()
                   for key, field in settings._script_fields.items()}))
        settings._fill_auto(switch=False)
        from wrappers import script_preset
        check("«Найти скрипты» не меняет ручной пресет",
              script_preset() == "manual", script_preset())
        for key, field in settings._script_fields.items():
            field.set(saved_fields.get(key, ""))
        gui_config.CFG.set("script_preset", saved_preset)
        settings.preset.set({"auto": "Авто", "manual": "Вручную",
                             "off": "Выкл"}.get(saved_preset, "Авто"))
        settings._update_preset_hint()

        reports_dir = Path(tempfile.gettempdir()) / "textools_reports_check"
        settings.f_report_dir.set(str(reports_dir))
        resolved = app._reports_dir()
        check("папка отчётов применяется",
              resolved == reports_dir and resolved.is_dir(), str(resolved))

        vault_tab.f_vault.set("C:/tmp/set_test")
        check("PathField.set пишет значение",
              vault_tab.f_vault.get() == "C:/tmp/set_test",
              vault_tab.f_vault.get())

        def find_check(key):
            for w in buttons_and_all:
                if getattr(w, "key", None) == key:
                    return w
            return None

        def all_widgets(w):
            yield w
            for c in w.winfo_children():
                yield from all_widgets(c)

        buttons_and_all = list(all_widgets(app))
        cc = find_check("confirm_close")
        check("настройка подтверждения закрытия есть", cc is not None)
        if cc is not None:
            cc.var.set(False)
            cc._save()
            check("подтверждение закрытия выключается",
                  gui_config.CFG.get("confirm_close") is False)
            cc.var.set(True)
            cc._save()

        check("настройка размера окна есть",
              find_check("remember_geometry") is not None)
        check("настройка «не создавать .bak» есть",
              find_check("obs_no_bak") is not None)
        check("поле расширений для иероглифов есть",
              find_check("cjk_ext") is not None)
        settings.f_cjk_ext.set("MD, txt")
        settings._check_cjk_ext()
        check("расширения CJK нормализуются",
              settings.f_cjk_ext.get() == ".md,.txt",
              settings.f_cjk_ext.get())
        settings.f_log_limit.set("100")
        settings._check_log_limit()
        check("лимит журнала не ниже 500",
              settings.f_log_limit.get() == "5000",
              settings.f_log_limit.get())
        settings.f_log_limit.set("7000")
        rt = find_check("remember_tab")
        check("настройка последней вкладки есть", rt is not None)
        if rt is not None:
            app._goto_tab("Чистка")
            gui_config.CFG.set("ui.last_tab", "Имена персонажей")
            rt.var.set(False)
            rt._save()
            app._save_ui_state()
            check("без запоминания вкладка не пишется",
                  gui_config.CFG.get("ui.last_tab") == "Имена персонажей",
                  str(gui_config.CFG.get("ui.last_tab")))
            rt.var.set(True)
            rt._save()

        app.reset_geometry()
        check("размер окна сброшен",
              gui_config.CFG.get("ui.geometry") == ""
              and "x" in app.geometry(), str(app.geometry()))

        check("фоновая задача запускается",
              app.begin_background("тест-витрина") is True)
        app.update()
        check("фоновая задача блокирует кнопки",
              app._bg_active and str(app._stop_btn.cget("state")) == "normal")
        check("второй запуск при фоне отклоняется",
              app.begin_run() is False)
        app.stop_all()
        check("стоп ставит флаг", gui_ctk.STOP_FILE.exists())
        app.finish_background()
        app.update()
        check("фоновая задача завершается",
              not app._bg_active
              and str(app._stop_btn.cget("state")) == "disabled"
              and not gui_ctk.STOP_FILE.exists())

        # 24.10: восстановление эмодзи гасит dry-run и бэкап
        clean_tab = app._tabs["Чистка"]
        clean_tab.c_res.var.set(True)
        app.update()
        check("восстановление гасит dry-run",
              str(clean_tab.c_dry.cget("state")) == "disabled",
              str(clean_tab.c_dry.cget("state")))
        clean_tab.c_res.var.set(False)
        app.update()

        # 24.10: мягкая остановка не убивает процесс мгновенно
        class _DummyProc:
            killed = False

            def kill(self):
                self.killed = True

        dummy = gui_ctk.Runner(lambda *a: None, lambda *a: None, app)
        dummy.running = True
        dummy._run_id = 1
        dummy.proc = _DummyProc()
        dummy.stop()
        time.sleep(0.4)
        check("стоп ждёт, а не убивает сразу", not dummy.proc.killed)
        dummy.running = False
        time.sleep(0.2)
        try:
            gui_ctk.STOP_FILE.unlink(missing_ok=True)
        except Exception:
            pass

        # 24.10: витрина открывается модально и закрывается без следов
        import review_dialog
        win = review_dialog.show(
            app, [("фраза", "", "f.md", 1, "…фраза…")],
            lambda pairs: [("ok\n", "ok")])
        app.update()
        check("витрина открывается", win.winfo_exists() == 1)
        check("витрина модальная", win.grab_current() is not None)
        try:
            win.grab_release()
        except Exception:
            pass
        win.destroy()
        app.update()

        gui_config.CFG.set("sound", False)
        app._on_done(1, 1.0, stopped=True)
        check("остановка не считается ошибкой",
              app.status.cget("text") == "остановлено",
              app.status.cget("text"))
        for win in list(gui_ctk.App._toast_stack):
            try:
                win.destroy()
            except Exception:
                pass
        gui_ctk.App._toast_stack.clear()
        app.status.configure(text="готов")

        print("[9] новые инструменты")
        calls2 = []
        orig_int2 = gui_ctk.run_internal
        orig_cmd2 = gui_ctk.run_cmd
        try:
            gui_ctk.run_internal = lambda mod, args: calls2.append(
                ("internal", mod, tuple(args)))
            gui_ctk.run_cmd = lambda cmd: calls2.append(("cmd", tuple(cmd)))
            vault_tab.f_obs.set("C:/tmp/vault")
            vault_tab.c_obs_fix.var.set(True)
            gui_config.CFG.set("obs_no_bak", True)
            vault_tab._run_obsidian()
            vault_tab.f_cjk.set("C:/tmp/vault")
            vault_tab.c_cjk_json.var.set(False)
            gui_config.CFG.set("cjk_ext", ".md")
            vault_tab._run_cjk()
        finally:
            gui_ctk.run_internal = orig_int2
            gui_ctk.run_cmd = orig_cmd2
        obs = [c for c in calls2 if c[0] == "internal"]
        cjk = [c for c in calls2 if c[0] == "cmd"]
        check("obsidian-check запускается с --fix, без --exit-zero",
              bool(obs) and obs[0][1] == "obsidian_check"
              and "--fix" in obs[0][2] and "--exit-zero" not in obs[0][2],
              str(obs[:1]))
        check("настройка «не создавать .bak» доходит до obsidian-check",
              bool(obs) and "--no-bak" in obs[0][2], str(obs[:1]))
        check("find_cjk запускается отдельным процессом",
              bool(cjk) and any("find_cjk.py" in str(x) for x in cjk[0][1]),
              str(cjk[:1]))
        check("расширения из настроек доходят до find_cjk",
              bool(cjk) and "--ext" in cjk[0][1], str(cjk[:1]))
        check("find_cjk запускается без --exit-zero",
              bool(cjk) and "--exit-zero" not in cjk[0][1], str(cjk[:1]))
        orig_beep = gui_ctk._toast_beep
        orig_flag = gui_ctk._cfg_flag
        try:
            gui_ctk._toast_beep = lambda level: None
            gui_ctk._cfg_flag = lambda *args, **kwargs: False
            app.runner._label = "find_cjk"
            app._on_done(1, 0.1)
            check("find_cjk: код 1 — «есть замечания»",
                  app.status.cget("text") == "есть замечания",
                  app.status.cget("text"))
        finally:
            gui_ctk._toast_beep = orig_beep
            gui_ctk._cfg_flag = orig_flag
            app.status.configure(text="готов")

        print("[10] состояние окна")
        app._save_ui_state()
        check("геометрия сохранена",
              str(gui_config.CFG.get("ui.geometry", "")).count("x") == 1,
              str(gui_config.CFG.get("ui.geometry")))
        check("вкладка сохранена",
              gui_config.CFG.get("ui.last_tab") in app._tabs,
              str(gui_config.CFG.get("ui.last_tab")))

        # 05.11: геометрический аудит кнопок и сверка схемы
        # docs/BUTTONS.md с кодом — ловит кнопку, которой нет на экране
        # (не упакована, лежит поверх другой, обрезана, без command).
        print("[11] геометрия и схема кнопок")
        import test_gui_buttons as tgb
        tgb.failures.clear()
        problems = tgb.audit_app(app, print_header=False)
        check("геометрия кнопок: без перекрытий, обрезов и мёртвых",
              not problems, "; ".join(problems[:3]))
        check("схема docs/BUTTONS.md синхронна с кодом",
              tgb.check_sync(tgb.collect_map(app),
                             out=lambda s: print(f"       {s}")),
              "python test_gui_buttons.py --fix-docs")

        # 30.11: регрессия «молчащих кнопок». NameError в run_internal
        # тонал в stderr (у .pyw его никто не видит): кнопки
        # «Обновление», doctor, смоук выглядели мёртвыми — окна занято,
        # запуска нет, прогресс не идёт. Теперь: подпись запуска по-русски
        # и сетка безопасности report_callback_exception.
        print("[12] подпись запуска и сетка безопасности")
        captured = {}
        orig_runner_run = app.runner.run
        orig_begin2 = app.begin_run
        try:
            app.begin_run = lambda: True

            def fake_runner_run(cmd, cwd=None, label=None):
                captured["cmd"] = tuple(str(x) for x in cmd)
                captured["label"] = label

            app.runner.run = fake_runner_run
            gui_ctk.run_internal("app_check", [])
            check("run_internal подписывает запуск по-русски",
                  captured.get("label") == "полная проверка",
                  str(captured.get("label")))
            check("run_internal собирает команду на tools.<модуль>",
                  bool(captured) and "app_check" in captured["cmd"][2],
                  str(captured.get("cmd", ())))
            gui_ctk.run_internal("no_such_module_xyz", [])
            check("неизвестный модуль — подпись по имени",
                  captured.get("label") == "no_such_module_xyz",
                  str(captured.get("label")))
        finally:
            app.runner.run = orig_runner_run
            app.begin_run = orig_begin2

        toasts_before = len(gui_ctk.App._toast_stack)
        log_before = len(app._log_panel.get_text())
        app.report_callback_exception(
            ValueError, ValueError("тестовый сбой callback"), None)
        app.update()
        check("сбой callback виден в журнале",
              len(app._log_panel.get_text()) > log_before
              and "Внутренняя ошибка" in app._log_panel.get_text())
        check("сбой callback виден тостом",
              len(gui_ctk.App._toast_stack) > toasts_before)
        for win in list(gui_ctk.App._toast_stack):
            try:
                win.destroy()
            except Exception:
                pass
        gui_ctk.App._toast_stack.clear()

        # 03.12: подмена строк (ui_lang=en) — вкладка «Чистка» целиком
        # по-английски. Окно строится заново: tr() читает язык на каждый
        # вызов, но виджеты собираются один раз — проверяется пересборка.
        app.destroy()
        print("[en] подмена строк: вкладка «Чистка» (ui_lang=en)")
        gui_config.CFG.set("ui_lang", "en")
        app2 = gui_ctk.App()
        try:
            for _ in range(6):
                app2.update()
            texts = []

            def _walk_texts(w):
                try:
                    texts.append(str(w.cget("text")))
                except Exception:
                    pass
                for c in w.winfo_children():
                    _walk_texts(c)

            for w in app2.winfo_children():
                _walk_texts(w)
            cl = app2._tabs["Чистка"]
            check("«Запустить чистку эмодзи» переведена",
                  cl.b_emoji.cget("text") == "Run emoji clean",
                  cl.b_emoji.cget("text"))
            check("«Следы ИИ» переведена",
                  cl.b_ai.cget("text") == "AI traces (report)",
                  cl.b_ai.cget("text"))
            for want in ("Run garbage clean", "Run whitespace clean",
                         "Check encodings", "Replace icons",
                         "Run separator clean",
                         "1. Emoji and smiley clean",
                         "2. Garbage and CJK clean",
                         "3. Whitespace and blank lines clean",
                         "4. Encodings: convert to UTF-8",
                         "5. Emoji → SVG icons in the interface",
                         "6. Junk separator clean",
                         "Report only (dry-run)", "Apply changes",
                         "Folder or file:", "Minimum run:",
                         "Restore .bak", "Keep line breaks (2 spaces)"):
                check(f"«{want}» на экране",
                      want in texts,
                      str([t for t in texts if want.split()[0] in t][:4]))

            # 03.12: вкладка «Замены» — та же пересборка app2
            rp = app2._tabs["Замены"]
            check("«Заменить слово» переведена",
                  rp.b_fix_word.cget("text") == "Replace word",
                  rp.b_fix_word.cget("text"))
            check("плейсхолдер персонажа переведён",
                  rp.f_cs_char.entry.get() == ""
                  and "empty = all" in str(rp.f_cs_char.entry.cget(
                      "placeholder_text")),
                  str(rp.f_cs_char.entry.cget("placeholder_text")))
            for want in ("1. Text replace (md_replace)",
                         "2. md_replace special modes (diagnostics and "
                         "repair)",
                         "3. Character names by registry (char_search)",
                         "4. Regex replace in a folder (refile)",
                         "Vault:", "Find:", "Replace with:",
                         "Regex (pattern)", "No backup", "Replace",
                         "Find problem characters", "Fix UTF-8",
                         "Strip junk", "Apply", "Check", "Replace word",
                         "Run", "Pattern (regex):", "Replacement:",
                         "Extensions:", "Character:",
                         "Word (incorrect):",
                         "Report only (dry-run)", "Fix old names (--fix)"):
                check(f"«{want}» на экране",
                      want in texts,
                      str([t for t in texts if want.split()[0] in t][:4]))

            # 03.12: вкладка «Хранилище» — та же пересборка app2
            for want in ("Broken links", "Duplicates", "Integrity",
                         "Orphans", "Check all (6 checks)",
                         "Vault folder:", "Folder or file:",
                         "Obsidian note validator (obsidian-check)",
                         "CJK and encoding corruption (find_cjk)",
                         "Fix the unambiguous (--fix)",
                         "Save the report to the reports folder",
                         "Save the full report as JSON", "Check notes",
                         "Find CJK"):
                check(f"«{want}» на экране",
                      want in texts,
                      str([t for t in texts if want.split()[0] in t][:4]))

            # 03.12: вкладка «Имена персонажей» — та же пересборка app2
            for want in ("The registry (YAML) — what it is",
                         "Step 1 — find name candidates (registry-builder)",
                         "Step 2 — check texts against the registry "
                         "(consistency)",
                         "Step 3 — the mention matrix (who appears where)",
                         "Registry case forms (pymorphy3)",
                         "Candidates -> registry (no manual copying)",
                         "Character MOC notes (Obsidian)",
                         "Character list and title check",
                         "Find candidates", "Check names",
                         "Build the matrix", "Show missing cases",
                         "Add candidates to the registry",
                         "Character list (log)",
                         "Check name (availability)",
                         "Texts (folder):", "Registry (yaml):",
                         "Save to:", "Min. mentions:",
                         "Fill into the registry",
                         "Candidates (yaml):", "Names (comma-separated):",
                         "Apply (fill into the registry)",
                         "Notes folder:", "Create notes",
                         "Append to existing", "Character MOC notes",
                         "Texts (folder/file):", "Title or name:"):
                check(f"«{want}» на экране",
                      want in texts,
                      str([t for t in texts if want.split()[0] in t][:4]))
            check("примечание Consistency переведено",
                  any("Consistency reads this file and checks whether"
                      in t for t in texts), "")

            # 03.12: вкладка «Писателям» — та же пересборка app2
            wr = app2._tabs["Писателям"]
            check("«Запустить АНТИРЕШИМОСТЬ» переведена",
                  any(t == "Run ANTIRESONANCE" for t in texts), "")
            check("«Найти штампы» переведена",
                  any(t == "Find clichés" for t in texts), "")
            check("«Почистить паразитов» переведена",
                  any(t == "Clean parasites" for t in texts), "")
            check("«Ё/Е-аудит (витрина)» переведена",
                  any(t.startswith("Ё/Е audit (showcase)") for t in texts),
                  "")
            check("«Экспорт в Word» переведена",
                  any(t == "Export to Word" for t in texts), "")
            for want in ("1. ANTIRESONANCE — forbidden vocabulary and "
                         "pathos",
                         "2. AI-text clichés and officialese",
                         "3. Stylistics: nearby repeats and long "
                         "sentences",
                         "4. Text statistics (volume, dialogues, "
                         "parasites)",
                         "5. Ё/Е audit",
                         "6. Typography: «guillemets», dashes, "
                         "punctuation",
                         "7. Export to Word",
                         "8. Echo phrases — repeated constructions "
                         "across chapters",
                         "Clean up (cut the hard ones)",
                         "Report only (do not change)",
                         "Selective (showcase)",
                         "Custom dictionary (yaml):",
                         "Character registry (yaml):",
                         "Repeat window (words):",
                         "Long sentence (words):",
                         "Build the stylistic report",
                         "Append to the CSV diary",
                         "Volume dynamics from the diary (--history)",
                         "Build the statistics",
                         "Texts (folder/file):", "Registry (yaml):",
                         "Non-breaking spaces",
                         "Proofread: find problems", "Run typography",
                         "From (.md):", "To (.docx):",
                         "Overwrite existing .docx",
                         "Chapters (folder/file):",
                         "Words in a phrase:", "Min. chapters:",
                         "In top:", "Find echo phrases",
                         "9. Passive voice — construction candidates",
                         "Find passive voice"):
                check(f"«{want}» на экране",
                      want in texts,
                      str([t for t in texts if want.split()[0] in t][:4]))

            # 03.12: шапка и каркас — навигация, статус, «Стоп», лого
            for want in ("Cleanup", "Replace", "Vault", "Characters",
                         "Writers", "Pomodoro", "Settings", "Journal"):
                check(f"вкладка «{want}» в навигации",
                      want in texts, "")
            check("статус «ready»",
                  app2.status.cget("text") == "ready",
                  app2.status.cget("text"))
            check("кнопка «Stop»",
                  app2._stop_btn.cget("text") == "Stop",
                  app2._stop_btn.cget("text"))
            check("подзаголовок лого переведён",
                  app2.nb._logo_sub.cget("text")
                  == "text tools for authors",
                  app2.nb._logo_sub.cget("text"))
            check("навигация «Журнал» переведена",
                  app2.nb._buttons["Журнал"].cget("text") == "Journal",
                  app2.nb._buttons["Журнал"].cget("text"))
            check("приветствие журнала по-английски",
                  "offline tools for authors"
                  in app2._log_panel.get_text(), "")
            check("Ctrl+7 всё ещё ведёт на «Журнал» (ключи русские)",
                  list(app2._tabs)[-1] == "Журнал", str(list(app2._tabs)))
        finally:
            app2.destroy()
            gui_config.CFG.set("ui_lang", "ru")
        check("ui_lang вернулся на русский",
              gui_config.CFG.get("ui_lang") == "ru")
    except Exception:
        failures.append("исключение")
        traceback.print_exc()
    finally:
        os.environ.pop("TEXTOOLS_SCRIPTS_DIR", None)
        if scripts_root is not None:
            shutil.rmtree(scripts_root, ignore_errors=True)
        if app is not None:
            try:
                app.destroy()
            except Exception:
                pass
        gui_config.reset()
        if os.environ.get("TEXTOOLS_CONFIG") == str(
                _TMP_CFG_DIR / "gui_config.json"):
            shutil.rmtree(_TMP_CFG_DIR, ignore_errors=True)

    print()
    if failures:
        print(f"ПРОВАЛ: {len(failures)}")
        for f in failures:
            print("  -", f)
        return 1
    print("ВСЕ ПРОВЕРКИ ПРОЙДЕНЫ")
    return 0


if __name__ == "__main__":
    sys.exit(main())
