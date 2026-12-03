"""
Тесты CLI-команды passive (textools.py): проводка core/passive.main
через подкоманду — контракт как у cjk: 0 чисто, 1 кандидаты,
2 путь не найден.

Запуск:  python -m pytest test/test_cli_passive.py
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _cli(*args):
    return subprocess.run(
        [sys.executable, "textools.py", *args],
        cwd=ROOT, capture_output=True, text=True)


def test_passive_visible_in_help():
    r = _cli("--help")
    assert r.returncode == 0
    assert "passive" in r.stdout


def test_passive_finds_candidates(tmp_path):
    f = tmp_path / "глава.md"
    f.write_text("Дом был построен в 1900 году.\n", encoding="utf-8")
    r = _cli("passive", "--input", str(f), "--lang", "ru")
    assert r.returncode == 1  # 1 — штатные кандидаты
    assert "Итого кандидатов: 1" in r.stdout
    assert "быть + краткое причастие" in r.stdout


def test_passive_clean_returns_zero(tmp_path):
    f = tmp_path / "глава.md"
    f.write_text("Мальчик съел яблоко.\n", encoding="utf-8")
    r = _cli("passive", "--input", str(f), "--lang", "ru")
    assert r.returncode == 0
    assert "ЧИСТО" in r.stdout


def test_passive_exit_zero(tmp_path):
    f = tmp_path / "глава.md"
    f.write_text("Дом был построен.\n", encoding="utf-8")
    r = _cli("passive", "--input", str(f), "--lang", "ru", "--exit-zero")
    assert r.returncode == 0


def test_passive_missing_path_returns_two():
    r = _cli("passive", "--input", "Z:/нет/такого/пути", "--lang", "ru")
    assert r.returncode == 2


def test_passive_lang_axis(tmp_path):
    f = tmp_path / "глава.md"
    f.write_text("The apple was eaten by the boy.\n", encoding="utf-8")
    r = _cli("passive", "--input", str(f), "--lang", "en")
    assert r.returncode == 1
    assert "be + причастие" in r.stdout


def test_passive_json_file(tmp_path):
    f = tmp_path / "глава.md"
    f.write_text("Дом был построен.\n", encoding="utf-8")
    out = tmp_path / "отчёт.json"
    r = _cli("passive", "--input", str(f), "--lang", "ru",
             "--json", str(out))
    assert r.returncode == 1
    assert out.exists()
    assert "passive" in out.read_text(encoding="utf-8") or \
        "краткое" in out.read_text(encoding="utf-8")


def test_passive_quiet(tmp_path):
    f = tmp_path / "глава.md"
    f.write_text("Дом был построен.\n", encoding="utf-8")
    r = _cli("passive", "--input", str(f), "--lang", "ru", "--quiet")
    assert r.returncode == 1
    assert "Итого кандидатов: 1" in r.stdout
    assert "«построен»" not in r.stdout
