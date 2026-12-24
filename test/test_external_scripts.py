# -*- coding: utf-8 -*-
"""Консистентность подключённых внешних скриптов и обёрток wrappers."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import wrappers

EXPECTED = {"emoji_cleaner", "clean_text", "md_replace", "char_search", "refile"}


def test_all_external_scripts_found_and_signed():
    found = wrappers.find_scripts()
    assert set(found) == EXPECTED, found
    for key, path in found.items():
        p = Path(path)
        assert p.is_file(), (key, path)
        assert p.resolve().is_relative_to((ROOT / "external").resolve()), path
        assert wrappers._looks_like_script(key, p), key


def _script_for_cmd(cmd):
    assert Path(cmd[1]).is_file(), cmd
    return Path(cmd[1]).read_text(encoding="utf-8", errors="replace")


def _assert_flags_supported(cmd):
    source = _script_for_cmd(cmd)
    for token in cmd[2:]:
        if token.startswith("--"):
            assert token in source, f"{cmd[1]} не знает флага {token}"


def test_wrapper_commands_match_external_scripts():
    checks = [
        wrappers.cmd_emoji_clean(["a.md"], dry_run=True, backup=True,
                                 invisible=True, ws=True, ai_scan=True),
        wrappers.cmd_emoji_clean(["a.md"], restore=True),
        wrappers.cmd_clean_text("vault", apply=True),
        wrappers.cmd_md_replace("vault", "old", "new", is_regex=True,
                                subdir="sub", include=["a"], exclude=["b"],
                                dry_run=True, no_backup=True),
        wrappers.cmd_md_find_bad("vault", subdir="sub"),
        wrappers.cmd_md_fix_encoding("vault", subdir="sub", dry_run=True,
                                     no_backup=True),
        wrappers.cmd_md_strip_bad("vault", subdir="sub", dry_run=True,
                                  no_backup=True),
        wrappers.cmd_char_search("vault", char="x", fix=True, dry_run=True,
                                 no_backup=True),
        wrappers.cmd_char_fix_word("vault", "bad", "good", dry_run=True,
                                   no_backup=True),
        wrappers.cmd_refile("dir", "pat", "rep", exts=["md"],
                            exclude_dirs=[".git"], dry_run=True),
    ]
    for cmd in checks:
        _assert_flags_supported(cmd)


def test_script_presets_refresh_and_off():
    import gui_config
    old_config = gui_config._config
    try:
        for preset in ("auto", "manual", "off"):
            gui_config._config = {"script_preset": preset}
            assert wrappers.script_preset() == preset
        gui_config._config = {"script_preset": "unknown"}
        assert wrappers.script_preset() == "auto"
    finally:
        gui_config._config = old_config
