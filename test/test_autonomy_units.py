# -*- coding: utf-8 -*-
"""
Автономность утилиты: деградация без внешних опор.

Проверяем, что программа выживает в среде, где чего-то нет:
- словарь YAML отсутствует / битый / чужой структуры — движок работает
  с пустым списком и печатает предупреждение (core/dictload);
- gui_config.json отсутствует / битый — настройки откатываются к
  умолчаниям, а первая же запись перезаписывает файл валидным JSON
  (самолечение, gui_config);
- версия CLI отвечает без конфига и без сети.

Запуск: python -m pytest test/test_autonomy_units.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

from core import dictload  # noqa: E402
import gui_config  # noqa: E402


# --- словари: отсутствие и битые файлы не роняют движок ----------------

def test_missing_dict_warns_and_empty(capsys):
    out = dictload.load_list("data/__нет_такого_словаря__.yaml")
    assert out == []
    assert "ПРЕДУПРЕЖДЕНИЕ" in capsys.readouterr().out


def test_broken_yaml_warns_and_empty(tmp_path, capsys):
    p = tmp_path / "broken.yaml"
    p.write_text("ключ: [незакрытый", encoding="utf-8")
    assert dictload.load_list(str(p)) == []
    assert dictload.load_mapping(str(p)) == {}
    assert "ПРЕДУПРЕЖДЕНИЕ" in capsys.readouterr().out


def test_wrong_shape_warns_and_empty(tmp_path, capsys):
    p_list = tmp_path / "is_dict.yaml"
    p_list.write_text("- а\n- б\n", encoding="utf-8")
    assert dictload.load_mapping(str(p_list)) == {}
    p_map = tmp_path / "is_list.yaml"
    p_map.write_text("а: б\n", encoding="utf-8")
    assert dictload.load_list(str(p_map)) == []
    assert capsys.readouterr().out.count("ПРЕДУПРЕЖДЕНИЕ") == 2


def test_valid_list_and_mapping(tmp_path):
    p = tmp_path / "ok.yaml"
    p.write_text("- как бы\n- в общем\n", encoding="utf-8")
    assert dictload.load_list(str(p)) == ["как бы", "в общем"]
    p2 = tmp_path / "ok_map.yaml"
    p2.write_text('стало: было\nмного: ["раз", "раза"]\n', encoding="utf-8")
    m = dictload.load_mapping(str(p2))
    assert m == {"стало": "было", "много": ["раз", "раза"]}


# --- конфиг: отсутствие и битый JSON → дефолты и самолечение ----------

def test_missing_config_gives_defaults(tmp_path, monkeypatch):
    monkeypatch.setattr(gui_config, "CONFIG_FILE",
                        tmp_path / "gui_config.json")
    # кэш в None — единственный путь, при котором файл реально читается;
    # reset() кладёт в кэш {} и файл не смотрит (сброс снаружи)
    monkeypatch.setattr(gui_config, "_config", None)
    assert gui_config.CFG.get("sound", True) is True
    assert gui_config.CFG.get("toast_ms", 4200) == 4200
    # файл сам не создаётся, пока нечего писать
    assert not (tmp_path / "gui_config.json").exists()


def test_corrupt_config_falls_back_and_self_heals(tmp_path, monkeypatch):
    cfg_path = tmp_path / "gui_config.json"
    cfg_path.write_text("{ битый json без конца", encoding="utf-8")
    monkeypatch.setattr(gui_config, "CONFIG_FILE", cfg_path)
    monkeypatch.setattr(gui_config, "_config", None)  # заставить читать файл

    # чтение из битого файла — умолчание, а не падение
    assert gui_config.CFG.get("show_cmd", True) is True

    # первая же запись самолечит файл: валидный JSON с новым значением
    gui_config.CFG.set("show_cmd", False)
    data = json.loads(cfg_path.read_text(encoding="utf-8"))
    assert data["show_cmd"] is False
    # перечитали с диска — значение живёт и после перезапуска
    monkeypatch.setattr(gui_config, "_config", None)
    assert gui_config.CFG.get("show_cmd", True) is False


# --- CLI отвечает без сети и без живой оболочки ------------------------

def test_cli_version_answers_offline():
    import subprocess
    r = subprocess.run(
        [sys.executable, str(HERE / "textools.py"), "--version"],
        capture_output=True, text=True, timeout=60)
    assert r.returncode == 0
    assert "textools" in r.stdout
