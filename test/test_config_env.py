# -*- coding: utf-8 -*-
"""TEXTOOLS_CONFIG и reload() — изоляция конфига без потери кэша."""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import gui_config


def test_env_config_file_in_subprocess(tmp_path):
    cfg = tmp_path / "custom.json"
    cfg.write_text(json.dumps({"theme": "light"}), encoding="utf-8")
    env = {**os.environ, "TEXTOOLS_CONFIG": str(cfg),
           "PYTHONIOENCODING": "utf-8:replace"}
    code = (
        "import sys; sys.path.insert(0, r'%s'); import gui_config; "
        "print(gui_config.CONFIG_FILE); print(gui_config.CFG.get('theme'))"
        % ROOT
    )
    r = subprocess.run([sys.executable, "-c", code], capture_output=True,
                       text=True, encoding="utf-8", errors="replace",
                       env=env, timeout=60)
    assert r.returncode == 0, r.stderr
    lines = r.stdout.strip().splitlines()
    assert Path(lines[0]).resolve() == cfg.resolve()
    assert lines[1] == "light"


def test_reload_reads_file_and_keeps_other_keys(tmp_path):
    old_file = gui_config.CONFIG_FILE
    old_config = gui_config._config
    try:
        cfg = tmp_path / "gui_config.json"
        cfg.write_text(json.dumps({"theme": "dark", "toast_ms": 100}),
                       encoding="utf-8")
        gui_config.CONFIG_FILE = cfg
        gui_config.reload()
        assert gui_config.CFG.get("theme") == "dark"
        cfg.write_text(json.dumps({"theme": "light", "toast_ms": 200}),
                       encoding="utf-8")
        gui_config.reload()
        assert gui_config.CFG.get("theme") == "light"
        gui_config.CFG.set("toast_ms", 300)
        data = json.loads(cfg.read_text(encoding="utf-8"))
        assert data == {"theme": "light", "toast_ms": 300}
    finally:
        gui_config.CONFIG_FILE = old_file
        gui_config._config = old_config
