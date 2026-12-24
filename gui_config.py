"""Обёртка конфига для виджетов (get/set с автосохранением)."""
import sys
from contextlib import contextmanager
from pathlib import Path
import json
import os

def _resolve_config_file():
    """Путь конфига: TEXTOOLS_CONFIG → рядом с exe/проектом.

    26.10: exe (PyInstaller one-file): конфиг рядом с exe, не во
    временном _MEIPASS — иначе настройки молча теряются при перезапусках.
    24.12: TEXTOOLS_CONFIG изолирует прогоны/тесты во временный файл.
    """
    env = os.environ.get("TEXTOOLS_CONFIG", "").strip()
    if env:
        return Path(env).expanduser()
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent / "gui_config.json"
    return Path(__file__).parent / "gui_config.json"


CONFIG_FILE = _resolve_config_file()

# 04.11: подписчик на сбой записи конфига — GUI показывает предупреждение;
# без подписчика ошибка печатается в stderr
on_error = None

_config = None


def _load():
    global _config
    if _config is None:
        if CONFIG_FILE.exists():
            try:
                _config = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
            except Exception:
                _config = {}
        else:
            _config = {}
    return _config


def reset():
    """20.10: очистить конфиг в памяти (файл уже удалён снаружи) — иначе
    самое следующее Cfg.set молча восстановит старые настройки."""
    global _config
    _config = {}


def reload():
    """24.12: перечитать конфиг с диска (после внешнего восстановления
    или подмены CONFIG_FILE). В отличие от reset() не оставляет пустой
    кэш, который затёр бы файл при первом Cfg.set."""
    global _config
    _config = None
    return _load()


@contextmanager
def config_snapshot():
    """24.12: байтовый снапшот CONFIG_FILE на время живого прогона.
    Возвращает файл байт-в-байт (или удаляет созданный) и перечитывает
    кэш через reload() — один страж для служебных скриптов."""
    path = CONFIG_FILE
    data = path.read_bytes() if path.exists() else None
    try:
        yield path
    finally:
        if data is not None:
            path.write_bytes(data)
        elif path.exists():
            path.unlink()
        reload()


def save():
    """04.11: атомарная запись текущего конфига в файл. Ctrl+S и
    «Сохранить сейчас» раньше писали файл напрямую, без tmp+replace —
    сбой посреди записи оставлял битый JSON. Ошибки не глотаются:
    вызывающий логирует их сам."""
    cfg = _load()
    tmp = Path(str(CONFIG_FILE) + ".tmp")
    tmp.write_text(
        json.dumps(cfg, ensure_ascii=False, indent=2),
        encoding="utf-8")
    os.replace(tmp, CONFIG_FILE)


class Cfg:
    """Доступ к конфигу: get/set, автосохранение при каждом set."""

    def __init__(self):
        self.home = Path.home()

    def get(self, key, default=""):
        # 18.09: default_vault подставляется в пустые vault-поля
        v = _load().get(key, default)
        if not v and key.endswith("_input") and key != "default_vault":
            v = _load().get("default_vault", "")
        return v

    def set(self, key, value):
        cfg = _load()
        cfg[key] = value
        try:
            # 20.10: атомарная запись — сбой посреди не оставит битый JSON
            tmp = Path(str(CONFIG_FILE) + ".tmp")
            tmp.write_text(
                json.dumps(cfg, ensure_ascii=False, indent=2),
                encoding="utf-8")
            os.replace(tmp, CONFIG_FILE)
        except Exception as exc:
            try:
                Path(str(CONFIG_FILE) + ".tmp").unlink(missing_ok=True)
            except Exception:
                pass
            if on_error is not None:
                try:
                    on_error(exc)
                except Exception:
                    pass
            else:
                print(f"Не удалось сохранить конфиг: {exc}",
                      file=sys.stderr)


CFG = Cfg()
