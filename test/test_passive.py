"""
Движок пассивного залога (core/passive.py): правила опознания из
разбора «Пассивный залог (30.11)» (docs/STATUS.md), примеры — те же,
что записаны в разборе. Философия: кандидат, не ошибка.

Запуск:  python -m pytest test/test_passive.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

from core import morph
from core import passive
from core.dictload import load_set

RU_BE = "Дом был построен."
RU_JUSTIFIED = "Мост был построен в 1900 году."
RU_SHORT = "Всё решено."
RU_SYA_AGENT = "Дом строится рабочими."
RU_ACTIVE = "Мальчик съел яблоко."
RU_REFLEXIVE = "Он улыбается и рассказывает про новый дом."
RU_AGENTLESS = "Дом строится уже три года."
RU_ADJ = "Дом был большой."

EN_AGENT = "The apple was eaten by the boy."
EN_IRREG = "The house was built in 1900."
EN_REG = "The report is written."
EN_PROG = "The bridge was being rebuilt."
EN_ACTIVE = "The boy ate the apple."
EN_ADJ = "He is tall."


def kinds(findings):
    return [f["kind"] for f in findings]


# --- ru: совершенный вид — «быть» + краткое причастие --------------------

def test_ru_be_participle():
    res = passive.scan_text(RU_BE, lang="ru")
    assert kinds(res) == ["быть + краткое причастие"]
    assert res[0]["fragment"].lower() == "построен"
    assert res[0]["agent"] is False


def test_ru_be_participle_with_agent():
    res = passive.scan_text("Дом был построен рабочими за год.", lang="ru")
    assert kinds(res) == ["быть + краткое причастие"]
    assert res[0]["agent"] is True


def test_ru_justified_passive_is_still_a_candidate():
    # «оправданный пассив не пугаем» — но он кандидат, подсветка честная
    assert len(passive.scan_text(RU_JUSTIFIED, lang="ru")) == 1


def test_ru_short_participle_alone():
    assert kinds(passive.scan_text(RU_SHORT, lang="ru")) == ["краткое причастие"]


def test_ru_active_not_flagged():
    assert passive.scan_text(RU_ACTIVE, lang="ru") == []


def test_ru_reflexive_without_agent_not_flagged():
    # без деятеля -ся не подсвечиваем — иначе шум на каждом «улыбается»
    assert passive.scan_text(RU_REFLEXIVE, lang="ru") == []


def test_ru_agentless_sya_not_flagged():
    # «Дом строится» без деятеля — слишком двусмысленно для подсветки
    assert passive.scan_text(RU_AGENTLESS, lang="ru") == []


def test_ru_adjective_after_be_not_flagged():
    # «был большой» — ADJF, не PRTS; pymorphy3 отличает
    assert passive.scan_text(RU_ADJ, lang="ru") == []


def test_ru_sya_with_agent():
    res = passive.scan_text(RU_SYA_AGENT, lang="ru")
    assert kinds(res) == ["глагол на -ся + деятель"]
    assert res[0]["fragment"].lower() == "строится"


def test_ru_past_sya_with_agent():
    res = passive.scan_text("Дом строился рабочими.", lang="ru")
    assert kinds(res) == ["глагол на -ся + деятель"]


# --- en: be + причастие ---------------------------------------------------

def test_en_be_participle_with_agent():
    res = passive.scan_text(EN_AGENT, lang="en")
    assert kinds(res) == ["be + причастие"]
    assert res[0]["fragment"].lower() == "was eaten"
    assert res[0]["agent"] is True


def test_en_irregular_participle():
    assert len(passive.scan_text(EN_IRREG, lang="en")) == 1


def test_en_regular_participle():
    assert len(passive.scan_text(EN_REG, lang="en")) == 1


def test_en_progressive_passive():
    # «was being rebuilt» — цепочка из двух be-форм не рвёт правило
    assert len(passive.scan_text(EN_PROG, lang="en")) == 1


def test_en_active_not_flagged():
    assert passive.scan_text(EN_ACTIVE, lang="en") == []


def test_en_adjective_not_flagged():
    assert passive.scan_text(EN_ADJ, lang="en") == []


# --- языковая ось ---------------------------------------------------------

def test_lang_axis_isolates_rules():
    # en-ось не запускает русские правила и наоборот
    assert passive.scan_text(RU_BE, lang="en") == []
    assert passive.scan_text(EN_AGENT, lang="ru") == []


def test_scan_text_tags_lang():
    res = passive.scan_text(RU_BE, lang="ru")
    assert res[0]["lang"] == "ru"


# --- деградация без pymorphy3 --------------------------------------------

def test_degraded_ru_be_participle_by_endings(monkeypatch):
    monkeypatch.setattr(morph, "AVAILABLE", False)
    res = passive.scan_text(RU_BE, lang="ru")
    assert kinds(res) == ["краткое причастие (эвристика)"]


def test_degraded_ru_loses_agentless_rules(monkeypatch):
    # без морфологии: кратких без «быть» нет, -ся нет — честная деградация
    monkeypatch.setattr(morph, "AVAILABLE", False)
    assert passive.scan_text(RU_SHORT, lang="ru") == []
    assert passive.scan_text(RU_SYA_AGENT, lang="ru") == []


def test_degraded_en_unchanged(monkeypatch):
    # en-ось от pymorphy3 не зависит
    monkeypatch.setattr(morph, "AVAILABLE", False)
    assert len(passive.scan_text(EN_AGENT, lang="en")) == 1


# --- словарь в YAML -------------------------------------------------------

def test_en_irregular_dict_is_loaded():
    words = load_set("data/passive_en_participles.yaml")
    assert "eaten" in words and "built" in words and "rebuilt" in words


# --- CLI-контракт main() --------------------------------------------------

def _write(tmp_path, name, text):
    p = tmp_path / name
    p.write_text(text, encoding="utf-8")
    return p


def test_cli_clean_returns_zero(tmp_path, capsys):
    _write(tmp_path, "чисто.md", RU_ACTIVE)
    assert passive.main([str(tmp_path), "--lang", "ru"]) == 0
    assert "ЧИСТО" in capsys.readouterr().out


def test_cli_findings_return_one(tmp_path, capsys):
    _write(tmp_path, "пассив.md", RU_BE)
    assert passive.main([str(tmp_path), "--lang", "ru"]) == 1
    out = capsys.readouterr().out
    assert "Итого кандидатов: 1" in out
    assert "быть + краткое причастие" in out


def test_cli_exit_zero(tmp_path):
    _write(tmp_path, "пассив.md", RU_BE)
    assert passive.main([str(tmp_path), "--lang", "ru", "--exit-zero"]) == 0


def test_cli_missing_path_returns_two():
    assert passive.main(["Z:/нет/такого/пути", "--lang", "ru"]) == 2


def test_cli_json_stdout(tmp_path, capsys):
    _write(tmp_path, "пассив.md", RU_BE)
    rc = passive.main([str(tmp_path), "--lang", "ru", "--json", "-"])
    assert rc == 1
    # при «--json -» человеческий отчёт уходит в stderr, stdout — чистый JSON
    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert payload["total"] == 1
    assert payload["results"]["пассив.md"][0]["kind"] == "быть + краткое причастие"


def test_cli_quiet(tmp_path, capsys):
    _write(tmp_path, "пассив.md", RU_BE)
    assert passive.main([str(tmp_path), "--lang", "ru", "--quiet"]) == 1
    out = capsys.readouterr().out
    assert "Итого кандидатов: 1" in out
    assert "«построен»" not in out  # деталей нет


def test_cli_progress_protocol(tmp_path, capsys):
    _write(tmp_path, "пассив.md", RU_BE)
    passive.main([str(tmp_path), "--lang", "ru"])
    out = capsys.readouterr().out
    assert "PROGRESS:0/1" in out and "PROGRESS:1/1" in out
