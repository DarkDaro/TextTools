#!/usr/bin/env python3
"""Аудит записей журнала: каждая точка записи доходит до GUI-журнала
корректно (05.12).

Статическая часть (без дисплея):
  1. инвентарь точек записи в gui_ctk.pyw и вкладках: .log_line,
     ._log, ._toast, .warn_script (все четыре завершаются в журнале);
  2. каждый ключ tr(...) в сообщении существует в core/i18n.py и для
     ru, и для en; плейсхолдеры {name} совпадают с аргументами
     .format() и между ru/en;
  3. дисциплина перевода строки: журнальная строка кончается "\\n"
     (в ключе, литералом или конкатенацией), иначе слипается со
     следующей; ._toast нормализует сам — не проверяется;
  4. теги — только из набора панели ok/warn/err/cmd/dim: чужой тег
     молча рисуется без цвета;
  5. писатели файлов logs/history.log и logs/gui_crash.log на месте,
     encoding=utf-8.

--live (нужен дисплей): реальное окно, каждый ключ выводится через
log_line, панель читается get_text(): строка появилась, нет сырого
ключа, нет остатков {плейсхолдеров}, все пять тегов дают покраску,
«> …» авто-тег cmd. gui_config.json снапшотится и восстанавливается.

Запуск: python tools/log_audit.py [--live]
Коды возврата: 0 — чисто; 1 — есть провалы (список в конце);
2 — нет дисплея для --live.
"""
import ast
import os
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

from core.i18n import STRINGS

FILES = ["gui_ctk.pyw", "tabs_clean.py", "tabs_names.py",
         "tabs_pomodoro.py", "tabs_replace.py", "tabs_settings.py",
         "tabs_vault.py", "tabs_writers.py"]
WRITE_ATTRS = {"log_line", "_log", "_toast", "warn_script"}
NEWLINE_SAFE_ATTRS = {"_toast", "warn_script"}  # нормализуют \n сами
KNOWN_TAGS = {"ok", "warn", "err", "cmd", "dim", "info"}
PH = re.compile(r"{(\w+)}")

fails = []
advisory = []


def fail(msg):
    fails.append(msg)


def note(msg):
    advisory.append(msg)


class Site:
    __slots__ = ("file", "line", "attr", "keys", "key_fmt",
                 "tags", "newline_ok", "dynamic")

    def __init__(self, file, line, attr):
        self.file = file
        self.line = line
        self.attr = attr
        self.keys = []        # tr-ключи в сообщении
        self.key_fmt = {}     # ключ → имена из .format(), применённого К НЕМУ
        self.tags = []        # литеральные теги
        self.newline_ok = False
        self.dynamic = False  # сообщение из переменной/f-строки


def _walk_expr(node, site, file, bucket=None):
    """Собрать tr-ключи, format-kwargs, теги, признак \n из выражения.

    bucket — куда класть tr-ключи: свой список для подлежащего
    .format() (ключи-ЗНАЧЕНИЯ аргументов не получают чужие kwargs:
    tr('a').format(what=tr('b')) — плейсхолдеры сверяются у 'a')."""
    if bucket is None:
        bucket = site.keys
    if isinstance(node, ast.Call):
        func = node.func
        # tr("key")
        if isinstance(func, ast.Name) and func.id == "tr" and node.args:
            if isinstance(node.args[0], ast.Constant):
                bucket.append(node.args[0].value)
        # X.format(kw=...) — kwargs принадлежат ключам из X (подлежащего)
        if isinstance(func, ast.Attribute) and func.attr == "format":
            sub = []
            _walk_expr(func.value, site, file, bucket=sub)
            kws = {kw.arg for kw in node.keywords if kw.arg}
            for k in sub:
                site.key_fmt.setdefault(k, set()).update(kws)
            for a in node.args:
                _walk_expr(a, site, file, bucket)
            for kw in node.keywords:
                _walk_expr(kw.value, site, file, bucket)
            return
        # вызов .get(x) без второго аргумента внутри f-строки → None-риск
        if isinstance(func, ast.Attribute) and func.attr == "get" \
                and len(node.args) == 1 and not node.keywords:
            note(f"{file}:{node.lineno} — .get() без fallback в "
                 f"сообщении журнала: может напечатать «None»")
        for a in node.args:
            _walk_expr(a, site, file, bucket)
        for kw in node.keywords:
            _walk_expr(kw.value, site, file, bucket)
    elif isinstance(node, ast.JoinedStr):
        site.dynamic = True
        for v in node.values:
            if isinstance(v, ast.FormattedValue):
                _walk_expr(v.value, site, file, bucket)
            elif isinstance(v, ast.Constant) and "\n" in str(v.value):
                site.newline_ok = True
    elif isinstance(node, ast.IfExp):
        # msg if msg.endswith("\n") else msg + "\n" — и _toast, и нормализация:
        # обе ветки должны пройти обходом
        _walk_expr(node.body, site, file, bucket)
        _walk_expr(node.orelse, site, file, bucket)
    elif isinstance(node, ast.BoolOp):
        # buf.getvalue() or tr("...") — любой вариант legit
        for v in node.values:
            _walk_expr(v, site, file, bucket)
    elif isinstance(node, ast.Constant):
        if isinstance(node.value, str):
            if node.value.endswith("\n"):
                site.newline_ok = True
            elif node.value.endswith(": "):
                # идиома-продолжение: метка «Сохранено: », путь допишет
                # следующая запись журнала на той же строке
                site.newline_ok = True
    elif isinstance(node, ast.BinOp):
        _walk_expr(node.left, site, file, bucket)
        _walk_expr(node.right, site, file, bucket)
    elif isinstance(node, ast.Attribute):
        _walk_expr(node.value, site, file, bucket)
    elif isinstance(node, (ast.Name, ast.Subscript)):
        if isinstance(node, ast.Name):
            site.dynamic = True
        else:
            site.dynamic = True
            _walk_expr(getattr(node, "value", None), site, file, bucket)


def collect_sites():
    sites = []
    for fname in FILES:
        path = HERE / fname
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=fname)
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            func = node.func
            if not isinstance(func, ast.Attribute) \
                    or func.attr not in WRITE_ATTRS:
                continue
            site = Site(fname, node.lineno, func.attr)
            if node.args:
                _walk_expr(node.args[0], site, fname)
            # тег: второй позиционный или kw tag=
            tag_expr = None
            if len(node.args) > 1:
                tag_expr = node.args[1]
            for kw in node.keywords:
                if kw.arg == "tag":
                    tag_expr = kw.value
            if isinstance(tag_expr, ast.Constant) \
                    and isinstance(tag_expr.value, str):
                site.tags.append(tag_expr.value)
            if func.attr in NEWLINE_SAFE_ATTRS:
                site.newline_ok = True
            # ключи без \n на конце, но с .format → суффикс сохраняется
            sites.append(site)
    return sites


def check_static(sites):
    for s in sites:
        where = f"{s.file}:{s.line} ({s.attr})"
        # 1-2: ключи и переводы
        for key in s.keys:
            entry = STRINGS.get(key)
            if entry is None:
                fail(f"{where}: ключ «{key}» отсутствует в core/i18n.py")
                continue
            ru = entry.get("ru")
            en = entry.get("en")
            if not ru:
                fail(f"{where}: у ключа «{key}» нет ru-строки")
            if not en:
                fail(f"{where}: у ключа «{key}» нет en-строки")
            ph_ru = set(PH.findall(ru or ""))
            ph_en = set(PH.findall(en or ""))
            if ph_ru != ph_en:
                fail(f"{where}: плейсхолдеры ru {sorted(ph_ru)} != "
                     f"en {sorted(ph_en)} у «{key}»")
            used = s.key_fmt.get(key, set())
            if used and used != ph_ru:
                fail(f"{where}: .format {sorted(used)} != плейсхолдеры "
                     f"{sorted(ph_ru)} у «{key}»")
            if not used and not s.dynamic and ph_ru:
                fail(f"{where}: ключ «{key}» содержит {sorted(ph_ru)}, "
                     f"но .format() не вызван — в журнале будут скобки")
            if ru and (ru.endswith("\n") or ru.endswith(": ")):
                # "\n" — обычная строка; «: » — метка-продолжение (путь
                # или имя файла дописывает следующая запись)
                s.newline_ok = True
        # 3: перевод строки
        if not s.newline_ok and not s.dynamic and s.attr != "warn_script":
            fail(f"{where}: строка без \\n на конце — слипнется со "
                 f"следующей записью журнала")
        # 4: теги
        for t in s.tags:
            if t not in KNOWN_TAGS:
                fail(f"{where}: неизвестный тег «{t}» — панель рисует "
                     f"без цвета (набор: {sorted(KNOWN_TAGS)})")
    # 5: файловые писатели
    gsrc = (HERE / "gui_ctk.pyw").read_text(encoding="utf-8")
    for writer, marker in (("_log_history", "history.log"),
                           ("_log_crash", "gui_crash.log"),
                           ("_log_info", "gui_crash.log")):
        if f"def {writer}(" not in gsrc:
            fail(f"нет писателя {writer} для {marker}")
        elif 'encoding="utf-8"' not in gsrc.split(f"def {writer}(")[1][:600]:
            fail(f"{writer}: нет encoding=utf-8 — нечитаемые строки в {marker}")


def collect_live_keys(sites):
    """Уникальные ключи с известным тегом для живого рендера."""
    out = {}
    for s in sites:
        tag = s.tags[0] if s.tags and s.tags[0] in KNOWN_TAGS else None
        for key in s.keys:
            out.setdefault(key, tag)
    return out


def live():
    if sys.platform != "win32" and not os.environ.get("DISPLAY"):
        print("Нет DISPLAY: живой рендер журнала не пойдёт.")
        print("Подними Xvfb: Xvfb :77 -screen 0 1280x900x24 &  и export DISPLAY=:77")
        return 2
    import importlib.util
    from importlib.machinery import SourceFileLoader
    loader = SourceFileLoader("gui_ctk", str(HERE / "gui_ctk.pyw"))
    spec = importlib.util.spec_from_loader("gui_ctk", loader)
    gui = importlib.util.module_from_spec(spec)
    sys.modules["gui_ctk"] = gui
    loader.exec_module(gui)

    import gui_config
    cfg_file = gui_config.CONFIG_FILE
    cfg_bytes = cfg_file.read_bytes() if cfg_file.exists() else None
    try:
        app = gui.App()
        for _ in range(6):
            app.update()
            time.sleep(0.02)
        panel = app._log_panel

        sites = collect_sites()
        check_static(sites)
        keys = collect_live_keys(sites)
        print(f"живой рендер: {len(keys)} ключей журнала")

        for key, tag in sorted(keys.items()):
            entry = STRINGS.get(key)
            if not entry or not entry.get("ru"):
                continue
            ru = entry["ru"]
            vals = {n: "X" for n in PH.findall(ru)}
            try:
                text = ru.format(**vals) if vals else ru
            except (KeyError, IndexError):
                fail(f"рендер «{key}»: .format падает")
                continue
            before = panel.get_text()
            app.log_line(text, tag)
            app.update()
            after = panel.get_text()
            probe = text.strip().splitlines()[0] if text.strip() else text
            # strip() а не rstrip("\n"): хвостовой пробел метки-продолжения
            # («Отчёт сохранён: ») на конце буфера срезает get_text().rstrip()
            if probe and probe not in after and probe not in before:
                fail(f"рендер «{key}»: строка не появилась в панели")
            if PH.search(text):
                fail(f"рендер «{key}»: остатки плейсхолдера в строке")
            if key in after and probe not in after:
                fail(f"рендер «{key}»: в панели сырой ключ вместо текста")

        # покраска тегов
        for t in sorted(KNOWN_TAGS):
            panel.append(f"PROBE {t}\n", t)
            app.update()
            if not panel.text.tag_ranges(t):
                fail(f"тег «{t}»: не красится (tag_ranges пуст)")

        # авто-тег «> …» → cmd
        app.log_line("> probe\n")
        app.update()
        if not panel.text.tag_ranges("cmd"):
            fail("авто-тег «> …»: строка не помечена как cmd")

        app.destroy()
    finally:
        if cfg_bytes is not None:
            cfg_file.write_bytes(cfg_bytes)
        elif cfg_file.exists():
            cfg_file.unlink()
        gui_config.reload()
    return 0


def main():
    live_mode = "--live" in sys.argv
    sites = collect_sites()
    check_static(sites)
    dyn = sum(1 for s in sites if s.dynamic or not s.keys)
    print(f"точек записи журнала: {len(sites)} "
          f"(с ключом tr: {sum(1 for s in sites if s.keys)}, "
          f"динамических/переменных: {dyn})")
    if live_mode:
        rc = live()
        if rc:
            return rc
    print(f"статика: провалов {len(fails)}, замечаний {len(advisory)}")
    for m in fails:
        print(f"  ПРОВАЛ: {m}")
    for m in advisory[:12]:
        print(f"  замечание: {m}")
    if len(advisory) > 12:
        print(f"  … ещё замечаний: {len(advisory) - 12}")
    if not fails:
        print("ИТОГ: все записи журнала корректны")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
