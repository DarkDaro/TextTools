"""
textools — единый CLI текстовых инструментов.

Команды:
  registry-builder   найти имена-кандидаты в текстах
  consistency        проверить имена по реестру (старые/опасные/опечатки)
  forms              недостающие падежные формы реестра (pymorphy3)
  merge-registry     добавить кандидатов в реестр персонажей
  matrix             матрица «персонаж × файл»
  moc                MOC-заметки персонажей для Obsidian
  orphan-finder      заметки без входящих и исходящих ссылок
  broken-links       вики-ссылки на несуществующие заметки
  merge-finder       дубликаты по содержимому и по именам файлов
  integrity          целостность .md: пустые, битый UTF-8, frontmatter, заголовки
  obsidian-check     валидатор метафайлов Obsidian: таблицы, заголовки, теги, ссылки
  cjk                иероглифы (CJK), мойбейк и порча кодировки (только чтение)
  utf8               проверка/приведение текстов к UTF-8
  typography         типографика: «ёлочки», тире, пунктуация, вычитка --check
  cast               список персонажей без повторов в текстовый лог
  name-check         проверка придуманного имени/названия на занятость
  copy-doctor        поиск старых копий TextTools и ярлыков к ним
  doctor             целостность приложения: файлы, зависимости, скрипты, версии (--gui — живая проверка окна; --fix — докачать недостающие файлы)
  update             обновление с GitHub: --check (по умолчанию) / --apply
  meta-check         целостность метафайлов: README, GUIDE, карта, TECH_DEBT
  smoke              смоук всех подкоманд на полигоне (read-only + копия)
  style-report       стилистика: повторы слов рядом, длинные предложения
  stats              статистика текстов (объём, диалоги, паразиты)
  whitespace         чистка пробелов и пустых строк
  separators         чистка мусорных разделителей (///// **** =====)
  phrase-check       поиск и чистка фраз-штампов (--clean из консоли)
  parasites          слова-паразиты: отчёт и чистка (--clean, словарь YAML)
  yo                 ё/е-аудит: словарные пары, омографы, имена из реестра
  export-docx        глава .md → Word .docx (для беты и редакторов)
  check-all          профиль «проверить всё»: 6 проверок одним прогоном
  antiresolve        АНТИРЕШИМОСТЬ: поиск/зачистка лексики и пафоса романа
  echo               эхо-фразы: повторы конструкций между главами
  emoji-icons        эмодзи-иконки → SVG в HTML
  restore            обзор/восстановление из бэкапов
  archive-backups    архивация старых бэкапов
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import argparse

# 24.10: версия проекта — единый источник для CLI, GUI и pyproject.toml
# 07.11: 1.6.0 — doctor — самопроверка целостности приложения (файлы,
# зависимости, внешние скрипты, версии)
# 07.11: 1.3.1 — кнопки-открыватели подменю выделены синим со стрелкой «▸»
# (витрина ё/е, журнал, папки, README), кнопка истории «▾» тоже синяя
# 07.11: 1.2.0 — типографика издательской нормы (пунктуация, диапазоны,
# вычитка --check) и карточка «Типографика» на вкладке «Писателям».
# 05.11: 1.1.0 — шесть команд из BACKLOG (yo, check-all --out/--plan,
# stats --history, export-docx, echo)
# 21.11: 1.9.1 — meta-check и smoke — повышение временных
# скриптов до инструментов, кнопки на «Настройках», TD-04
# закрыт, CHANGELOG развязан на архив.
# 21.11: 1.9.0 — tools/updater.py + CLI update: обновление с GitHub
# (git fetch/merge, запасной zip), кнопки «Обновление и целостность»
# на «Настройках», шаг doctor в update.bat v5; core/fuse.py —
# предохранители от зависаний (лимит МБ, бюджет времени, stop.flag)
# 30.11: 1.10.0 — make_shortcuts.bat (ярлыки одним кликом), тосты
# для молчащих кнопок «Настроек», README перелинкован (манифест —
# в docs/PHILOSOPHY.md), BOM в ps1 и chcp 65001 в лаунчере
# 04.12: 1.12.0 — проверка пассивного залога ru/en (заход №1 ROADMAP)
__version__ = "1.12.0"


def main():
    ap = argparse.ArgumentParser(description="textools: инструменты для текста")
    ap.add_argument("--version", action="version",
                    version=f"textools {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p1 = sub.add_parser("registry-builder",
                        help="найти имена-кандидаты в текстах")
    p1.add_argument("--input", required=True)
    p1.add_argument("--out")
    p1.add_argument("--registry")
    p1.add_argument("--min-count", type=int, default=2)
    p1.add_argument("--limit", type=int)
    p1.add_argument("--verbose", action="store_true")
    # 18.11: язык текстов (docs/LOC_PLAN.md), по умолчанию — из настроек
    p1.add_argument("--lang", choices=["ru", "en"], help="язык текстов")

    p2 = sub.add_parser("consistency",
                        help="проверка имён по реестру")
    p2.add_argument("--input", required=True)
    p2.add_argument("--registry", required=True)
    p2.add_argument("--limit", type=int)
    p2.add_argument("--verbose", action="store_true")
    p2.add_argument("--out")

    # 01.10: новые инструменты
    p3 = sub.add_parser("forms",
                        help="недостающие падежные формы реестра (pymorphy3)")
    p3.add_argument("--registry", required=True)
    p3.add_argument("--fill", action="store_true",
                    help="дописать формы в реестр (с .bak)")
    p3.add_argument("--out")

    p4 = sub.add_parser("utf8", help="проверка/приведение текстов к UTF-8")
    p4.add_argument("--input", required=True)
    p4.add_argument("--fix", action="store_true")
    p4.add_argument("--limit", type=int)
    p4.add_argument("--json", dest="json_out",
                    help="сохранить отчёт в JSON («-» — в stdout)")

    p5 = sub.add_parser("matrix", help="матрица «персонаж × файл»")
    p5.add_argument("--input", required=True)
    p5.add_argument("--registry", required=True)
    p5.add_argument("--limit", type=int)
    p5.add_argument("--verbose", action="store_true")
    p5.add_argument("--out")

    p6 = sub.add_parser("merge-registry",
                        help="добавить кандидатов в реестр персонажей")
    p6.add_argument("--candidates", required=True)
    p6.add_argument("--registry", required=True)
    p6.add_argument("--names", help="только эти имена (через запятую)")
    p6.add_argument("--add", action="store_true", help="реально дописать (с .bak)")
    # 04.11: инструмент отчёт поддерживал, а оркестратор флаг не проводил
    p6.add_argument("--out", help="отчёт в .md")

    p7 = sub.add_parser("restore", help="обзор/восстановление из бэкапов")
    p7.add_argument("--input", required=True)
    p7.add_argument("--restore", action="store_true")
    p7.add_argument("--file", help="только этот файл (по имени)")

    p8 = sub.add_parser("stats", help="статистика текстов (объём, диалоги, паразиты)")
    p8.add_argument("--input", help="папка или файл (не нужен с --history)")
    p8.add_argument("--limit", type=int)
    p8.add_argument("--out")
    p8.add_argument("--csv", action="store_true",
                    help="дописать строку в reports/stats_log.csv (дневник объёма)")
    # 05.11 (BACKLOG №3): динамика объёма из уже копящегося дневника
    p8.add_argument("--history", action="store_true",
                    help="динамика объёма: слова по датам, дельты, темп")
    # 18.11: язык текстов (docs/LOC_PLAN.md)
    p8.add_argument("--lang", choices=["ru", "en"], help="язык текстов")

    p9 = sub.add_parser("archive-backups",
                        help="архивация старых бэкапов (перенос в archive/backups)")
    p9.add_argument("--input", required=True)
    p9.add_argument("--days", type=int, default=30)
    p9.add_argument("--move", action="store_true")
    p9.add_argument("--dest", help="хранилище вместо archive/backups")

    p10 = sub.add_parser("moc", help="MOC-заметки персонажей для Obsidian")
    p10.add_argument("--input", required=True)
    p10.add_argument("--registry", required=True)
    p10.add_argument("--out-dir", required=True)
    p10.add_argument("--limit", type=int)
    p10.add_argument("--apply", action="store_true")
    p10.add_argument("--update", action="store_true")

    for name, desc in (("orphan-finder", "заметки без входящих и исходящих ссылок"),
                       ("broken-links", "вики- и markdown-ссылки на несуществующие заметки"),
                       ("merge-finder", "дубликаты по содержимому и по именам"),
                       ("integrity", "целостность .md: пустые, битый UTF-8, frontmatter, заголовки")):
        p = sub.add_parser(name, help=desc)
        p.add_argument("--input", required=True)
        p.add_argument("--limit", type=int)
        p.add_argument("--verbose", action="store_true")
        p.add_argument("--out")
        p.add_argument("--json", dest="json_out",
                       help="сохранить отчёт в JSON («-» — в stdout)")
        # 21.11: предохранители от зависаний (core/fuse.py)
        p.add_argument("--max-mb", type=float,
                       help="пропускать файлы крупнее N МБ (0 — выключить)")
        p.add_argument("--max-min", type=float,
                       help="остановиться через N минут обхода (0 — выключить)")

    p_int = sub.add_parser("obsidian-check",
                           help="валидатор метафайлов Obsidian: таблицы, заголовки, теги, frontmatter")
    p_int.add_argument("--input", required=True)
    p_int.add_argument("--limit", type=int)
    p_int.add_argument("--fix", action="store_true", help="править однозначное (с .bak)")
    p_int.add_argument("--no-bak", action="store_true",
                       help="не делать .bak (для папок под git)")
    p_int.add_argument("--exit-zero", action="store_true",
                       help="код 0, даже если найдены ERROR (для GUI)")
    p_int.add_argument("--verbose", action="store_true")
    p_int.add_argument("--out")
    p_int.add_argument("--json", dest="json_out",
                       help="сохранить отчёт в JSON («-» — в stdout)")

    # 21.11: find_cjk в core/ — поиск иероглифов и мойбейка
    p_cjk = sub.add_parser("cjk",
                           help="иероглифы (CJK), мойбейк и порча кодировки (только чтение)")
    p_cjk.add_argument("--input", required=True, help="папка или файл")
    p_cjk.add_argument("--ext", default="",
                       help="расширения через запятую, например .md,.txt")
    p_cjk.add_argument("--json", dest="json_out", default="",
                       help="сохранить полный отчёт в JSON («-» — в stdout)")
    p_cjk.add_argument("--quiet", action="store_true", help="только итог, без деталей")
    # 04.11: код 1 у cjk — штатные находки; флаг для скриптов и GUI
    p_cjk.add_argument("--exit-zero", action="store_true",
                       help="код 0, даже если найдены иероглифы")

    p11 = sub.add_parser("typography",
                         help="типографика: «ёлочки», тире, пунктуация (с .bak); "
                              "--check — вычитка")
    p11.add_argument("--input", required=True)
    p11.add_argument("--fix", action="store_true",
                     help="реально править (по умолчанию dry-run)")
    p11.add_argument("--nbsp", action="store_true",
                     help="неразрывные пробелы: предлоги, инициалы, «т. д.», число")
    p11.add_argument("--check", action="store_true",
                     help="вычитка: только список проблемных мест, файлы не правятся")
    p11.add_argument("--out")

    p12 = sub.add_parser("style-report",
                         help="стилистика: повторы слов рядом, длинные предложения")
    p12.add_argument("--input", required=True)
    p12.add_argument("--registry", help="реестр персонажей (исключить их формы)")
    p12.add_argument("--window", type=int, default=5,
                     help="окно повтора в словах (по умолчанию 5)")
    p12.add_argument("--long", type=int, default=25,
                     help="порог длинного предложения в словах (по умолчанию 25)")
    p12.add_argument("--limit", type=int)
    p12.add_argument("--out")
    # 18.11: язык текстов (docs/LOC_PLAN.md)
    p12.add_argument("--lang", choices=["ru", "en"], help="язык текстов")

    p13 = sub.add_parser("emoji-icons",
                         help="эмодзи-иконки → SVG в HTML (с .bak)")
    p13.add_argument("--input", required=True)
    p13.add_argument("--fix", action="store_true",
                     help="заменить (по умолчанию только отчёт)")
    p13.add_argument("--ext", default="html,htm",
                     help="расширения через запятую (по умолчанию html,htm)")
    p13.add_argument("--no-bak", action="store_true",
                     help="не делать .bak-копию (для папок под git)")
    p13.add_argument("--no-markers", action="store_true",
                     help="не переводить служебные textContent-присвоения "
                          "без эмодзи на innerHTML")
    p13.add_argument("--map", dest="map_file",
                     help="JSON со своими заменами: {\"эмодзи\": HTML}")
    p13.add_argument("--limit", type=int)
    p13.add_argument("--out")

    p14 = sub.add_parser("whitespace",
                         help="чистка пробелов и пустых строк (с .bak)")
    p14.add_argument("--input", required=True)
    p14.add_argument("--fix", action="store_true",
                     help="реально править (по умолчанию dry-run)")
    p14.add_argument("--keep-breaks", action="store_true",
                     help="сохранять markdown-переносы (2 пробела в конце строки)")
    p14.add_argument("--out")

    p15 = sub.add_parser("separators",
                         help="чистка мусорных разделителей (с .bak)")
    p15.add_argument("--input", required=True)
    p15.add_argument("--fix", action="store_true",
                     help="реально править (по умолчанию dry-run)")
    p15.add_argument("--symbols",
                     help="символы-разделители (по умолчанию «*/=~-_+%%&@•·—–§»)")
    p15.add_argument("--min-run", type=int, default=3,
                     help="минимальная серия символов (по умолчанию 3)")
    p15.add_argument("--max-blank", type=int, default=1,
                     help="пустых строк на месте разделителя (по умолчанию 1)")
    p15.add_argument("--out")

    p16 = sub.add_parser("phrase-check",
                         help="поиск и чистка фраз-штампов ИИ (с .bak)")
    p16.add_argument("--input", help="папка или файл")
    p16.add_argument("--out", help="отчёт в .md (или «-» — в stdout)")
    p16.add_argument("--custom", help="свой YAML-словарь фраз (список строк)")
    p16.add_argument("--phrase", action="append", default=[],
                     help="своя фраза для поиска (можно несколько раз)")
    p16.add_argument("--limit", type=int)
    p16.add_argument("--add", help="добавить фразу в словарь и выйти")
    p16.add_argument("--clean", action="store_true",
                     help="очистка штампов по словарю замен (с бэкапами)")
    p16.add_argument("--review", action="store_true",
                     help="витрина: каждое вхождение с контекстом")
    p16.add_argument("--clean-map", help="свой YAML-словарь (фраза: замена)")
    p16.add_argument("--dry-run", action="store_true",
                     help="очистка: только показать план")
    p16.add_argument("--yes", action="store_true",
                     help="реальная чистка (без неё — только план)")
    p16.add_argument("--no-backup", action="store_true",
                     help="не делать бэкапы при чистке")
    p16.add_argument("--json", dest="json_out",
                     help="отчёт поиска в JSON («-» — в stdout)")

    # 30.11: чистка слов-паразитов — словарь tools/parasites.yaml
    p_par = sub.add_parser("parasites",
                           help="слова-паразиты: отчёт и чистка (--clean)")
    p_par.add_argument("--input", required=True,
                       help="папка или файл .md/.txt/.html/.docx")
    p_par.add_argument("--words",
                       help="только эти слова/фразы (через запятую)")
    p_par.add_argument("--lang", choices=["ru", "en"],
                       help="словарь языка (по умолчанию — из настроек)")
    p_par.add_argument("--clean", action="store_true",
                       help="режим чистки (по умолчанию — отчёт)")
    p_par.add_argument("--dry-run", action="store_true",
                       help="чистка: только показать план замен")
    p_par.add_argument("--yes", action="store_true",
                       help="реальная правка файлов (с .bak)")
    p_par.add_argument("--no-backup", action="store_true",
                       help="не делать бэкапы при чистке")
    p_par.add_argument("--limit", type=int,
                       help="обработать не больше N файлов")

    # 05.11: ё/е-аудит был в GUI и прямым вызовом tools/yo_audit.py,
    # а в textools.py подкоманды не было — по --help команду не найти
    p_yo = sub.add_parser("yo", help="ё/е-аудит: словарные пары, "
                                     "омографы, имена из реестра")
    p_yo.add_argument("--input", required=True,
                      help="папка или файл .md/.txt/.docx")
    p_yo.add_argument("--registry", help="реестр персонажей (yaml)")
    p_yo.add_argument("--dict", dest="dict_", help="свой словарь пар (yaml)")
    p_yo.add_argument("--review", action="store_true",
                      help="печатать каждое вхождение (YO-строки)")
    p_yo.add_argument("--limit", type=int)
    p_yo.add_argument("--out", help="отчёт в .md")

    # 04.12: кандидаты пассивного залога ru/en (заход №1 ROADMAP) —
    # подсветка кандидатов, не ошибка; движок core/passive.py
    p_pas = sub.add_parser("passive",
                           help="кандидаты пассивного залога ru/en "
                                "(подсветка, решение за автором)")
    p_pas.add_argument("--input", required=True,
                       help="папка или файл .md/.txt/.html/.docx")
    p_pas.add_argument("--lang", choices=["ru", "en"],
                       help="язык текстов (по умолчанию — из настроек)")
    p_pas.add_argument("--limit", type=int,
                       help="обработать не больше N файлов")
    p_pas.add_argument("--json", dest="json_out",
                       help="отчёт в JSON («-» — в stdout)")
    p_pas.add_argument("--quiet", action="store_true",
                       help="только итог, без деталей")
    p_pas.add_argument("--exit-zero", action="store_true",
                       help="код 0 даже при находках (для скриптов)")

    # 05.11 (BACKLOG №4): экспорт главы Obsidian в Word для беты
    p_exp = sub.add_parser("export-docx",
                           help="глава .md → Word .docx (для беты)")
    p_exp.add_argument("--input", required=True, help=".md файл или папка")
    p_exp.add_argument("--out", required=True,
                       help=".docx файл или папка результата")
    p_exp.add_argument("--force", action="store_true",
                       help="перезаписывать существующие .docx")
    p_exp.add_argument("--limit", type=int)

    # 05.11 (BACKLOG №6): межглавные повторы — внутри файла ловит
    # style-report, между файлами не ловил никто
    p_echo = sub.add_parser("echo",
                            help="эхо-фразы: повторы конструкций "
                                 "между главами")
    p_echo.add_argument("--input", required=True, help="папка или файл")
    p_echo.add_argument("--n", type=int, default=3,
                        help="слов в конструкции (по умолчанию 3)")
    p_echo.add_argument("--min-files", type=int, default=2,
                        help="минимум разных файлов (по умолчанию 2)")
    p_echo.add_argument("--top", type=int, default=25,
                        help="первые N находок (по умолчанию 25)")
    p_echo.add_argument("--registry",
                        help="реестр персонажей — имена исключаются")
    p_echo.add_argument("--limit", type=int)
    p_echo.add_argument("--out", help="отчёт в .md («-» — в stdout)")
    p_echo.add_argument("--json", dest="json_out",
                        help="полный список в JSON («-» — в stdout)")
    # 18.11: язык текстов (docs/LOC_PLAN.md)
    p_echo.add_argument("--lang", choices=["ru", "en"], help="язык текстов")

    p17 = sub.add_parser("check-all",
                         help="профиль «проверить всё»: obsidian-check, cjk, "
                              "integrity, merge-finder, штампы и "
                              "АНТИРЕШИМОСТЬ (скан) одним прогоном")
    p17.add_argument("--input", required=True)
    p17.add_argument("--limit", type=int)
    p17.add_argument("--exit-zero", action="store_true",
                     help="код 0, даже если есть серьёзные находки (для GUI)")
    p17.add_argument("--json", dest="json_out",
                     help="сводка всех проверок в JSON («-» — в stdout)")
    p17.add_argument("--out",
                     help="человекочитаемая md-сводка в файл (журнал)")
    # 05.11 (BACKLOG №2): репетиция чистки — единый план до правок
    p17.add_argument("--plan",
                     help="план правок штампов и АНТИРЕШИМОСТИ в .md "
                          "(ничего не правится)")

    p18 = sub.add_parser("antiresolve", aliases=["pathos"],
                         help="АНТИРЕШИМОСТЬ: поиск, лог и зачистка "
                              "запрещённой лексики и пафоса (памятка романа)")
    p18.add_argument("--input", required=True, help="папка или файл")
    p18.add_argument("--resolve-db",
                     help="словарь лексики (по умолчанию data/resolve_db.yaml)")
    p18.add_argument("--pathos-db",
                     help="словарь антипафоса (по умолчанию data/pathos_db.yaml)")
    p18.add_argument("--clean", action="store_true",
                     help="зачистка: вырезать hard-вхождения (с .bak)")
    p18.add_argument("--log",
                     help="файл лога (по умолчанию reports/antiresolve.log)")
    p18.add_argument("--out", help="отчёт .md («-» — в stdout)")
    p18.add_argument("--json", dest="json_out", nargs="?", const="-",
                     help="сводка в JSON («-» — в stdout)")
    # 18.11: язык текстов (docs/LOC_PLAN.md) — en подставляет англ. словари
    p18.add_argument("--lang", choices=["ru", "en"], help="язык текстов")

    # 07.11: список персонажей, проверка имени, поиск старых копий
    p_cast = sub.add_parser("cast",
                            help="список персонажей без повторов в текстовый лог")
    p_cast.add_argument("--input", required=True,
                        help="папка или файл .md/.txt/.docx/.html")
    p_cast.add_argument("--out", help="лог (по умолчанию reports/cast_list.txt)")
    p_cast.add_argument("--min-count", type=int, default=1,
                        help="минимум вхождений (по умолчанию 1 — все)")
    # 18.11: язык текстов (docs/LOC_PLAN.md)
    p_cast.add_argument("--lang", choices=["ru", "en"], help="язык текстов")

    p_name = sub.add_parser("name-check",
                            help="проверка придуманного имени/названия "
                                 "на занятость (оффлайн)")
    p_name.add_argument("--name", required=True, help="имя или название")
    p_name.add_argument("--out", help="файл отчёта")

    p_doc = sub.add_parser("copy-doctor",
                           help="поиск старых копий TextTools и ярлыков к ним")
    p_doc.add_argument("--fix", action="store_true",
                       help="переименовать старые папки в *_СТАРАЯ, убрать "
                            "ярлыки (reversibly)")
    # 07.11: свежий ярлык на рабочем столе — ведёт в актуальную копию
    p_doc.add_argument("--new-shortcut", action="store_true",
                       help="создать свежий ярлык TextTools на рабочем "
                            "столе (ведёт в актуальную копию)")
    p_doc.add_argument("--roots", help="дополнительные папки скана через «;»")

    # 07.11: самопроверка «из коробки» — свежая копия цела и рабочая
    p_dr = sub.add_parser("doctor",
                          help="целостность приложения: файлы, зависимости, "
                               "внешние скрипты, версии (только чтение)")
    p_dr.add_argument("--json", dest="json_out",
                      help="отчёт в JSON («-» — в stdout)")
    p_dr.add_argument("--gui", action="store_true",
                      help="живая проверка: окно открывается, "
                           "отрисовывается и закрывается")
    p_dr.add_argument("--fix", action="store_true",
                      help="докачать недостающие файлы с GitHub")

    # 21.11: обновление с GitHub — единственная сетевая команда,
    # сеть трогается только по явному вызову
    p_up = sub.add_parser("update",
                          help="обновление с GitHub: проверка (по "
                               "умолчанию) или --apply")
    p_up.add_argument("--apply", action="store_true",
                      help="скачать и применить обновление")
    p_up.add_argument("--check", action="store_true",
                      help="только проверить (по умолчанию)")

    # 21.11: повышение из рабочего скрипта песочницы check_docs.py —
    # метафайлы доказывают свою целостность, как doctor для программы
    p_mc = sub.add_parser("meta-check",
                          help="целостность метафайлов: README, GUIDE, "
                               "карта CLI↔GUI, TECH_DEBT (только чтение)")

    # 21.11: повышение из polygon_run.py — закрывает TD-04 (смоук всех
    # подкоманд разом, read-only по полигону, пишущие по временной копии)
    p_sm = sub.add_parser("smoke",
                          help="смоук-прогон всех подкоманд на полигоне")

    # 30.11: усиленная чистка мусорных символов — node-скрипт
    # tools/clean-chars.mjs подключён отдельной командой (отчёт
    # по умолчанию, --fix правит файлы на месте)
    p_cc = sub.add_parser("clean-chars",
                          help="усиленная чистка мусорных символов: "
                               "CJK, невидимые, управляющие (нужен node)")
    p_cc.add_argument("--fix", action="store_true",
                      help="почистить файлы на месте")
    p_cc.add_argument("--emoji", action="store_true",
                      help="считать эмодзи мусором тоже")
    p_cc.add_argument("path", nargs="?", default=None,
                      help="файл или папка (по умолчанию — текущая)")

    args = ap.parse_args()

    here = Path(__file__).parent
    simple = {"orphan-finder": "orphan_finder",
              "broken-links": "broken_links",
              "merge-finder": "merge_finder",
              "integrity": "integrity_check"}
    if args.cmd in simple:
        sys.path.insert(0, str(here))
        mod = __import__(f"tools.{simple[args.cmd]}", fromlist=["run"])
        opts = ["--input", args.input,
                *(["--limit", str(args.limit)] if args.limit is not None else []),
                *(["--verbose"] if args.verbose else []),
                *(["--out", args.out] if args.out else []),
                *(["--json", args.json_out] if args.json_out else []),
                # 21.11: предохранители — проброс в инструменты
                *(["--max-mb", str(args.max_mb)] if args.max_mb is not None else []),
                *(["--max-min", str(args.max_min)] if args.max_min is not None else [])]
        sys.exit(mod.main(opts))
    if args.cmd == "obsidian-check":
        sys.path.insert(0, str(here))
        from tools import obsidian_check
        opts = ["--input", args.input,
                *(["--limit", str(args.limit)] if args.limit is not None else []),
                *(["--fix"] if args.fix else []),
                *(["--no-bak"] if args.no_bak else []),
                *(["--exit-zero"] if args.exit_zero else []),
                *(["--verbose"] if args.verbose else []),
                *(["--out", args.out] if args.out else []),
                *(["--json", args.json_out] if args.json_out else [])]
        sys.exit(obsidian_check.main(opts))
    if args.cmd == "cjk":
        sys.path.insert(0, str(here))
        from core.find_cjk import main as cjk_main
        opts = [args.input,
                *(["--ext", args.ext] if args.ext else []),
                *(["--json", args.json_out] if args.json_out else []),
                *(["--quiet"] if args.quiet else []),
                # 04.11: код 1 — штатные находки; флаг для скриптов
                *(["--exit-zero"] if args.exit_zero else [])]
        sys.exit(cjk_main(opts))
    if args.cmd == "passive":
        sys.path.insert(0, str(here))
        from core.passive import main as passive_main
        opts = [args.input,
                *(["--lang", args.lang] if args.lang else []),
                *(["--limit", str(args.limit)]
                  if args.limit is not None else []),
                *(["--json", args.json_out] if args.json_out else []),
                *(["--quiet"] if args.quiet else []),
                # 04.11: код 1 — штатные кандидаты; флаг для скриптов
                *(["--exit-zero"] if args.exit_zero else [])]
        sys.exit(passive_main(opts))
    # 04.11: коды выхода инструментов больше не теряются — раньше
    # sys.exit стоял только у части веток, и consistency/matrix/typography
    # и др. возвращали 0 даже при найденных проблемах.
    if args.cmd == "merge-registry":
        sys.path.insert(0, str(here))
        from tools import registry_merge
        sys.exit(registry_merge.main(
            ["--candidates", args.candidates, "--registry", args.registry,
             *(["--names", args.names] if args.names else []),
             *(["--add"] if args.add else []),
             *(["--out", args.out] if args.out else [])]))
    elif args.cmd == "archive-backups":
        sys.path.insert(0, str(here))
        from tools import backup_archive
        sys.exit(backup_archive.main(
            ["--input", args.input, "--days", str(args.days),
             *( ["--move"] if args.move else []),
             *( ["--dest", args.dest] if args.dest else [])]))
    elif args.cmd == "moc":
        sys.path.insert(0, str(here))
        from tools import moc_builder
        sys.exit(moc_builder.main(
            ["--input", args.input, "--registry", args.registry,
             "--out-dir", args.out_dir,
             *(["--limit", str(args.limit)] if args.limit is not None else []),
             *(["--apply"] if args.apply else []),
             *(["--update"] if args.update else [])]))
    elif args.cmd == "stats":
        sys.path.insert(0, str(here))
        from tools import text_stats
        if args.history:
            # --history: дневник читается, тексты не сканируются
            opts = ["--history",
                    *(["--out", args.out] if args.out else [])]
        else:
            if not args.input:
                print("Ошибка: stats требует --input (или --history)",
                      file=sys.stderr)
                sys.exit(2)
            opts = ["--input", args.input,
                    *(["--limit", str(args.limit)] if args.limit is not None else []),
                    *(["--out", args.out] if args.out else []),
                    *(["--csv"] if args.csv else []),
                    *(["--lang", args.lang] if args.lang else [])]
        sys.exit(text_stats.main(opts))
    elif args.cmd == "typography":
        sys.path.insert(0, str(here))
        from tools import typography
        sys.exit(typography.main(
            ["--input", args.input, *(["--fix"] if args.fix else []),
             *(["--nbsp"] if args.nbsp else []),
             *(["--check"] if args.check else []),
             *(["--out", args.out] if args.out else [])]))
    elif args.cmd == "style-report":
        sys.path.insert(0, str(here))
        from tools import style_report
        sys.exit(style_report.main(
            ["--input", args.input,
             *(["--registry", args.registry] if args.registry else []),
             "--window", str(args.window), "--long", str(args.long),
             *(["--limit", str(args.limit)] if args.limit is not None else []),
             *(["--out", args.out] if args.out else []),
             *(["--lang", args.lang] if args.lang else [])]))
    elif args.cmd == "restore":
        sys.path.insert(0, str(here))
        from tools import backup_restore
        sys.exit(backup_restore.main(
            ["--input", args.input, *(["--restore"] if args.restore else []),
             *(["--file", args.file] if args.file else [])]))
    elif args.cmd == "forms":
        sys.path.insert(0, str(here))
        from tools import morph_forms
        sys.exit(morph_forms.main(
            ["--registry", args.registry,
             *(["--fill"] if args.fill else []),
             *(["--out", args.out] if args.out else [])]))
    elif args.cmd == "utf8":
        sys.path.insert(0, str(here))
        from tools import utf8_convert
        sys.exit(utf8_convert.main(
            ["--input", args.input, *(["--fix"] if args.fix else []),
             *(["--limit", str(args.limit)] if args.limit is not None else []),
             *(["--json", args.json_out] if args.json_out else [])]))
    elif args.cmd == "matrix":
        sys.path.insert(0, str(here))
        from tools import character_matrix
        sys.exit(character_matrix.main(
            ["--input", args.input, "--registry", args.registry,
             *(["--limit", str(args.limit)] if args.limit is not None else []),
             *(["--verbose"] if args.verbose else []),
             *(["--out", args.out] if args.out else [])]))
    elif args.cmd == "registry-builder":
        sys.path.insert(0, str(here))
        from tools import registry_builder
        sys.exit(registry_builder.main(
            ["--input", args.input, *(["--out", args.out] if args.out else []),
             *(["--registry", args.registry] if args.registry else []),
             "--min-count", str(args.min_count),
             *(["--limit", str(args.limit)] if args.limit is not None else []),
             *(["--verbose"] if args.verbose else []),
             *(["--lang", args.lang] if args.lang else [])]))
    elif args.cmd == "consistency":
        sys.path.insert(0, str(here))
        from tools import consistency
        sys.exit(consistency.main(
            ["--input", args.input, "--registry", args.registry,
             *(["--limit", str(args.limit)] if args.limit is not None else []),
             *(["--verbose"] if args.verbose else []),
             *(["--out", args.out] if args.out else [])]))
    elif args.cmd == "emoji-icons":
        sys.path.insert(0, str(here))
        from tools import icon_replace
        sys.exit(icon_replace.main(
            ["--input", args.input,
             *(["--fix"] if args.fix else []),
             *(["--ext", args.ext] if args.ext else []),
             *(["--no-bak"] if args.no_bak else []),
             *(["--no-markers"] if args.no_markers else []),
             *(["--map", args.map_file] if args.map_file else []),
             *(["--limit", str(args.limit)] if args.limit is not None else []),
             *(["--out", args.out] if args.out else [])]))
    elif args.cmd == "whitespace":
        sys.path.insert(0, str(here))
        from tools import whitespace_clean
        sys.exit(whitespace_clean.main(
            ["--input", args.input,
             *(["--fix"] if args.fix else []),
             *(["--keep-breaks"] if args.keep_breaks else []),
             *(["--out", args.out] if args.out else [])]))
    elif args.cmd == "separators":
        sys.path.insert(0, str(here))
        from tools import separator_clean
        sys.exit(separator_clean.main(
            ["--input", args.input,
             *(["--fix"] if args.fix else []),
             *(["--symbols", args.symbols] if args.symbols else []),
             "--min-run", str(args.min_run),
             "--max-blank", str(args.max_blank),
             *(["--out", args.out] if args.out else [])]))
    elif args.cmd == "phrase-check":
        sys.path.insert(0, str(here))
        from tools import phrase_check
        opts = []
        if args.input:
            opts += ["--input", args.input]
        if args.out:
            opts += ["--out", args.out]
        if args.custom:
            opts += ["--custom", args.custom]
        for ph in args.phrase:
            opts += ["--phrase", ph]
        if args.limit is not None:
            opts += ["--limit", str(args.limit)]
        if args.add:
            opts += ["--add", args.add]
        if args.clean:
            opts.append("--clean")
        if args.review:
            opts.append("--review")
        if args.clean_map:
            opts += ["--clean-map", args.clean_map]
        if args.dry_run:
            opts.append("--dry-run")
        if args.yes:
            opts.append("--yes")
        if args.no_backup:
            opts.append("--no-backup")
        if args.json_out:
            opts += ["--json", args.json_out]
        sys.exit(phrase_check.main(opts))
    elif args.cmd == "parasites":
        sys.path.insert(0, str(here))
        from tools import parasite_clean
        opts = ["--input", args.input,
                *(["--words", args.words] if args.words else []),
                *(["--lang", args.lang] if args.lang else []),
                *(["--clean"] if args.clean else []),
                *(["--dry-run"] if args.dry_run else []),
                *(["--yes"] if args.yes else []),
                *(["--no-backup"] if args.no_backup else []),
                *(["--limit", str(args.limit)]
                  if args.limit is not None else [])]
        sys.exit(parasite_clean.main(opts))
    elif args.cmd == "yo":
        sys.path.insert(0, str(here))
        from tools import yo_audit
        opts = ["--input", args.input,
                *(["--registry", args.registry] if args.registry else []),
                *(["--dict", args.dict_] if args.dict_ else []),
                *(["--review"] if args.review else []),
                *(["--limit", str(args.limit)] if args.limit is not None else []),
                *(["--out", args.out] if args.out else [])]
        sys.exit(yo_audit.main(opts))
    elif args.cmd == "export-docx":
        sys.path.insert(0, str(here))
        from tools import export_docx
        sys.exit(export_docx.main(
            ["--input", args.input, "--out", args.out,
             *(["--force"] if args.force else []),
             *(["--limit", str(args.limit)] if args.limit is not None else [])]))
    elif args.cmd == "echo":
        sys.path.insert(0, str(here))
        from tools import echo_finder
        opts = ["--input", args.input,
                "--n", str(args.n),
                "--min-files", str(args.min_files),
                "--top", str(args.top),
                *(["--registry", args.registry] if args.registry else []),
                *(["--limit", str(args.limit)] if args.limit is not None else []),
                *(["--out", args.out] if args.out else []),
                *(["--json", args.json_out] if args.json_out else []),
                *(["--lang", args.lang] if args.lang else [])]
        sys.exit(echo_finder.main(opts))
    elif args.cmd == "cast":
        sys.path.insert(0, str(here))
        from tools import cast_list
        sys.exit(cast_list.main(
            ["--input", args.input,
             *(["--out", args.out] if args.out else []),
             *(["--min-count", str(args.min_count)]
               if args.min_count != 1 else []),
             *(["--lang", args.lang] if args.lang else [])]))
    elif args.cmd == "name-check":
        sys.path.insert(0, str(here))
        from tools import name_check
        sys.exit(name_check.main(
            ["--name", args.name, *(["--out", args.out] if args.out else [])]))
    elif args.cmd == "copy-doctor":
        sys.path.insert(0, str(here))
        from tools import copy_doctor
        # 07.11: argv всегда списком — иначе main() без аргументов
        # парсит sys.argv и давится именем команды
        fwd = (["--fix"] if args.fix else [])
        fwd += (["--new-shortcut"] if args.new_shortcut else [])
        fwd += (["--roots", args.roots] if args.roots else [])
        sys.exit(copy_doctor.main(fwd))
    elif args.cmd == "update":
        sys.path.insert(0, str(here))
        from tools import updater
        # 21.11: сеть только по явной команде; без флагов — проверка
        fwd = (["--apply"] if args.apply else
               (["--check"] if args.check else []))
        sys.exit(updater.main(fwd))
    elif args.cmd == "meta-check":
        sys.path.insert(0, str(here))
        from tools import meta_check
        sys.exit(meta_check.main([]))
    elif args.cmd == "smoke":
        sys.path.insert(0, str(here))
        from tools import cli_smoke
        sys.exit(cli_smoke.main([]))
    elif args.cmd == "clean-chars":
        import shutil
        import subprocess
        node = shutil.which("node")
        if not node:
            print("clean-chars: node не найден в PATH")
            sys.exit(2)
        opts = [str(here / "tools" / "clean-chars.mjs")]
        if args.fix:
            opts.append("--fix")
        if args.emoji:
            opts.append("--emoji")
        if args.path:
            opts.append(args.path)
        sys.exit(subprocess.run([node, *opts]).returncode)
    elif args.cmd == "doctor":
        sys.path.insert(0, str(here))
        from tools import app_check
        sys.exit(app_check.main(
            [*( ["--json", args.json_out] if args.json_out else []),
             *( ["--gui"] if getattr(args, "gui", False) else []),
             *( ["--fix"] if getattr(args, "fix", False) else [])]))
    elif args.cmd == "check-all":
        sys.path.insert(0, str(here))
        from tools import full_check
        sys.exit(full_check.main(
            ["--input", args.input,
             *( ["--limit", str(args.limit)] if args.limit is not None else []),
             *( ["--exit-zero"] if args.exit_zero else []),
             *( ["--json", args.json_out] if args.json_out else []),
             *( ["--out", args.out] if args.out else []),
             *( ["--plan", args.plan] if args.plan else [])]))
    elif args.cmd in ("antiresolve", "pathos"):
        sys.path.insert(0, str(here))
        from tools import antiresolve
        opts = ["--input", args.input]
        if args.resolve_db:
            opts += ["--resolve-db", args.resolve_db]
        if args.pathos_db:
            opts += ["--pathos-db", args.pathos_db]
        if args.clean:
            opts.append("--clean")
        if args.log:
            opts += ["--log", args.log]
        if args.out:
            opts += ["--out", args.out]
        if args.json_out:
            opts += ["--json", args.json_out]
        if args.lang:
            opts += ["--lang", args.lang]
        sys.exit(antiresolve.main(opts))


if __name__ == "__main__":
    # 05.11: пустой/несуществующий --input — понятное сообщение и код 2
    # вместо трейсбека (ValueError поднимают проверщики пути в core)
    try:
        main()
    except ValueError as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        sys.exit(2)
