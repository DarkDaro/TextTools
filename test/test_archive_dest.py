# -*- coding: utf-8 -*-
"""
Юнит-тесты TD-14: изоляция хранилища backup_archive (--dest) и
ловушка №9 AUDIT_METHOD — copy2 наследует mtime, поэтому «свежий»
бэкап временной копии может считаться старым и уноситься в настоящее
хранилище репо.

Запуск: python -m pytest test/test_archive_dest.py
"""
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

from tools import backup_archive  # noqa: E402

OLD = time.time() - 40 * 86400  # как у файла полигона: 40 дней


def _mk_vault(tmp_path):
    """Полигон-копия: текст с 40-дневным mtime и его .bak (как после
    copy2-чистки — бэкап унаследовал возраст оригинала)."""
    vault = tmp_path / "vault"
    vault.mkdir()
    f = vault / "глава.md"
    f.write_text("текст", encoding="utf-8")
    bak = vault / "глава.md.bak"
    bak.write_text("старый текст", encoding="utf-8")
    for p in (f, bak):
        os.utime(p, (OLD, OLD))
    return vault, bak


def test_collect_old_sees_copied_mtime(tmp_path):
    """Бэкап с унаследованным старым mtime попадает в список «старых» —
    ровно то, из-за чего смоук мусорил в archive/backups."""
    vault, bak = _mk_vault(tmp_path)
    old = dict(backup_archive.collect_old(vault, days=30))
    assert bak in old, "copy2-наследие mtime не распознано"


def test_dest_redirects_storage(tmp_path):
    """--dest: перенос идёт в заданное хранилище, а не в archive/backups
    репо; структура источника сохраняется; ничего не удалено."""
    vault, bak = _mk_vault(tmp_path)
    dest = tmp_path / "other_archive"
    rc = backup_archive.run(vault, days=30, move=True, dest=str(dest))
    assert rc == 0
    moved = dest / "vault" / "глава.md.bak"
    assert moved.is_file(), "бэкап не дошёл в --dest хранилище"
    assert moved.read_text(encoding="utf-8") == "старый текст"
    assert not bak.exists(), "бэкап не перенесён (остался на месте)"
    # настоящее хранилище репо не тронуто
    repo_arch = HERE / "archive" / "backups"
    if repo_arch.is_dir():
        assert not [p for p in repo_arch.rglob("глава.md.bak")]


def test_default_storage_is_repo_archive(tmp_path, monkeypatch):
    """Без --dest хранилище по умолчанию — archive/backups репо
    (поведение для пользователя не изменилось)."""
    assert backup_archive.ARCHIVE_ROOT == HERE / "archive" / "backups"
    # сам перенос без --dest не гоняем — не пишем в реальное хранилище;
    # проверяем только обзорный режим
    vault, _ = _mk_vault(tmp_path)
    rc = backup_archive.run(vault, days=30, move=False)
    assert rc == 0


def test_main_passthrough_dest(tmp_path):
    """main() пробрасывает --dest в run (стык CLI ↔ движок)."""
    vault, bak = _mk_vault(tmp_path)
    dest = tmp_path / "cli_archive"
    rc = backup_archive.main(["--input", str(vault), "--days", "30",
                              "--move", "--dest", str(dest)])
    assert rc == 0
    assert (dest / "vault" / "глава.md.bak").is_file()
