"""textools GUI на CustomTkinter. 18.09: полная переделка UI.
Запуск: textools_gui.bat (pythonw) или python gui_ctk.pyw
Все операции с записью по умолчанию в dry-run; реальная запись —
только через чекбокс «Применить изменения».

24.10: интерфейс приведён к общему UI-стандарту (UI_DESIGN.md):
шапка с акцентной полосой, статусбар над вкладками, вкладка «Журнал»
с поиском и масштабом, семантические кнопки, горячие клавиши,
сохранение геометрии окна и последней вкладки."""
import queue
import re
import subprocess
import sys
import threading
import time
import tkinter as tk
try:
    import winsound  # 21.10: системные звуки ошибок и уведомлений
except Exception:
    winsound = None
from datetime import datetime
from pathlib import Path
from tkinter import filedialog

import customtkinter as ctk

from core.i18n import tr

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import os
# 26.10: режим PyInstaller one-file (exe): BUNDLE_DIR — распакованные
# пакеты во временном _MEIPASS (read-only), APP_DIR — папка рядом с exe:
# конфиг, логи, отчёты, stop.flag живут там и переживают перезапуски.
if getattr(sys, "frozen", False):
    BUNDLE_DIR = Path(getattr(sys, "_MEIPASS", str(HERE)))
    APP_DIR = Path(sys.executable).parent
else:
    BUNDLE_DIR = HERE
    APP_DIR = HERE

# 05.12: критичный алиас запуска. Обработчики вкладок берут приложение
# и проводку кликом из модуля: from gui_ctk import _app / run_internal
# / run_cmd / _cfg_flag. При прямом запуске файла (pythonw gui_ctk.pyw,
# двойной клик, exe) модуль живёт как __main__, и «import gui_ctk»
# поднимает ВТОРОЙ экземпляр, где _app остаётся None — каждая такая
# кнопка падает «NoneType object has no attribute log_line /
# _reports_dir» (живая машина 05.12). Регистрируем себя под именем
# gui_ctk: второй экземпляр не создаётся, обработчики видят живой app.
if __name__ == "__main__":
    sys.modules.setdefault("gui_ctk", sys.modules[__name__])
os.chdir(APP_DIR)

# 05.11: версия приложения — единый источник textools.__version__.
# Показывается в заголовке окна и в стартовом логе журнала, чтобы
# старую копию было видно с первого взгляда (вопрос «где новая
# вкладка?» — почти всегда старая копия программы).
import textools as _textools
APP_VERSION = _textools.__version__

REPORTS_DIR = APP_DIR / "reports"
HISTORY_FILE = APP_DIR / "logs" / "history.log"  # 01.10: история операций
STOP_FILE = APP_DIR / "stop.flag"  # 01.10: мягкая остановка (совпадает с core.text_parser)
LOG_TAB = "Журнал"
# 03.12: видимые названия вкладок — по языку интерфейса; ключи _tabs
# остаются русскими LABEL-ами (на них завязаны тесты и горячие клавиши).
TAB_TITLES = {
    "Чистка": "tab.clean",
    "Замены": "tab.replace",
    "Хранилище": "tab.vault",
    "Имена персонажей": "tab.names",
    "Писателям": "tab.writers",
    "Помодоро": "tab.pomodoro",
    "Настройки": "tab.settings",
    "Журнал": "tab.log",
}


def _log_history(detail):
    """02.10: строка в журнал операций logs/history.log.

    Любая ошибка записи глушится — журнал никогда не мешает работе GUI."""
    try:
        HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(HISTORY_FILE, "a", encoding="utf-8") as f:
            f.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} | {detail}\n")
    except Exception:
        pass


def _log_crash(prefix=""):
    """20.10: трейсбек в logs/gui_crash.log. Под pythonw окно без этого
    просто стоит пустым и причина теряется (как при пустом экране 20.10)."""
    import traceback
    try:
        LOG = APP_DIR / "logs" / "gui_crash.log"  # 26.10: APP_DIR (frozen-safe)
        LOG.parent.mkdir(parents=True, exist_ok=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(f"\n===== {datetime.now():%Y-%m-%d %H:%M:%S} "
                    f"{prefix} =====\n")
            traceback.print_exc(file=f)
    except Exception:
        pass


def _log_info(prefix):
    """20.10: маркер старта без трейсбека — что питон, дошло ли до
    построения, mainloop и закрытия."""
    try:
        LOG = APP_DIR / "logs" / "gui_crash.log"  # 26.10: APP_DIR (frozen-safe)
        LOG.parent.mkdir(parents=True, exist_ok=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(f"{datetime.now():%H:%M:%S} | {prefix}\n")
    except Exception:
        pass


def _sys_excepthook(exc_type, exc_val, exc_tb):
    _log_crash("runtime")
    sys.__excepthook__(exc_type, exc_val, exc_tb)


def _walk_widgets(w):
    """21.10: обход дерева виджетов (для сбора кнопок и перекраски)."""
    yield w
    for c in w.winfo_children():
        yield from _walk_widgets(c)

# 07.11 (редизайн v2): палитра. Светлая — «тёплая бумага» (спокойный
# рабочий стол писателя), тёмная — «глубокий графит». Добавлены ключи
# сайдбара: sidebar (полотно навигации), sidebar_hover (наведение),
# sidebar_active (выбранный раздел), nav_text (текст кнопок навигации).
PALETTE = {
    "light": {
        "accent": "#7c3aed", "accent_hover": "#6d28d9",
        "window": "#f6f5f2", "card": "#ffffff", "help_bg": "#f5f2fd",
        "log_bg": "#fbfbf8", "log_fg": "#111827", "insert": "#111827",
        "sel": "#c4b5fd", "dim": "#6b7280",
        "ok": "#059669", "warn": "#b45309", "err": "#dc2626",
        "seg_fg": "#ece9f7", "seg_text": "#4b446b",
        "sidebar": "#efede9", "sidebar_hover": "#e6e3dc",
        "sidebar_active": "#ffffff", "nav_text": "#43394f",
        "header_bg": "#f6f5f2",
    },
    "dark": {
        "accent": "#8b5cf6", "accent_hover": "#7c3aed",
        "window": "#14161b", "card": "#1c1f27", "help_bg": "#221f33",
        "log_bg": "#0d0f13", "log_fg": "#d1d5db", "insert": "#e5e7eb",
        "sel": "#3b2d5c", "dim": "#9ca3af",
        "ok": "#34d399", "warn": "#fbbf24", "err": "#f87171",
        "seg_fg": "#23262e", "seg_text": "#c9c2e8",
        "sidebar": "#181b21", "sidebar_hover": "#22262f",
        "sidebar_active": "#242035", "nav_text": "#cfd2da",
        "header_bg": "#14161b",
    },
}


def _pal(dark=None):
    if dark is None:
        dark = ctk.get_appearance_mode().lower() == "dark"
    return PALETTE["dark" if dark else "light"]


from gui_config import CFG
# 26.10: FONT не используется (везде локальные ctk-шрифты), pyflakes — отключён
# from widgets_ctk import (Tooltip, FONT, FONT_SMALL, BigButton,
from widgets_ctk import (Tooltip, FONT_SMALL, FONT_TITLE, FONT_PILL,
                         FONT_TINY, BigButton,
                         LogPanel, enable_dnd)
# 07.11 (редизайн): шрифты кнопок сайдбара (обычная и активная)
FONT_NAV = (FONT_SMALL[0], FONT_SMALL[1] + 1)
FONT_NAV_BOLD = (FONT_SMALL[0], FONT_SMALL[1] + 1, "bold")

# тема из конфига до построения окна
_appearance = "dark" if str(CFG.get("theme", "dark")).lower() == "dark" else "light"
ctk.set_appearance_mode(_appearance)


def _tool_label(cmd):
    """21.10: короткое имя инструмента для статуса и тостов."""
    if len(cmd) > 2 and str(cmd[1]) == "-c":
        m = re.search(r"tools\.(\w+)", str(cmd[2]))
        if m:
            return m.group(1)
    for a in cmd[1:]:
        s = str(a)
        if s.startswith("-"):
            continue
        try:
            return Path(s).stem or s
        except Exception:
            return s
    return tr("app.operation")


def _cfg_flag(key, default=True):
    """21.10: булева настройка из конфига (снивает «false»/«0»/«no»)."""
    v = CFG.get(key, default)
    if isinstance(v, bool):
        return v
    return str(v).lower() not in ("false", "0", "no")


def _cfg_int(key, default, lo, hi):
    """04.11: целочисленная настройка из конфига с безопасными границами."""
    try:
        v = int(float(str(CFG.get(key, default) or default)))
    except Exception:
        v = int(default)
    return max(lo, min(hi, v))


def open_text_file(path, log=None):
    """06.11: открыть текстовый файл во внешнем редакторе — общая
    функция. Редактор берётся из настройки ui.editor (можно с флагами,
    «notepad++ -multiInst»), иначе notepad.exe на Windows и системный
    способ на других ОС. Тот же способ зовут кнопки «Настроек»
    (конфиг, журнал, паразиты) и «Открывать отчёт после сохранения»."""
    editor = str(CFG.get("ui.editor", "") or "").strip()
    try:
        if editor:
            import shlex
            cmd = shlex.split(editor, posix=False) or [editor]
            subprocess.Popen(cmd + [str(path)])
        elif sys.platform == "win32":
            subprocess.Popen(["notepad.exe", str(path)])
        else:
            opener = "open" if sys.platform == "darwin" else "xdg-open"
            subprocess.Popen([opener, str(path)])
        return True
    except Exception as e:
        if log is not None:
            try:
                log(tr("app.open_fail").format(e=e), "err")
            except Exception:
                pass
        return False


def _toast_beep(level):
    """21.10: короткий системный звук уведомления. Отключается галочкой
    «Звуковые сигналы» на вкладке «Настройки»; ошибки звучат всегда громче."""
    if winsound is None:
        return
    if not _cfg_flag("sound", True):
        return
    flags = {"err": winsound.MB_ICONERROR,
             "warn": winsound.MB_ICONEXCLAMATION,
             "ok": winsound.MB_ICONASTERISK}
    f = flags.get(level)
    if f is not None:
        try:
            winsound.MessageBeep(f)
        except Exception:
            pass


# 04.11: CREATE_NO_WINDOW существует только на Windows — доступ к
# атрибуту на других ОС падал AttributeError, и каждый запуск инструмента
# получал «ошибка запуска». На Windows по-прежнему без консольного окна.
CREATE_FLAGS = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0


class Runner:
    """Запускает команду в фоновом потоке, вывод идёт в очередь."""

    def __init__(self, log_fn, done_fn, root):
        self.log_fn = log_fn
        self.done_fn = done_fn
        self.root = root
        self.proc = None
        self.q = queue.Queue()
        self.running = False
        # 22.09: прогресс-бар (присваивается из App, может быть None)
        self.progress_bar = None
        # 20.10: инициализируем заранее — _poll ссылается на оба
        self.progress_label = None
        # 21.10: тосты, имя инструмента, таймер, пометка реального прогресса
        self.notify_fn = None
        self.status_fn = None
        self._label = tr("app.operation")
        self._t0 = 0.0
        self._had_progress = False
        self._result = None
        # 24.10: этап и тик из служебных сообщений процесса
        self._stage = ""
        self._tick = 0
        # 24.10: закрытие окна во время запуска и признак остановки
        self._closing = False
        self._stopped = False
        self._run_id = 0

    def run(self, cmd, cwd=None, label=None):
        if self.running:
            # 21.10: защита от второго параллельного запуска — сообщение
            # в лог и всплывающий тост со звуком
            msg = tr("app.already_running").format(label=self._label)
            self.log_fn(msg + "\n", "warn")
            if self.notify_fn:
                self.notify_fn(msg, "warn")
            return
        self.running = True
        self._closing = False
        self._stopped = False
        self._run_id += 1
        self._label = label or _tool_label(cmd)
        self._t0 = time.monotonic()
        self._had_progress = False
        self._stage = ""
        self._tick = 0
        self._result = None
        self.q = queue.Queue()
        threading.Thread(target=self._worker, args=(cmd, cwd), daemon=True).start()
        if self.status_fn:
            self.status_fn(tr("app.status.busy").format(label=self._label))
        # 30.11: тост старта — нажатие всегда видно. Раньше у «тихих»
        # запусков (updater, смоук) между кликом и готовностью не было
        # ни строки на экране, ни прогресса, — выглядело как мёртвая кнопка.
        if self.notify_fn:
            try:
                self.notify_fn(tr("app.started").format(label=self._label),
                               "info")
            except Exception:
                pass
        self.root.after(100, self._poll)

    def _worker(self, cmd, cwd):
        from gui_config import CFG
        if str(CFG.get("show_cmd", "true")).lower() not in ("false", "0", "no"):
            self.q.put(f"> {' '.join(cmd)}\n\n")
        else:
            self.q.put("> (команда скрыта в настройках)\n\n")
        _log_history(f"START | {' '.join(str(c) for c in cmd)}")
        t0 = time.monotonic()
        try:
            self.proc = subprocess.Popen(
                cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, encoding="utf-8", errors="replace",
                cwd=cwd, creationflags=CREATE_FLAGS,
                env={**os.environ, "PYTHONIOENCODING": "utf-8"})
            # 24.10: окно закрыли раньше, чем процесс успел стартовать.
            # Кладём stop.flag сразу после запуска, чтобы инструмент
            # завершился между файлами, а не остался сиротой.
            if self._closing:
                try:
                    STOP_FILE.write_text("stop", encoding="utf-8")
                except Exception:
                    pass
            for line in iter(self.proc.stdout.readline, ""):
                self.q.put(line)
            self.proc.stdout.close()
            code = self.proc.wait()
            elapsed = time.monotonic() - t0
            self.q.put(f"\n[завершено, код {code}]\n")
            # 21.10: структурный результат — код выхода и длительность
            # идут через очередь в GUI-поток (тост, звук, статус)
            self.q.put(("result", code, elapsed))
            _log_history(f"DONE  | код {code} | {elapsed:.1f} с | {self._label}")
        except Exception as e:
            self.q.put(f"\n[ошибка запуска: {e}]\n")
            self.q.put(("result", -1, time.monotonic() - t0))
            _log_history(f"DONE  | ошибка запуска: {e} | {self._label}")
        self.q.put(None)

    def _poll(self):
        try:
            while True:
                item = self.q.get_nowait()
                if isinstance(item, tuple) and item and item[0] == "result":
                    self._result = item[1:]
                    continue
                if item is None:
                    self.running = False
                    # 01.10: сброс флага мягкой остановки и прогресс-бара
                    try:
                        STOP_FILE.unlink(missing_ok=True)
                    except Exception:
                        pass
                    if self.progress_bar is not None:
                        self.progress_bar.set(0)
                    if self.progress_label is not None:
                        self.progress_label.configure(text="")
                    res = self._result if self._result is not None else (0, 0.0)
                    self._result = None
                    self.done_fn(res[0], res[1], self._stopped)
                    return
                # 24.10: служебные сообщения процесса. Старый контракт
                # PROGRESS:N/M сохранён, добавочно читаются @@PROGRESS,
                # @@STAGE и @@TICK (этап и пульс в статусе).
                m = re.match(r"^(?:@@)?PROGRESS[:\s]+(\d+)/(\d+)", item)
                if m and self.progress_bar is not None:
                    done, total = int(m.group(1)), int(m.group(2))
                    frac = done / total if total > 0 else 0
                    self.progress_bar.set(frac)
                    self._had_progress = True
                    if self.progress_label is not None:
                        self.progress_label.configure(
                            text=f"{done}/{total} ({frac:.0%})")
                    continue
                m = re.match(r"^@@STAGE\s+(.+?)\s*$", item)
                if m:
                    self._stage = m.group(1)
                    continue
                m = re.match(r"^@@TICK\s+(\d+)", item)
                if m:
                    self._tick = int(m.group(1))
                    continue
                # 24.10: сбой обработчика строки не должен убивать поток
                # чтения вывода (ошибка видна по пропущенной строке)
                try:
                    self.log_fn(item)
                except Exception:
                    pass
        except queue.Empty:
            pass
        except Exception:
            # 24.10: сбой отрисовки не должен оставлять running=True
            # навсегда; поток уже пишет в очередь, следующий тик догонит
            pass
        if self.running:
            # 21.10: пока движок не присылает PROGRESS (нештатные и внешние
            # скрипты), бар «дышит» пульсом — видна живая работа; в статусе
            # имя инструмента и время
            if not self._had_progress and self.progress_bar is not None:
                t = (time.monotonic() - self._t0) % 2.4
                tri = t if t <= 1.2 else 2.4 - t
                self.progress_bar.set(0.08 + 0.82 * (tri / 1.2))
                if self.progress_label is not None:
                    self.progress_label.configure(text=tr("app.status.working"))
            if self.status_fn:
                s = int(time.monotonic() - self._t0)
                if self._stage:
                    self.status_fn(tr("app.status.stage").format(
                        stage=self._stage, t=self._tick or s))
                else:
                    self.status_fn(tr("app.status.busy_time").format(
                        label=self._label,
                        t=f"{s // 60}:{s % 60:02d}"))
            self.root.after(100, self._poll)

    def stop(self):
        # 24.10: остановка работает и в окне между «нажал» и «процесс
        # стартовал». Флаг ставится сразу, поток-сторож ждёт до 15 с.
        if not self.running or self._stopped:
            return
        self._stopped = True
        # 01.10: мягкая остановка — кладём stop.flag; инструменты
        # сами завершаются между файлами. 20.10: окно ожидания с
        # 3 до 15 с — долгий docx файла мог быть убит на середине
        # записи (раньше kill сразу рисковал побить файл в момент записи)
        try:
            STOP_FILE.write_text("stop", encoding="utf-8")
            self.log_fn(tr("app.stop_flag_log"))
            if self.notify_fn:
                self.notify_fn(tr("app.stopping"), "warn")
        except Exception:
            pass

        def _force():
            import time as _t
            rid = self._run_id
            # 24.10: ждём полные stop_wait_sec (по умолчанию 15 с), чтобы
            # инструмент успел докончить текущий файл. Раньше цикл выходил
            # на первом появлении proc и убивал процесс сразу.
            # 04.11: таймаут настраивается («Ожидание «Стоп», сек»)
            wait_s = _cfg_int("stop_wait_sec", 15, 5, 60)
            for _ in range(wait_s * 10):
                _t.sleep(0.1)
                # 24.10: не трогаем следующий запуск, если этот уже кончился
                if self._run_id != rid or not self.running:
                    return
            try:
                if self.proc is not None:
                    self.proc.kill()
                    # 24.10: из потока нельзя трогать Tk — кладём строку
                    # в очередь, её напечатает _poll в главном потоке
                    self.q.put("\n[остановлено принудительно]\n")
            except Exception:
                pass

        threading.Thread(target=_force, daemon=True).start()


_ext_python = None


def _external_python():
    """04.11 (exe): интерпретатор для внешних .py-скриптов, которые не
    входят в exe. Ищется один раз за сессию: python, python3, py."""
    global _ext_python
    if _ext_python is None:
        import shutil
        for name in ("python", "python3", "py"):
            found = shutil.which(name)
            if found:
                _ext_python = found
                break
        else:
            _ext_python = ""
    return _ext_python


def run_cmd(cmd, label=None):
    # 21.11: label можно задать явно (ai_scan) — чтобы код 1 «есть
    # находки» не показывался сбоем. Без label — как раньше, по скрипту.
    # Дружелюбное сообщение, если внешний скрипт не настроен или не найден.
    # 25.10: подробная подсказка и тост — один раз за сессию на скрипт,
    # дальше короткая строка, чтобы журнал не забивался одинаковым текстом.
    if len(cmd) > 2 and cmd[0] == sys.executable \
            and not cmd[1].startswith("-"):
        from pathlib import Path as _P
        if cmd[1] == "":
            _app.warn_script(
                "external",
                tr("app.warn.external_missing"),
                key=("external", tuple(str(x) for x in cmd[2:])))
            return
        script = _P(cmd[1])
        if not script.is_file():
            _app.warn_script(
                script.name,
                tr("app.warn.script_missing").format(path=cmd[1]),
                key=str(script.resolve()))
            return
        # 26.10 (exe): find_cjk/phrase_check — внутренние скрипты
        # проекта; в frozen-режиме их нельзя запустить как .py-файл,
        # поэтому сам exe перезапускается с --tool-run и вызывает
        # их main(). В обычном запуске путь прежний (python + файл).
        if getattr(sys, "frozen", False):
            base = script.name.lower()
            if base == "find_cjk.py":
                cmd = [sys.executable, "--tool-run", "find_cjk"] + cmd[2:]
            elif base == "passive.py":
                cmd = [sys.executable, "--tool-run", "passive"] + cmd[2:]
            elif base == "phrase_check.py":
                cmd = [sys.executable, "--tool-run", "phrase_check"] + cmd[2:]
            else:
                # 04.11 (exe): остальные скрипты — внешние, в exe их нет.
                # Раньше команда вида [exe, script.py, ...] запускала
                # сам exe и открывала второе окно GUI вместо инструмента;
                # теперь внешний .py запускает найденный интерпретатор
                # Python. Если Python не найден — понятное сообщение.
                py = _external_python()
                if py:
                    cmd = [py] + cmd[1:]
                else:
                    _app.warn_script(
                        script.name,
                        tr("app.warn.need_python"),
                        key=str(script.resolve()))
                    return
    if _app.begin_run():
        _app.runner.run(cmd)


# 30.11: русские подписи внутренних инструментов — статус и тосты
# читаются по-русски, а не именем модуля. 03.12: подпись — tr() по
# ключу, язык читается на каждый вызов.
_INTERNAL_LABELS = {
    "app_check": "app.tool.app_check",
    "meta_check": "app.tool.meta_check",
    "cli_smoke": "app.tool.cli_smoke",
    "updater": "app.tool.updater",
    "copy_doctor": "app.tool.copy_doctor",
    "backup_restore": "app.tool.backup_restore",
    "backup_archive": "app.tool.backup_archive",
    "full_check": "app.tool.full_check",
}


def run_internal(modname, args):
    # 26.10 (exe): в PyInstaller one-file sys.executable — сам exe;
    # кодовая строка "-c" не работает. Заменяем self-run: exe
    # перезапускает себя с --tool-run, main() его разбирает и вызывает
    # tools.<modname>.main(args). В обычном (не frozen) запуске путь
    # прежний: sys.executable -c "...", тот же интерпретатор, что GUI.
    if getattr(sys, "frozen", False):
        cmd = [sys.executable, "--tool-run", modname, *args]
    else:
        code = (f"import sys; sys.path.insert(0, r'{HERE}'); "
                f"from tools.{modname} import main; main({args!r})")
        cmd = [sys.executable, "-c", code]
    # 20.10: sys.executable вместо «python» из PATH — при двух питонах
    # на машине (3.14 с пакетами / 3.15 пустой) гарантированно тот же
    # интерпретатор, что питает сам GUI
    # 30.11: здесь стояло label=label без определения label — NameError
    # тонал в stderr (у .pyw его никто не видит), и ВСЕ внутренние
    # кнопки (обновление, doctor, смоук…) выглядели молчащими: окно
    # уже занято begin_run, а запуск не начинался и прогресс не шёл.
    label = tr(_INTERNAL_LABELS.get(modname, modname))
    if _app.begin_run():
        try:
            _app.runner.run(cmd, label=label)
        except Exception:
            # 30.11: сбой после begin_run не оставляет окно «занятым»
            try:
                _app._set_busy(False)
            except Exception:
                pass
            raise


_app = None


def tool_cmd(modname, *rest):
    """26.10: единая точка запуска внутренних .py-инструментов
    (find_cjk, phrase_check) как отдельного процесса.
    exe (frozen): [exe, --tool-run, modname, *rest] — сам exe
    разбирает флаг и вызывает main(). Обычный запуск: python + файл."""
    if getattr(sys, "frozen", False):
        return [sys.executable, "--tool-run", modname, *rest]
    paths = {"find_cjk": HERE / "core" / "find_cjk.py",
             "passive": HERE / "core" / "passive.py",
             "phrase_check": HERE / "tools" / "phrase_check.py",
             "parasite_clean": HERE / "tools" / "parasite_clean.py"}
    return [sys.executable, str(paths[modname]), *rest]


class SidebarNav(ctk.CTkFrame):
    """07.11 (редизайн): вертикальная навигация слева вместо верхней
    полосы вкладок. Семь разделов больше не толпятся в одной строке —
    сайдбар растёт вниз, у каждого раздела своё место и активная
    подсветка.

    Эмулирует нужную часть API CTkTabview (add / get / set /
    _tab_dict / _segmented_button / focus_set), чтобы вкладки, тесты
    и автосохранение продолжали работать без переписывания.
    Слева — колонка навигации с лого и переключателем темы, справа —
    зона страниц (шапка, статусбар, содержимое вкладок)."""

    def __init__(self, master, command=None, **kw):
        super().__init__(master, fg_color="transparent", **kw)
        self._command = command
        self._tab_dict = {}
        self._buttons = {}
        self._current = ""

        p = _pal()
        # --- левая колонка ---
        # 07.11: ширина по контенту — длинные названия разделов видны
        # при любом шрифте (в песочнице/на крупном ui.font_size тоже)
        self._col = ctk.CTkFrame(self, fg_color=p["sidebar"],
                                 corner_radius=12)
        self._col.pack(side="left", fill="y", padx=(0, 12), pady=(0, 2))

        logo = ctk.CTkFrame(self._col, fg_color="transparent")
        logo.pack(fill="x", padx=16, pady=(18, 14))
        self._logo = ctk.CTkLabel(logo, text="textools", font=FONT_TITLE,
                                  text_color=p["accent"])
        self._logo.pack(anchor="w")
        self._logo_sub = ctk.CTkLabel(logo, text=tr("app.logo.sub"),
                                      font=FONT_TINY, text_color=p["dim"],
                                      justify="left", anchor="w")
        self._logo_sub.pack(anchor="w")

        self._nav_frame = ctk.CTkFrame(self._col, fg_color="transparent")
        self._nav_frame.pack(fill="x", padx=10, pady=(0, 8))

        # распорка: тема прижата к низу колонки
        ctk.CTkFrame(self._col, fg_color="transparent").pack(
            fill="both", expand=True)

        # --- правая зона: шапка, статус, страницы ---
        self._pages = ctk.CTkFrame(self, fg_color="transparent")
        self._pages.pack(side="left", fill="both", expand=True)

    def add(self, label):
        """Создать страницу раздела (пока скрыта) и кнопку навигации."""
        page = ctk.CTkFrame(self._pages, fg_color="transparent")
        self._tab_dict[label] = page
        btn = ctk.CTkButton(self._nav_frame, text=tr(TAB_TITLES.get(label, label)),
                            anchor="w", height=38, corner_radius=9,
                            fg_color="transparent",
                            hover_color=_pal()["sidebar_hover"],
                            text_color=_pal()["nav_text"],
                            font=FONT_NAV, command=None)
        btn.configure(command=lambda l=label: self._select(l))
        btn.pack(fill="x", pady=2)
        btn.tooltip_text = tr("app.nav.tip").format(label=tr(
            TAB_TITLES.get(label, label)))
        self._buttons[label] = btn
        # страница становится видимой только когда её выбирают
        return page

    def _select(self, label):
        if label == self._current:
            return
        self.set(label)
        if self._command:
            try:
                self._command()
            except Exception:
                pass

    def get(self):
        return self._current

    def set(self, label):
        if label not in self._tab_dict:
            return
        for page in self._tab_dict.values():
            page.pack_forget()
        # pack после forget: страница снова сверху стека pack-порядка
        self._tab_dict[label].pack(fill="both", expand=True)
        self._current = label
        self._sync_buttons()

    def _sync_buttons(self):
        p = _pal()
        for label, btn in self._buttons.items():
            active = (label == self._current)
            try:
                if active:
                    btn.configure(fg_color=p["sidebar_active"],
                                  text_color=p["accent"],
                                  font=FONT_NAV_BOLD,
                                  hover_color=p["sidebar_active"])
                else:
                    btn.configure(fg_color="transparent",
                                  text_color=p["nav_text"],
                                  font=FONT_NAV,
                                  hover_color=p["sidebar_hover"])
            except Exception:
                pass

    def add_theme_control(self, segment):
        """Переключатель темы — внизу левой колонки."""
        segment.pack(in_=self._col, side="bottom", fill="x", padx=12,
                     pady=(0, 14))

    def retheme(self, p):
        """Перекраска при смене темы."""
        try:
            self._col.configure(fg_color=p["sidebar"])
            self._logo.configure(text_color=p["accent"])
            self._logo_sub.configure(text_color=p["dim"])
            for btn in self._buttons.values():
                btn.configure(hover_color=p["sidebar_hover"])
            self._sync_buttons()
        except Exception:
            pass

    @property
    def _segmented_button(self):
        """Совместимость с test_gui_fit: «панель вкладок умещается».
        Панель теперь вертикальная — её ширина и есть reqwidth колонки."""
        return self._col

    def focus_set(self, *args, **kwargs):
        self._pages.focus_set(*args, **kwargs)


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        global _app
        _app = self
        # 01.10: подчищаем забытый флаг прошлой сессии
        try:
            STOP_FILE.unlink(missing_ok=True)
        except Exception:
            pass
        # 02.10: drag&drop путей (до построения полей; без библиотеки — тихо)
        try:
            enable_dnd(self)
        except Exception:
            pass

        # 05.11: версия в заголовке — старую копию видно сразу
        self.title(f"textools {APP_VERSION} — текстовые инструменты")
        # 05.11: минимальный размер подстраивается под экран: на маленьком
        # мониторе (нетбуки, 1024x768) жёсткие 900x640 вылезали за края
        self._min_w = max(560, min(900, self.winfo_screenwidth() - 40))
        self._min_h = max(420, min(640, self.winfo_screenheight() - 80))
        self.minsize(self._min_w, self._min_h)
        self._restore_geometry()

        # 24.10: состояние вкладок и обход кнопок
        self._tab_guard = False
        self._current_tab = ""
        self._tab_check_job = None
        self._tabs = {}
        self._big_buttons = []
        # 24.10: фоновые задачи вне Runner (витрины, ё/е-аудит)
        self._bg_active = False
        self._bg_label = ""
        self._bg_t0 = 0.0
        self._bg_job = None
        self._bg_proc = None
        # 25.10: чтобы «скрипт не настроен» не повторялось в журнале и тостах
        self._script_warned = set()
        # 04.11: сбой записи конфига больше не молчит — предупреждение
        # в журнал и тост (один раз за сессию)
        import gui_config
        gui_config.on_error = self._config_write_error

        self.runner = Runner(self.log_line, self._on_done, self)
        # 21.10: тосты (всплывающие сообщения) из Runner — «уже запущено» и т.п.
        self.runner.notify_fn = self.toast
        # 20.10: закрытие окна во время работы процесса — останавливаем
        # запись аккуратно, вместо жёсткого обрыва с недописанным файлом
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        # 07.11 (редизайн): сайдбар создаётся ПЕРВЫМ — шапка и статусбар
        # пакуются в его правую зону (self.nb._pages)
        self.nb = SidebarNav(self, command=self._on_tab)
        self.nb.pack(fill="both", expand=True, padx=14, pady=(8, 12))
        self._build_header()
        self._build_statusbar()
        self._build_tabs()
        self._collect_big_buttons()
        self._apply_log_theme()
        self._bind_hotkeys()
        # 24.10: восстановление вкладки после первой отрисовки: configure
        # до рендера ломает pack-геометрию (окно 200x200, кнопки мёртвые)
        self.after(300, self._apply_saved_tab)

    # --- построение окна ---

    def _build_header(self):
        """07.11 (редизайн): шапка стала лёгкой — лого и переключатель
        темы переехали в сайдбар, сверху остался только индикатор
        текущего раздела и подсказка горячих клавиш."""
        p = _pal()
        self._header = ctk.CTkFrame(self.nb._pages, fg_color="transparent")
        self._header.pack(fill="x", padx=4, pady=(8, 0))

        # 24.10: индикатор текущего раздела (пилла) — остался в шапке
        self._tab_pill = ctk.CTkLabel(self._header, text="", height=28,
                                      corner_radius=14, padx=14,
                                      font=FONT_PILL,
                                      fg_color=p["accent"],
                                      text_color="#ffffff")
        self._tab_pill.pack(side="left", padx=(2, 10))

        right = ctk.CTkFrame(self._header, fg_color="transparent")
        right.pack(side="right")
        ctk.CTkLabel(right, text="Ctrl+1…8 — разделы, Ctrl+F — поиск",
                     font=FONT_TINY,
                     text_color=p["dim"]).pack(side="right", padx=(0, 4))

        self.theme_var = tk.StringVar(value=_appearance)
        tb = ctk.CTkSegmentedButton(self.nb._col,
                                    values=["light", "dark"],
                                    command=self._on_theme_change,
                                    width=160, height=28,
                                    dynamic_resizing=False,
                                    font=FONT_SMALL)
        tb.set(_appearance)
        tb.configure(
            fg_color=p["seg_fg"], selected_color=p["accent"],
            selected_hover_color=p["accent_hover"],
            unselected_color=p["card"], unselected_hover_color=p["card"],
            text_color=p["seg_text"], text_color_disabled=p["dim"])
        # 18.09: CTkSegmentedButton.bind не работает — Tooltip на внутренние кнопки
        for ch in tb.winfo_children():
            try:
                Tooltip(ch, tr("app.theme.tip"))
            except Exception:
                pass
        # 07.11: тема живёт внизу сайдбара
        self.nb.add_theme_control(tb)
        self._theme_segment = tb

    def _build_statusbar(self):
        """24.10: статус и прогресс над вкладками — на маленьком окне
        не исчезают, как исчезал подвал. «Стоп» всегда под рукой."""
        p = _pal()
        bar = ctk.CTkFrame(self.nb._pages, fg_color=("gray92", "gray14"),
                           corner_radius=8)
        bar.pack(fill="x", padx=4, pady=(8, 0))
        self._status_frame = bar

        self.status = ctk.CTkLabel(bar, text=tr("app.status.ready"),
                                   font=FONT_SMALL,
                                   anchor="w")
        self.status.pack(side="left", padx=12, pady=7)

        self._stop_btn = ctk.CTkButton(
            bar, text=tr("app.stop"), width=70, height=28, font=FONT_SMALL,
            fg_color=("#fee2e2", "#3b1d1d"),
            hover_color=("#fecaca", "#5b2626"),
            text_color=("#991b1b", "#fecaca"),
            state="disabled", command=self.stop_all)
        self._stop_btn.pack(side="right", padx=(6, 10), pady=5)
        Tooltip(self._stop_btn, tr("app.stop.tip"))

        self.progress_label = ctk.CTkLabel(bar, text="", font=FONT_SMALL,
                                           width=120, anchor="e",
                                           text_color=("gray40", "gray60"))
        self.progress_label.pack(side="right", padx=(6, 0), pady=7)

        self.progress_bar = ctk.CTkProgressBar(bar, height=8,
                                               progress_color=p["accent"])
        self.progress_bar.set(0)
        self.progress_bar.pack(side="left", fill="x", expand=True,
                               padx=(8, 0), pady=7)
        self.runner.progress_bar = self.progress_bar
        self.runner.progress_label = self.progress_label
        # 24.10: configure(text=...) — иначе positional-строка уходила
        # в require_redraw, и статус во время работы не обновлялся
        self.runner.status_fn = lambda text: self.status.configure(text=text)

    def _build_tabs(self):
        # 05.11: «Писателям» — отдельная вкладка инструментов для больших
        # текстов (АНТИРЕШИМОСТЬ, штампы, стилистика, статистика, ё/е).
        # Стоит первой: это основная рабочая вкладка автора.
        # 07.11: сам сайдбар (SidebarNav) уже создан в __init__ — здесь
        # только страницы.
        from tabs_writers import WritersTab
        from tabs_names import NamesTab
        from tabs_vault import VaultTab
        from tabs_clean import CleanTab
        from tabs_replace import ReplaceTab
        from tabs_pomodoro import PomodoroTab
        from tabs_settings import SettingsTab

        # 23.11: «Помодоро» — таймер писателя, стоит между рабочими
        # инструментами и настройками; журнал остаётся последним.
        for cls in (WritersTab, NamesTab, VaultTab, CleanTab, ReplaceTab,
                    PomodoroTab, SettingsTab):
            tab = self.nb.add(cls.LABEL)
            # скролл-контейнер вкладки; 07.11: единый стиль полосы
            # прокрутки — спокойная кнопка, акцент при наведении
            scroll = ctk.CTkScrollableFrame(tab, fg_color="transparent",
                                            scrollbar_button_color=(
                                                "#d3d6de", "#3a4052"),
                                            scrollbar_button_hover_color=(
                                                "#8b5cf6", "#8b5cf6"))
            scroll.pack(fill="both", expand=True, padx=(2, 6), pady=(2, 6))
            t = cls(scroll, fg_color="transparent")
            t._build(t)
            t.pack(fill="x", anchor="n")
            self._tabs[cls.LABEL] = t

        log_tab = self.nb.add(LOG_TAB)
        self._log_panel = LogPanel(log_tab, CFG,
                                   on_save_report=self._save_report)
        self._log_panel.pack(fill="both", expand=True, padx=6,
                             pady=(6, 8))
        self._tabs[LOG_TAB] = self._log_panel
        self._log_panel.apply_theme(_pal())
        # 07.11: журнал больше не встречает пустотой — короткая шпаргалка
        self._log_welcome()
        # страницы созданы — показываем первую и красим кнопки сайдбара
        self.nb.set(next(iter(self.nb._tab_dict)))
        # 24.10: даже без запоминания вкладки индикатор должен быть заполнен
        try:
            self._update_tab_ui(self.nb.get(), save=False)
        except Exception:
            pass

    def _log_welcome(self):
        """07.11: приветствие в журнале — версия, правила, горячие клавиши.
        Раньше вкладка «Журнал» встречала новым пользователей пустотой."""
        self._log_panel.append(
            tr("app.welcome").format(v=APP_VERSION), "dim")

    def _collect_big_buttons(self):
        # 21.10: реестр «крупных» кнопок инструментов — на время операции
        # они блокируются, чтобы нельзя было запустить вторую параллельно
        for frame in self.nb._tab_dict.values():
            for w in _walk_widgets(frame):
                if isinstance(w, BigButton):
                    self._big_buttons.append(w)

    # --- геометрия и состояние ---

    def _restore_geometry(self):
        """24.10: геометрия из конфига с защитой от выхода за экран.
        05.11: нижняя граница тоже адаптивная — на маленьком экране окно
        не принуждается к 900x640 больше экрана."""
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        lo_w = min(900, sw - 40)
        lo_h = min(640, sh - 80)
        geo = str(CFG.get("ui.geometry", "") or "")
        if not _cfg_flag("remember_geometry", True):
            geo = ""
        m = re.match(r"^(\d+)x(\d+)([+-]\d+)([+-]\d+)$", geo)
        if m:
            w, h, x, y = (int(m.group(1)), int(m.group(2)),
                          int(m.group(3)), int(m.group(4)))
            w = max(lo_w, min(w, sw - 40))
            h = max(lo_h, min(h, sh - 80))
            x = max(0, min(x, sw - w))
            y = max(0, min(y, sh - h))
        else:
            w = min(1120, sw - 40)
            h = min(860, sh - 80)
            x = (sw - w) // 2
            y = max(0, (sh - h) // 2 - 20)
        self.geometry(f"{w}x{h}+{x}+{y}")

    def reset_geometry(self):
        """24.10: вернуть окно в рабочий размер и по центру экрана."""
        try:
            CFG.set("ui.geometry", "")
        except Exception:
            pass
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        w = min(1120, sw - 40)
        h = min(860, sh - 80)
        x = (sw - w) // 2
        y = max(0, (sh - h) // 2 - 20)
        try:
            self.state("normal")
        except Exception:
            pass
        self.geometry(f"{w}x{h}+{x}+{y}")

    def _apply_saved_tab(self):
        if not _cfg_flag("remember_tab", True):
            return
        name = CFG.get("ui.last_tab", "")
        if isinstance(name, str) and name in self._tabs:
            self._goto_tab(name)

    def _save_ui_state(self):
        try:
            # свернутое окно отдаёт бессмысленный размер, не сохраняем его
            if _cfg_flag("remember_geometry", True) and \
                    self.state() != "iconic":
                CFG.set("ui.geometry", self.geometry())
        except Exception:
            pass
        try:
            if _cfg_flag("remember_tab", True) and self._current_tab:
                CFG.set("ui.last_tab", self._current_tab)
        except Exception:
            pass

    # --- вкладки ---

    def _on_tab(self):
        """Выбор вкладки мышью: обновляем индикатор и запоминаем раздел."""
        if self._tab_guard:
            return
        self._update_tab_ui(self.nb.get())

    def _goto_tab(self, name, save=True):
        """Программный переход: set() не вызывает command вкладки,
        поэтому состояние обновляем явно (как в UI-стандарте)."""
        if name not in self._tabs:
            return
        if self.nb.get() != name:
            self._tab_guard = True
            try:
                self.nb.set(name)
            finally:
                self._tab_guard = False
        self._update_tab_ui(name, save=save)

    def _update_tab_ui(self, name, save=True):
        self._current_tab = name
        try:
            self._tab_pill.configure(text=name)
        except Exception:
            pass
        if save and _cfg_flag("remember_tab", True):
            try:
                CFG.set("ui.last_tab", name)
            except Exception:
                pass
        # 24.10: защита от гонки CTkTabview. При быстрой смене вкладок
        # отложенные grid_forget_all_tabs выполняются в обратном порядке
        # и могут скрыть текущую вкладку (пустое окно). Через 180 мс
        # проверяем, что текущая вкладка снова на месте.
        try:
            if self._tab_check_job:
                self.after_cancel(self._tab_check_job)
            self._tab_check_job = self.after(180, self._ensure_current_tab)
        except Exception:
            pass

    def _ensure_current_tab(self):
        self._tab_check_job = None
        name = self._current_tab
        frame = self.nb._tab_dict.get(name)
        if frame is not None and not frame.winfo_ismapped():
            try:
                self.nb.set(name)
            except Exception:
                pass

    # --- тема ---

    def _on_theme_change(self, value):
        ctk.set_appearance_mode(value)
        CFG.set("theme", value)
        # 06.11: тема меняется из двух мест (шапка и «Настройки») —
        # оба переключателя всегда показывают одно значение
        try:
            self._theme_segment.set(value)
        except Exception:
            pass
        try:
            st = self._tabs.get("Настройки")
            if st is not None and hasattr(st, "seg_theme"):
                # 03.12: подписи сегмента переведены — ставим по карте
                # темы → видимая подпись (st._theme_labels)
                st.seg_theme.set(st._theme_labels.get(value, value))
        except Exception:
            pass
        p = _pal()
        self._theme_segment.configure(
            fg_color=p["seg_fg"], selected_color=p["accent"],
            selected_hover_color=p["accent_hover"],
            unselected_color=p["card"], unselected_hover_color=p["card"],
            text_color=p["seg_text"], text_color_disabled=p["dim"])
        # 07.11: перекраска сайдбара вместо CTkTabview-селектора
        self.nb.retheme(p)
        self._tab_pill.configure(fg_color=p["accent"])
        self._apply_log_theme()

    def _apply_log_theme(self):
        p = _pal()
        self.progress_bar.configure(progress_color=p["accent"])
        if getattr(self, "_log_panel", None) is not None:
            self._log_panel.apply_theme(p)

    # --- лог и статус ---

    def log_line(self, text, tag=None):
        if tag is None and str(text).startswith("> "):
            tag = "cmd"
        self._log_panel.append(text, tag)

    def _config_write_error(self, exc):
        """04.11: подписка gui_config на сбой записи настроек."""
        self.warn_script(
            tr("tab.settings"),
            tr("app.cfg.write_fail").format(exc=exc),
            key="config_save")

    def warn_script(self, name, message, key=None):
        """25.10: один подробный текст на скрипт за сессию, дальше коротко.

        key — отдельный признак для дедупликации: полный путь, а не имя
        файла, чтобы два разных clean.py не схлопнулись в одно сообщение.
        """
        dedup = key if key is not None else name
        if dedup not in self._script_warned:
            self._script_warned.add(dedup)
            self.log_line(message, "err")
            first = (message.splitlines()[0] if message
                     else tr("app.script_unavailable"))
            self.toast(first, "err")
        else:
            self.log_line(tr("app.warn.unavailable").format(name=name),
                          "warn")

    # 21.10: активные тосты — новые выстраиваются стопкой выше предыдущих
    _toast_stack = []

    def toast(self, text, level="info", beep=True):
        """21.10: всплывающее сообщение справа снизу экрана, исчезает само
        (или по клику). beep=False — без звука (звук тогда прозвучит
        отдельно, например «Готово» при выключенном тосте завершения)."""
        try:
            if beep:
                _toast_beep(level)
            p = _pal()
            border = {"ok": p["ok"], "warn": p["warn"], "err": p["err"],
                      "info": p["accent"]}.get(level, p["accent"])
            win = tk.Toplevel(self)
            win.overrideredirect(True)
            win.attributes("-topmost", True)
            outer = tk.Frame(win, bg=border, padx=2, pady=2)
            outer.pack()
            inner = tk.Frame(win, bg=p["card"], padx=14, pady=9)
            inner.pack()
            tk.Label(inner, text=text, justify="left", bg=p["card"],
                     fg=p["log_fg"], font=FONT_TINY,
                     wraplength=330).pack(anchor="w")

            def _drop():
                try:
                    App._toast_stack.remove(win)
                except ValueError:
                    pass
                try:
                    win.destroy()
                except Exception:
                    pass

            for w in (win, outer, inner):
                w.bind("<Button-1>", lambda e: _drop())
            win.update_idletasks()
            sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
            x = sw - win.winfo_width() - 24
            # 21.10: стопка — новые тосты выезжают выше уже открытых
            y = sh - 48 - win.winfo_height()
            for other in list(App._toast_stack):
                try:
                    y = min(y, other.winfo_y() - win.winfo_height() - 8)
                except Exception:
                    pass
            # 24.10: не выпускаем стопку за верх экрана и не копим её
            y = max(8, y)
            while len(App._toast_stack) >= 5:
                old = App._toast_stack.pop(0)
                try:
                    old.destroy()
                except Exception:
                    pass
            App._toast_stack.append(win)
            win.geometry(f"+{x}+{y}")
            # 04.11: длительность тоста — настройка toast_ms (1500–15000)
            win.after(_cfg_int("toast_ms", 4200, 1500, 15000), _drop)
        except Exception:
            pass  # тост никогда не мешает работе инструментов

    def _dead_window_noise(self, val, tb):
        """24.12: отложенные after-задачи CTkToplevel (значок через 200мс,
        масштаб через 1000мс) падают TclError «bad window path name»,
        если окно закрыли раньше. Это шум закрытого окна, не сбой действия."""
        import traceback
        if not isinstance(val, tk.TclError) or "bad window path name" not in str(val):
            return False
        return any("customtkinter" in f.filename.replace("\\", "/")
                   for f in traceback.extract_tb(tb))

    def report_callback_exception(self, exc, val, tb):
        """30.11: сетка безопасности tk. Раньше сбой в любом callback
        (например NameError в run_internal) уходил в stderr, которого у
        .pyw нет, — кнопка выглядела молчащей. Теперь: строка в журнал,
        тост с ошибкой и traceback в stderr, если он есть."""
        import traceback
        if self._dead_window_noise(val, tb):
            return
        msg = tr("app.err.internal").format(val=val)
        try:
            self.log_line(msg + "\n", "err")
        except Exception:
            pass
        try:
            self.toast(msg, "err")
        except Exception:
            pass
        try:
            if sys.stderr is not None:
                traceback.print_exception(exc, val, tb)
        except Exception:
            pass

    def begin_run(self):
        """24.10: старт операции — блокировка кнопок и переход в журнал.
        Если уже идёт процесс или фоновая витрина, второй запуск не
        начинается: пишем предупреждение и возвращаем False."""
        if self.runner.running or self._bg_active:
            label = (self.runner._label if self.runner.running
                     else self._bg_label)
            msg = tr("app.already_running").format(label=label)
            self.log_line(msg + "\n", "warn")
            self.toast(msg, "warn")
            return False
        self._set_busy(True)
        try:
            self._stop_btn.configure(state="normal")
        except Exception:
            pass
        if _cfg_flag("jump_log", True) and self._current_tab != LOG_TAB:
            self._goto_tab(LOG_TAB)
        return True

    def begin_background(self, label):
        """24.10: фоновая задача без subprocess (ё/е-аудит, сбор витрины).
        Ведёт себя как обычный запуск: блокирует кнопки, включает «Стоп»,
        показывает время в статусе."""
        if self.runner.running or self._bg_active:
            msg = tr("app.already_running").format(
                label=self._bg_label or self.runner._label)
            self.log_line(msg + "\n", "warn")
            self.toast(msg, "warn")
            return False
        self._bg_active = True
        self._bg_label = label
        self._bg_t0 = time.monotonic()
        self._bg_proc = None
        self._set_busy(True)
        try:
            self._stop_btn.configure(state="normal")
        except Exception:
            pass
        self.status.configure(text=tr("app.status.busy").format(label=label))
        if _cfg_flag("jump_log", True) and self._current_tab != LOG_TAB:
            self._goto_tab(LOG_TAB)
        self._bg_job = self.after(100, self._bg_pulse)
        return True

    def _bg_pulse(self):
        self._bg_job = None
        if not self._bg_active:
            return
        try:
            s = int(time.monotonic() - self._bg_t0)
            self.status.configure(
                text=tr("app.status.busy_time").format(
                    label=self._bg_label, t=f"{s // 60}:{s % 60:02d}"))
            if self.progress_bar is not None:
                t = (time.monotonic() - self._bg_t0) % 2.4
                tri = t if t <= 1.2 else 2.4 - t
                self.progress_bar.set(0.08 + 0.82 * (tri / 1.2))
                self.progress_label.configure(text=tr("app.status.working"))
        except Exception:
            pass
        self._bg_job = self.after(100, self._bg_pulse)

    def finish_background(self):
        """24.10: завершение фоновой задачи: снять блокировку и пульс."""
        was_stopped = False
        try:
            was_stopped = STOP_FILE.exists()
        except Exception:
            pass
        if self._bg_job:
            try:
                self.after_cancel(self._bg_job)
            except Exception:
                pass
            self._bg_job = None
        self._bg_active = False
        self._bg_proc = None
        self._set_busy(False)
        try:
            self._stop_btn.configure(state="disabled")
        except Exception:
            pass
        try:
            self.progress_bar.set(0)
            self.progress_label.configure(text="")
            self.status.configure(
                text=tr("app.status.stopped") if was_stopped
                else tr("app.status.ready"))
        except Exception:
            pass
        try:
            STOP_FILE.unlink(missing_ok=True)
        except Exception:
            pass

    def stop_all(self):
        """24.10: единая кнопка «Стоп» для Runner и фоновых витрин."""
        if self.runner.running:
            self.runner.stop()
            return
        if not self._bg_active:
            return
        try:
            STOP_FILE.write_text("stop", encoding="utf-8")
        except Exception:
            pass
        proc = self._bg_proc
        if proc is not None:
            try:
                proc.terminate()
            except Exception:
                pass
        self.log_line(tr("app.bg_stop_flag"))
        self.toast(tr("app.bg_stopping"), "warn")

    def _set_busy(self, busy):
        """21.10: блокировка кнопок инструментов на время операции.
        «Стоп» и инструменты журнала остаются доступны."""
        state = "disabled" if busy else "normal"
        for b in self._big_buttons:
            try:
                b.configure(state=state)
            except Exception:
                pass

    def _on_close(self):
        """20.10: мягкое закрытие: если процесс пишет файлы — даём ему
        докончить текущий файл (до 15 с), затем закрываем окно.
        24.10: спрашиваем подтверждение, если операция ещё идёт."""
        try:
            if self.runner.running or self._bg_active:
                if _cfg_flag("confirm_close", True):
                    from tkinter import messagebox
                    if not messagebox.askyesno(
                            tr("app.close.title"),
                            tr("app.close.text"),
                            icon="warning", parent=self):
                        return
                self.runner._closing = True
                self.stop_all()
                # 24.10: процесс мог ещё не успеть стартовать — ждём его
                # появления, иначе окно закроется, а процесс останется
                deadline = time.monotonic() + 5
                while (self.runner.proc is None and self.runner.running
                       and time.monotonic() < deadline):
                    time.sleep(0.05)
                p = self.runner.proc
                if p is not None:
                    try:
                        p.wait(timeout=_cfg_int("stop_wait_sec", 15, 5, 60))
                    except Exception:
                        # 24.10: не оставляем процесс жить после закрытия
                        try:
                            p.kill()
                        except Exception:
                            pass
                # 24.10: фоновая витрина может писать файлы в потоке —
                # даём ей докончить и обработать очередь, чтобы не
                # оборвать запись на середине
                if self._bg_active:
                    deadline = time.monotonic() + 15
                    while self._bg_active and time.monotonic() < deadline:
                        try:
                            self.update()
                        except Exception:
                            break
                        time.sleep(0.05)
        except Exception:
            pass
        try:
            STOP_FILE.unlink(missing_ok=True)
        except Exception:
            pass
        self._save_ui_state()
        self.destroy()

    def _on_done(self, code=0, elapsed=0.0, stopped=False):
        """21.10: завершение операции — разблокировка кнопок, тост и звук.
        Тост завершения и звук разъединены: тост выключается галочкой
        «Тост при завершении», звук — «Звуковые сигналы» (ошибка всегда
        и тостится и звучит, если звук включён).
        24.10: остановка пользователем — отдельное сообщение, не ошибка."""
        self._set_busy(False)
        try:
            self._stop_btn.configure(state="disabled")
        except Exception:
            pass
        label = getattr(self.runner, "_label", tr("app.operation"))
        mins = f"{int(elapsed) // 60}:{int(elapsed) % 60:02d}"
        if stopped:
            self.status.configure(text=tr("app.status.stopped"))
            self.toast(tr("app.toast.stopped").format(label=label,
                                                      mins=mins), "warn")
            return
        # 25.10: для find_cjk код 1 — штатные находки, а не сбой.
        # 04.11: то же для obsidian-check — найденные ERROR это результат
        # проверки, а не сбой (флаг --exit-zero из запуска убран).
        # 04.11: phrase_check присоединился — код 1 означает найденные штампы.
        # 05.11: full_check («проверить всё») — код 1 это серьёзные находки,
        # а не сбой; раньше профиль показывал «Ошибка» вместо замечаний.
        # 06.11: echo_finder — код 1 «эхо найдено», это результат, не сбой.
        # 21.11: ai_scan — следы ИИ найдены, это результат, не сбой.
        if code == 1 and label in ("find_cjk", "obsidian_check",
                                   "phrase_check", "full_check",
                                   "echo_finder", "ai_scan"):
            self.status.configure(text=tr("app.status.remarks"))
            _toast_beep("warn")
            if _cfg_flag("toast_done", True):
                self.toast(
                    tr("app.toast.remarks").format(label=label,
                                                   mins=mins),
                    "warn", beep=False)
            return
        if code == 0:
            self.status.configure(text=tr("app.status.ready"))
            _toast_beep("ok")  # звук независим от тоста завершения
            if _cfg_flag("toast_done", True):
                self.toast(
                    tr("app.toast.done").format(label=label, mins=mins),
                    "ok", beep=False)
        else:
            self.status.configure(text=tr("app.status.code").format(code=code))
            self.toast(tr("app.toast.error").format(label=label, code=code),
                       "err")

    # --- горячие клавиши ---

    def _bind_hotkeys(self):
        for i, name in enumerate(list(self._tabs), 1):
            if i > 9:
                break
            self.bind_all(f"<Control-Key-{i}>",
                          lambda e, n=name: self._hotkey_tab(n))
        self.bind_all("<Control-s>", lambda e: self._save_cfg_hotkey())
        self.bind_all("<Control-f>", lambda e: self._focus_search())

    def _hotkey_tab(self, name):
        self._goto_tab(name)
        return "break"

    def _focus_search(self):
        self._goto_tab(LOG_TAB)
        self._log_panel.focus_search()
        return "break"

    def _save_cfg_hotkey(self):
        from gui_config import save
        try:
            save()
            self.log_line(tr("app.cfg.saved_log"), "ok")
            self.toast(tr("app.cfg.saved_toast"), "ok", beep=False)
        except Exception as e:
            self.log_line(tr("app.cfg.save_fail").format(e=e), "err")
        return "break"

    def _save_report(self, text=None):
        if text is None:
            text = self._log_panel.get_text()
        text = (text or "").strip()
        if not text:
            self.toast(tr("app.log.empty"), "warn", beep=False)
            return
        base = self._reports_dir()
        pth = filedialog.asksaveasfilename(
            initialdir=str(base), defaultextension=".txt",
            filetypes=[(tr("app.log.filetype_txt"), "*.txt"),
                       (tr("app.log.filetype_md"), "*.md")])
        if not pth:
            return
        try:
            Path(pth).write_text(text, encoding="utf-8")
        except Exception as e:
            self.log_line(tr("app.log.save_fail").format(e=e), "err")
            self.toast(tr("app.log.save_fail_toast"),
                       "err")
            return
        self.log_line(tr("app.log.saved_log"), "ok")
        self.log_line(f"{pth}\n")
        self.toast(tr("app.log.saved_toast").format(name=Path(pth).name),
                   "ok", beep=False)
        # 06.11: «Открывать отчёт после сохранения» — файл сразу на экране
        if _cfg_flag("ui.report_open", False):
            open_text_file(Path(pth), self.log_line)

    def _reports_dir(self):
        """24.10: папка отчётов из настроек, иначе reports/ рядом."""
        custom = str(CFG.get("report_dir", "") or "").strip()
        if custom:
            custom = os.path.expandvars(os.path.expanduser(custom))
        base = Path(custom) if custom else REPORTS_DIR
        try:
            base.mkdir(parents=True, exist_ok=True)
        except Exception:
            base = REPORTS_DIR
            try:
                base.mkdir(exist_ok=True)
            except Exception:
                pass
        return base


def _stale_redirect():
    """08.11: старая копия не запускается — эстафета свежей.

    Патник (update.bat + ярлыки) записывает путь основной копии в
    %APPDATA%/TextTools/canonical.txt. Если запустили копию СТАРШЕ
    канонической — показываем сообщение и открываем каноническую:
    ни через батник, ни через ярлык, ни напрямую pythonw старая
    версия больше не запустится. Любая ошибка здесь глушится —
    защита не имеет права сломать обычный запуск. Для --tool-run
    не вызывается (внутренние инструменты живут в своей копии)."""
    try:
        if getattr(sys, "frozen", False):
            return  # exe-сборка следит за собой сама
        root = os.environ.get("APPDATA", "")
        if not root:
            return
        marker = Path(root) / "TextTools" / "canonical.txt"
        if not marker.is_file():
            return
        raw = marker.read_text(encoding="utf-8-sig", errors="ignore")
        raw = raw.strip().strip('"').strip()
        if not raw:
            return
        canon = Path(raw)
        if not canon.is_dir() or not (canon / "gui_ctk.pyw").is_file():
            return  # маркер протух — обычный запуск без блокировки
        try:
            canon = canon.resolve()
        except Exception:
            return
        if os.path.normcase(str(canon)) == os.path.normcase(str(HERE)):
            return  # это и есть основная копия
        src = canon / "textools.py"
        m = re.search(r'__version__\s*=\s*["\']([^"\']+)["\']',
                      src.read_text(encoding="utf-8", errors="ignore")[:4000])
        if not m:
            return
        can_ver = m.group(1)

        def _num(v):
            return tuple(int(x) for x in v.split(".") if x.isdigit())

        if _num(can_ver) <= _num(APP_VERSION):
            return  # каноническая не новее нас — маркер устарел, работаем
        # Диалог — по возможности; если он не открылся (нет дисплея,
        # странный environment), эстафета всё равно состояться должна.
        try:
            from tkinter import messagebox
            _r = tk.Tk()
            _r.withdraw()
            messagebox.showinfo(
                tr("app.stale.title"),
                tr("app.stale.text").format(v=APP_VERSION, here=HERE,
                                            cv=can_ver, canon=canon))
            _r.destroy()
        except Exception:
            pass
        subprocess.Popen([sys.executable, str(canon / "gui_ctk.pyw")],
                         cwd=str(canon))
        sys.exit(0)
    except SystemExit:
        raise
    except Exception:
        pass  # защита не имеет права сломать обычный запуск


def _selftest():
    """21.11 (TD-05): живая самопроверка окна — «запустился,
    отрисовался, закрылся». Вызывается как `python gui_ctk.pyw
    --selftest` (это делает doctor --gui); диагностика — одна строка
    SELFTEST <json> в stdout, код 0 или 1. Без журнал-записей старта:
    это диагностический прогон, а не рабочий сеанс."""
    info = {"ok": False, "version": APP_VERSION,
            "py": sys.version.split()[0], "ctk": "",
            "tabs": [], "tab_count": 0, "error": "",
            "wiring": False}
    try:
        import json as _json
        app = App()
        app.update_idletasks()  # окно реально отрисовалось
        app.update()
        info["tabs"] = sorted(str(x) for x in app.nb._tab_dict)
        info["tab_count"] = len(info["tabs"])
        info["ctk"] = str(getattr(ctk, "__version__", ""))
        # 05.12: проводка обработчиков — вкладки берут приложение кликом
        # из модуля gui_ctk (from gui_ctk import _app). При прямом
        # запуске без алиаса sys.modules они видят второй экземпляр с
        # _app=None (живая машина: «NoneType has no attribute
        # log_line/_reports_dir» на каждой кнопке). Здесь проверяем,
        # что модуль gui_ctk и это окно — один экземпляр.
        import gui_ctk
        info["wiring"] = (gui_ctk._app is app)
        if not info["wiring"]:
            raise RuntimeError("wiring: gui_ctk._app — не это приложение "
                               "(второй экземпляр модуля gui_ctk?)")
        app.destroy()
        info["ok"] = True
    except SystemExit as e:
        info["error"] = f"SystemExit: {getattr(e, 'code', '')}"
    except Exception as e:
        info["error"] = f"{type(e).__name__}: {e}"
        try:
            _log_crash("selftest")
        except Exception:
            pass  # диагностика не имеет права упасть молча, но и сама не падает
    try:
        import json as _json
        print("SELFTEST " + _json.dumps(info, ensure_ascii=False))
    except Exception:
        print(f"SELFTEST {info}")
    sys.exit(0 if info["ok"] else 1)


def main():
    sys.excepthook = _sys_excepthook  # 20.10: runtime падения тоже в журнал
    # 26.10 (exe): self-run внутренних инструментов. exe перезапускает
    # себя с "--tool-run <modname> [args...]"; здесь распаковываем и
    # вызываем tools.<modname>.main(args) (find_cjk — отдельный модуль).
    # Никакого GUI: тихий процесс, результат в stdout как обычно.
    if "--tool-run" in sys.argv:
        i = sys.argv.index("--tool-run")
        modname = sys.argv[i + 1] if len(sys.argv) > i + 1 else ""
        args = sys.argv[i + 2:]
        try:
            if modname == "find_cjk":
                from core import find_cjk
                sys.exit(find_cjk.main(args))
            if modname == "passive":
                from core import passive
                sys.exit(passive.main(args))
            import importlib
            m = importlib.import_module(f"tools.{modname}")
            sys.exit(m.main(args))
        except SystemExit:
            raise
        except Exception:
            import traceback
            traceback.print_exc()
            try:
                _log_crash(f"tool-run {modname}")
            except Exception:
                pass
            sys.exit(1)
    # 21.11 (TD-05): самопроверка окна для doctor --gui. До
    # _stale_redirect: проверяется именно та копия, которую спросили,
    # подмена на «свежую» здесь неуместна.
    if "--selftest" in sys.argv:
        _selftest()
        return
    _stale_redirect()  # 08.11: старая копия не запускается — открываем свежую
    _log_info(f"START pid={os.getpid()} py={sys.version.split()[0]} "
              f"app={APP_VERSION} exe={sys.executable}")
    try:
        app = App()
        _log_info("BUILD DONE")
    except Exception:
        _log_crash("startup")
        raise
    _log_info("MAINLOOP")
    app.mainloop()
    _log_info("CLOSED")


if __name__ == "__main__":
    main()
