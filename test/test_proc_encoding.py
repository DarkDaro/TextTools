# -*- coding: utf-8 -*-
"""
Тесты кодировки захвата вывода дочерних процессов (06.12).

Присланный с живой машины лог: в журнале GUI у doctor и смоука вылезал
«Exception in thread Thread-1 (_readerthread) … UnicodeDecodeError:
'charmap' codec can't decode byte 0x98», а смоук падал TypeError в
cli_smoke._report. Причина: text=True без encoding читает вывод в
кодировке локали (на Windows — cp1251), дети же пишут UTF-8 (GUI
задаёт им PYTHONIOENCODING=utf-8). Читатель-поток умирает,
stdout/stderr становятся None, проверки «Traceback» in out падают.

Два уровня защиты:
  1. каждый текстовый захват production-кода обязан иметь явные
     encoding="utf-8" + errors="replace" — AST-аудит ниже ловит дрейф;
  2. захват с такой обкаткой не роняет читателя и не возвращает None,
     даже если ребёнок выдал сырой байт вне UTF-8 (тот самый 0x98) или
     писал вообще в другой кодировке.

Байтовый захват (capture_output без text) не проверяется: он ничего
не декодирует сам, строку собирает вызывающий код.

Запуск:  python -m pytest test/test_proc_encoding.py
"""
import ast
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# production-файлы, которые запускают детей и читают их вывод
# (песочничные tools/* не включены — живут только на Linux)
AUDITED = [
    "gui_ctk.pyw", "textools.py", "widgets_ctk.py", "review_dialog.py",
    "tabs_clean.py", "tabs_names.py", "tabs_pomodoro.py",
    "tabs_replace.py", "tabs_settings.py", "tabs_vault.py",
    "tabs_writers.py",
    "tools/app_check.py", "tools/cli_smoke.py", "tools/meta_check.py",
    "tools/updater.py", "tools/gui_gate.py", "tools/copy_doctor.py",
    "tools/qa_shots.py",
]


def _text_captures_without_encoding(path):
    """[(файл, строка, имя)] вызовов subprocess.run/Popen в текстовом
    режиме без явной encoding. ast'ом — чтобы не зависеть от формата
    кода и ловить и run, и Popen, и check_*."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    found = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        f = node.func
        if not (isinstance(f, ast.Attribute)
                and f.attr in ("run", "Popen", "check_output", "check_call")
                and isinstance(f.value, ast.Name)
                and f.value.id == "subprocess"):
            continue
        kw = {k.arg: k.value for k in node.keywords if k.arg}

        def is_true(name):
            v = kw.get(name)
            return isinstance(v, ast.Constant) and v.value is True

        if is_true("text") or is_true("universal_newlines"):
            if "encoding" not in kw:
                found.append((path.name, node.lineno, f.attr))
    return found


def test_all_text_captures_declare_utf8():
    """Каждый текстовый захват subprocess в production-коде — с явной
    encoding: иначе на Windows cp1251-читатель умирает на UTF-8-выводе
    детей, трейсбек уходит в журнал, потоки становятся None."""
    bad = []
    for rel in AUDITED:
        p = ROOT / rel
        assert p.is_file(), f"файл пропал из production-списка: {rel}"
        bad += _text_captures_without_encoding(p)
    assert not bad, (
        "text-захваты без encoding= (на Windows читают cp1251): "
        + ", ".join(f"{f}:{n} subprocess.{c}()" for f, n, c in bad))


def test_capture_survives_undecodable_byte():
    """Захват с обкаткой utf-8/replace: сырой байт 0x98 (тот самый из
    лога живой машины) не роняет читателя — потоки остаются строками,
    битый байт заменяется на U+FFFD, код возврата доходит."""
    p = subprocess.run(
        [sys.executable, "-c",
         "import sys; sys.stdout.buffer.write(b'a\\x98b'); "
         "sys.stdout.buffer.flush(); "
         "sys.stderr.buffer.write(b'c\\x98d')"],
        capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert p.returncode == 0
    assert isinstance(p.stdout, str) and isinstance(p.stderr, str)
    assert "\ufffd" in p.stdout and "\ufffd" in p.stderr


def test_capture_survives_foreign_child_encoding():
    """Ребёнок, насильно пишущий в чужой кодировке (как Windows-ребёнок
    в cp1251 при utf-8-читателе), тоже не роняет захват: кракозябры —
    но строка, не None и не исключение."""
    p = subprocess.run(
        [sys.executable, "-c", "print('привет')"],
        capture_output=True, text=True, encoding="utf-8",
        errors="replace", env={"PYTHONIOENCODING": "cp1251"})
    assert p.returncode == 0
    assert isinstance(p.stdout, str) and p.stdout.strip()
