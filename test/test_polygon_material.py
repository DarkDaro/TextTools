# -*- coding: utf-8 -*-
"""Новый материал полигона (24.12): функции и кнопки, которых не хватало.

Проверяет, что файлы test/demo_garbage/vault/Полигон/11_функции и DOCX
из 08_файлы действительно дают находки профильным движкам (read-only,
оригинал полигона не меняется).
"""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POLY = (ROOT / "test" / "demo_garbage" / "vault" / "Полигон")
FUNCS = POLY / "11_функции"

NEW_FILES = [
    FUNCS / "пассив_ru.md",
    FUNCS / "пассив_en.md",
    FUNCS / "паразиты.md",
    FUNCS / "ё_спорные.md",
    FUNCS / "english_sample.md",
    FUNCS / "имена_в_падежах.md",
    FUNCS / "якоря_и_картинки.md",
    FUNCS / "корейский_한국어.md",
    POLY / "08_файлы" / "документ_таблица.docx",
]


def cli(*args):
    env = {**os.environ, "PYTHONIOENCODING": "utf-8:replace"}
    r = subprocess.run(
        [sys.executable, str(ROOT / "textools.py"), *args],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
        errors="replace", timeout=120, env=env)
    assert "Traceback" not in (r.stdout or "") + (r.stderr or ""), \
        (args, r.stdout, r.stderr)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def test_new_material_files_exist():
    for p in NEW_FILES:
        assert p.is_file(), p
        assert p.stat().st_size > 0, p


def test_passive_ru_and_en():
    rc, out = cli("passive", "--input", str(FUNCS / "пассив_ru.md"),
                  "--exit-zero")
    assert rc == 0
    assert "Итого кандидатов:" in out and "построен" in out, out

    rc, out = cli("passive", "--input", str(FUNCS / "пассив_en.md"),
                  "--lang", "en", "--exit-zero")
    assert rc == 0
    assert "was opened" in out and "Итого кандидатов:" in out, out


def test_parasites_and_yo():
    rc, out = cli("parasites", "--input", str(FUNCS / "паразиты.md"))
    assert rc == 0
    assert "как бы" in out and "ИТОГО:" in out, out

    rc, out = cli("yo", "--input", str(FUNCS / "ё_спорные.md"))
    assert rc == 0
    assert "все / всё" in out or "всё / все" in out, out


def test_cjk_korean_and_broken_anchors():
    rc, out = cli("cjk", "--input", str(FUNCS / "корейский_한국어.md"),
                  "--exit-zero")
    assert rc == 0
    assert "한" in out or "Хангыль" in out, out

    rc, out = cli("broken-links",
                  "--input", str(FUNCS / "якоря_и_картинки.md"))
    assert rc == 0
    assert "Битых вики-ссылок: 2" in out, out


def test_names_cast_and_docx_structure():
    rc, out = cli("cast", "--input", str(FUNCS / "имена_в_падежах.md"),
                  "--out", "-")
    assert rc == 0
    assert "Эрику" in out and "Мастера Кайдзо" in out, out

    docx = POLY / "08_файлы" / "документ_таблица.docx"
    rc, out = cli("passive", "--input", str(docx), "--exit-zero")
    assert rc == 0
    assert "проверено" in out or "Файлов" in out, out
