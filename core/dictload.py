"""Загрузка словарей из YAML (30.11: вынос словарей из py-файлов).

Все словники утилиты живут в YAML рядом с кодом (tools/*.yaml,
data/*.yaml) — их можно открыть, дописать и закоммитить без правки
питона. Файл отсутствует, битый или не той структуры — ПРЕДУПРЕЖДЕНИЕ
и пустой результат (не падаем; целостность файлов проверяет
tools/app_check.py). Ничего не кэшируем: файлы маленькие, а правка
словаря на ходу должна подхватываться без перезапуска.

Использование:
    from core import dictload
    PARASITES = dictload.load_list("tools/parasites.yaml")
    STOPLIST = dictload.load_set("data/stopwords_ru.yaml")
    CLEAN_MAP = dictload.load_mapping("tools/phrases_clean_builtin.yaml")
"""
from pathlib import Path


def _root():
    return Path(__file__).resolve().parent.parent


def _read_yaml(rel):
    """(path, данные) или (path, None) с предупреждением."""
    path = _root() / rel
    if not path.exists():
        print(f"ПРЕДУПРЕЖДЕНИЕ: словарь {rel} не найден — "
              f"работаю с пустым списком.")
        return path, None
    try:
        import yaml
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"ПРЕДУПРЕЖДЕНИЕ: словарь {rel} не прочитан ({e}) — "
              f"работаю с пустым списком.")
        return path, None
    return path, data


def _warn_shape(rel):
    print(f"ПРЕДУПРЕЖДЕНИЕ: {rel}: неверная структура словаря — "
          f"работаю с пустым списком.")


def load_list(rel):
    """YAML-список строк; битый/чужой формат — пустой список."""
    path, data = _read_yaml(rel)
    if data is None:
        return []
    if isinstance(data, list) and all(
            isinstance(x, str) and x.strip() for x in data):
        return [x for x in data if x.strip()]
    _warn_shape(rel)
    return []


def load_set(rel):
    """YAML-список строк как множество (регистр сохраняется)."""
    return set(load_list(rel))


def load_mapping(rel):
    """YAML-словарь «строка: строка|список строк»; битый — пустой."""
    path, data = _read_yaml(rel)
    if data is None:
        return {}
    if not isinstance(data, dict):
        _warn_shape(rel)
        return {}
    out = {}
    for k, v in data.items():
        if not isinstance(k, str):
            continue
        if isinstance(v, str):
            out[k] = v
        elif (isinstance(v, list)
              and all(isinstance(x, str) for x in v)):
            out[k] = list(v)
        # прочие значения (числа и пр.) пропускаем молча: словарь
        # словников — строки и списки строк
    return out
