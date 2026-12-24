# -*- coding: utf-8 -*-
"""Гигиена служебных скриптов: --help, список шагов гейта, конфиг."""
import hashlib
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable


def _run_tool(args, tmp_path):
    cfg = tmp_path / "sentinel_config.json"
    cfg.write_text('{"theme": "sentinel"}\n', encoding="utf-8")
    before = hashlib.sha256(cfg.read_bytes()).hexdigest()
    env = {**os.environ, "TEXTOOLS_CONFIG": str(cfg),
           "PYTHONIOENCODING": "utf-8:replace"}
    r = subprocess.run([PY, *args], cwd=ROOT, capture_output=True,
                       text=True, encoding="utf-8", errors="replace",
                       timeout=120, env=env)
    after = hashlib.sha256(cfg.read_bytes()).hexdigest()
    return r, before == after


def test_help_is_safe_and_does_not_touch_config(tmp_path):
    for script in ("tools/gui_gate.py", "tools/acceptance_click.py",
                   "tools/probe_click.py", "tools/config_audit.py",
                   "tools/meta_check.py", "tools/log_audit.py",
                   "tools/qa_shots.py"):
        r, unchanged = _run_tool([script, "--help"], tmp_path)
        assert r.returncode == 0, (script, r.returncode, r.stderr)
        assert r.stdout.strip(), script
        assert unchanged, f"{script} изменил TEXTOOLS_CONFIG на --help"


def test_audit_loops_catches_unbounded_loops_and_passes_repo():
    sys.path.insert(0, str(ROOT / "tools"))
    import audit_loops
    bad = "while True:\n    x = 1\n"
    assert audit_loops.scan_source(bad, "bad.py")
    assert audit_loops.scan_source("while True:\n    break\n", "ok.py") == []
    assert audit_loops.scan_source(
        "while True:\n    if x:\n        return 1\n", "ok2.py") == []
    assert audit_loops.scan_source(
        "while True:\n    while x:\n        break\n", "nested.py")
    assert audit_loops.scan_source("while x:\n    pass\n", "empty.py")
    r = subprocess.run([PY, "tools/audit_loops.py"], cwd=ROOT,
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=60)
    assert r.returncode == 0, r.stdout + r.stderr


def test_ruff_project_is_clean():
    """pyflakes-гигиена проекта (ruff, если установлен — requirements-dev)."""
    import importlib.util
    if importlib.util.find_spec("ruff") is None:
        return
    r = subprocess.run([PY, "-m", "ruff", "check", "."], cwd=ROOT,
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=120)
    assert r.returncode == 0, r.stdout + r.stderr


def test_gui_gate_list_and_only_selection():
    r = subprocess.run([PY, "tools/gui_gate.py", "--list"], cwd=ROOT,
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=60)
    assert r.returncode == 0, r.stderr
    assert "pytest test" in r.stdout
    assert "acceptance_click" in r.stdout

    r = subprocess.run([PY, "tools/gui_gate.py", "--fast", "--only",
                        "audit_map", "--list"], cwd=ROOT, capture_output=True,
                       text=True, encoding="utf-8", errors="replace",
                       timeout=60)
    assert r.returncode == 0, r.stderr
    assert "audit_map" in r.stdout
    assert "pytest test" not in r.stdout

    r = subprocess.run([PY, "tools/gui_gate.py", "--fast", "--only",
                        "no-such-step", "--list"], cwd=ROOT, capture_output=True,
                       text=True, encoding="utf-8", errors="replace",
                       timeout=60)
    assert r.returncode == 1
