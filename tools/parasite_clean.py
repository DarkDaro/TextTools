"""Чистка слов-паразитов (30.11).

Словарь — tools/parasites.yaml (ru) / tools/parasites_en.yaml (en),
тот же, что у статистики text_stats; файл читается при каждом
запуске, правки подхватываются без перезапуска.

Философия «паразит — кандидат, не ошибка»:
  • по умолчанию — только ОТЧЁТ (сколько и где);
  • --clean с --dry-run печатает план замен, не трогая файлы;
  • --clean --yes реально чистит (с .bak, как у штампов);
  • --words «очень, как бы» ограничивает чистку выбранными словами —
    слабые кандидаты («даже», «только», «еще») лучше чистить
    выборочно, не по всему словарю.

Механика чистки переиспользует движок phrase_check.clean: словарь
паразитов превращается в карту замен «паразит → удалить» (регистр,
ё=е, .docx и бэкапы — всё как у штампов).
"""
import argparse
import tempfile
from pathlib import Path

import yaml

from core import text_parser as tp
from tools import phrase_check
from tools import text_stats


def load_parasite_map(words=None, lang=None):
    """Карта чистки {паразит: ""} из словаря паразитов; words —
    фильтр «только эти» (регистр не важен, ё=е)."""
    items = text_stats.load_parasites(lang)
    if words:
        sel = {tp.norm_yo(w.strip().lower()) for w in words
               if w.strip()}
        items = [p for p in items if tp.norm_yo(p.lower()) in sel]
    return {p: "" for p in items}


def report(input_path, words=None, lang=None, file_limit=None):
    """Отчёт по файлам: {паразит: (счёт, на 1000 слов)}. Файлы не
    изменяются."""
    items = text_stats.load_parasites(lang)
    if words:
        sel = {tp.norm_yo(w.strip().lower()) for w in words
               if w.strip()}
        items = [p for p in items if tp.norm_yo(p.lower()) in sel]
    if not items:
        print("Словарь паразитов пуст — нечего искать.")
        return 1
    files = list(phrase_check.iter_text_files(
        input_path, limit=file_limit, exts=tp.ANALYSIS_EXTS))
    if not files:
        print(f"Текстов не найдено: {input_path}")
        return 1
    total = {}
    for f in files:
        try:
            content = phrase_check.read_any_text(f)
        except Exception:
            continue
        if not content:
            continue
        n_words = len(text_stats.WORD_RE.findall(content))
        counts = text_stats._count_parasites(content, n_words, items)
        if not counts:
            continue
        print(f"\n== {f}")
        for p, (c, per1000) in sorted(counts.items(),
                                      key=lambda kv: -kv[1][0]):
            print(f"   {p}: {c} ({per1000} на 1000 слов)")
        for p, (c, _p1000) in counts.items():
            tc, _tp1000 = total.get(p, (0, 0.0))
            total[p] = (tc + c, 0.0)
    if not total:
        print("Паразитов не найдено.")
        return 0
    grand = sum(c for c, _ in total.values())
    print(f"\nИТОГО: {grand} вхождений, {len(total)} разных паразитов.")
    print(f"Файлов: {len(files)}.")
    top = sorted(total.items(), key=lambda kv: -kv[1][0])[:10]
    print("Топ-10: " + ", ".join(f"{p} ({c})" for p, (c, _) in top))
    return 0


def clean(input_path, words=None, lang=None, dry_run=True, yes=False,
          no_backup=False, file_limit=None):
    """Чистка через движок штампов: карта «паразит → удалить»."""
    mapping = load_parasite_map(words, lang)
    if not mapping:
        print("Карта чистки пуста — проверьте словарь паразитов.")
        return 1
    fd, tmp_name = tempfile.mkstemp(prefix="parasites_map_",
                                    suffix=".yaml")
    with open(fd, "w", encoding="utf-8") as fh:
        yaml.safe_dump(mapping, fh, allow_unicode=True,
                       sort_keys=False, width=100)
    try:
        return phrase_check.clean(input_path, clean_map_path=tmp_name,
                                  limit=file_limit, dry_run=dry_run,
                                  yes=yes, no_backup=no_backup,
                                  builtin_map=False)
    finally:
        Path(tmp_name).unlink(missing_ok=True)


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Чистка слов-паразитов (словарь tools/parasites.yaml)")
    ap.add_argument("--input", required=True,
                    help="папка или файл (.md/.txt/.html/.docx)")
    ap.add_argument("--words",
                    help="чистить только эти слова/фразы через запятую")
    ap.add_argument("--lang", choices=["ru", "en"], default=None,
                    help="словарь языка (по умолчанию — из настроек)")
    ap.add_argument("--clean", action="store_true",
                    help="режим чистки (по умолчанию — отчёт)")
    ap.add_argument("--dry-run", action="store_true",
                    help="план замен без правки файлов")
    ap.add_argument("--yes", action="store_true",
                    help="реальная правка файлов (с .bak)")
    ap.add_argument("--no-backup", action="store_true",
                    help="не создавать .bak")
    ap.add_argument("--limit", type=int, default=None,
                    help="обработать не больше N файлов")
    args = ap.parse_args(argv)
    words = args.words.split(",") if args.words else None
    if args.clean:
        return clean(args.input, words=words, lang=args.lang,
                     dry_run=args.dry_run, yes=args.yes,
                     no_backup=args.no_backup, file_limit=args.limit)
    return report(args.input, words=words, lang=args.lang,
                  file_limit=args.limit)


if __name__ == "__main__":
    import sys
    sys.exit(main())
