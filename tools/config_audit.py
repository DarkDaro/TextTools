# -*- coding: utf-8 -*-
"""config_audit — сверка настроек GUI с gui_config.example.json.

Что делает (30.11, после дрейфа: 95 из 135 ключей полей не были
описаны в справочнике — пользователь не знал, что конфиг можно
настраивать руками заранее):

  1) поднимает живое окно приложения (нужен дисплей, в песочнице:
     DISPLAY=:77 Xvfb :77 -screen 0 1280x900x24 &);
  2) обходит дерево виджетов и собирает ключи всех полей
     (PathField / EntryField / CheckField);
  3) сравнивает с gui_config.example.json: каждый ключ поля должен
     быть описан, устаревших ключей быть не должно;
  4) печатает отчёт; код выхода 1 при расхождении.

Полный прогон настроек (кликабельность, автосохранение, валидаторы)
— test_settings.py; этот скрипт только про справочник ключей.

Запуск:  DISPLAY=:77 python3 tools/config_audit.py
Выход:   0 — синхронно; 1 — дрейф (печатает списки).
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

# ключи без поля интерфейса: переключатели тем/языков/пресета,
# состояние таймера «Помодоро», шрифт журнала
RUNTIME_KEYS = {"theme", "text_lang", "ui_lang", "script_preset",
                "pomo.stats", "ui.log_font",
                # 18.12: состояние окна/история путей — тоже не поля
                "gui.path_history", "ui.geometry", "ui.last_tab"}


def collect_field_keys(app):
    """Ключи всех полей живого окна: {ключ: класс поля}."""
    from widgets_ctk import PathField, EntryField, CheckField

    def _walk(w):
        yield w
        for c in w.winfo_children():
            yield from _walk(c)

    seen = {}
    for w in _walk(app):
        if isinstance(w, (PathField, EntryField, CheckField)):
            seen.setdefault(w.key, type(w).__name__)
    return seen


def main():
    if "--help" in sys.argv[1:] or "-h" in sys.argv[1:]:
        print(__doc__)
        return 0
    from importlib.machinery import SourceFileLoader
    import importlib.util
    import gui_config
    loader = SourceFileLoader("gui_ctk", str(HERE / "gui_ctk.pyw"))
    spec = importlib.util.spec_from_loader("gui_ctk", loader)
    gui_ctk = importlib.util.module_from_spec(spec)
    sys.modules["gui_ctk"] = gui_ctk
    loader.exec_module(gui_ctk)

    # 18.12: конфиг пользователя не должен меняться от аудита
    cfg_file = gui_config.CONFIG_FILE
    cfg_bytes = cfg_file.read_bytes() if cfg_file.exists() else None
    app = gui_ctk.App()
    try:
        app.update()
        for tab in app._tabs.values():
            app._goto_tab(getattr(tab, "LABEL", ""))
            app.update()
        fields = collect_field_keys(app)
    finally:
        try:
            app.destroy()
        finally:
            if cfg_bytes is not None:
                cfg_file.write_bytes(cfg_bytes)
            else:
                cfg_file.unlink(missing_ok=True)
            # не reset(): он оставил бы пустой кэш и затёр файл
            gui_config._config = None

    example_path = HERE / "gui_config.example.json"
    example = json.loads(example_path.read_text(encoding="utf-8"))
    ex_keys = {k for k in example if not k.startswith("_")}

    undocumented = sorted(k for k in fields if k not in ex_keys)
    stale = sorted(k for k in ex_keys
                   if k not in fields and k not in RUNTIME_KEYS)

    print(f"ключей полей: {len(fields)}; в справочнике: {len(ex_keys)}")
    if undocumented:
        print(f"НЕТ В СПРАВОЧНИКЕ ({len(undocumented)}):")
        for k in undocumented:
            print(f"  {k} ({fields[k]})")
    if stale:
        print(f"УСТАРЕВШИЕ В СПРАВОЧНИКЕ ({len(stale)}):")
        for k in stale:
            print(f"  {k}")
    if not undocumented and not stale:
        print("СПРАВОЧНИК СИНХРОНЕН: каждый ключ поля описан, "
              "устаревших нет")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
