# -*- coding: utf-8 -*-
"""
core: i18n — подмена строк интерфейса (18.11, docs/LOC_PLAN.md).

Разметку окна не трогаем: вкладки, кнопки, горячие клавиши — как
спроектированы. Подменяются только строки: каждый переводимый текст
живёт в STRINGS под ключом в двух вариантах («ru»/«en»), и tr(key)
возвращает вариант по ui_lang из настроек.

Правила пайплайна перевода вкладок:
  1. строка уходит в STRINGS, в разметке остаётся tr("ключ");
  2. вкладка = коммит = её GUI-тест (сначала Настройки, дальше по
     списку в LOC_PLAN.md);
  3. ключи именуются «tab.что»: settings.help, pomo.start и т.д.

tr() читает язык на каждый вызов — правка на «Настройках» видна
следующему окну без перезапуска. Незнакомый ключ возвращается сам
собой (это диагностика: пропущенный ключ сразу виден в окне).
"""
from core.lang import get_ui_lang

# Словарь строк. Наполняется по мере перевода вкладок; на старте
# здесь живут строки раздела «Язык» вкладки «Настройки» — пилот.
STRINGS = {
    "settings.lang.section": {
        "ru": "Язык",
        "en": "Language",
    },
    "settings.lang.text": {
        "ru": "Язык текстов:",
        "en": "Text language:",
    },
    "settings.lang.ui": {
        "ru": "Язык интерфейса:",
        "en": "Interface language:",
    },
    "settings.lang.hint": {
        "ru": "Язык текстов — по каким правилам работают скрипты: "
              "стоп-слова, слова-паразиты, словари штампов, поиск имён. "
              "Язык интерфейса — подмена строк окна (перевод вкладок "
              "идёт по плану docs/LOC_PLAN.md). Выбор сохраняется "
              "сразу; инструменты подхватят его при следующем запуске.",
        "en": "Text language — the rules the scripts apply: stop words, "
              "parasites, cliche dictionaries, name search. Interface "
              "language — the strings of this window (tabs are "
              "translated step by step, see docs/LOC_PLAN.md). The "
              "choice is saved at once; tools pick it up on the next run.",
    },
}


def add(key, ru, en):
    """Пополнить словарь (для тестов и будущих вкладок)."""
    STRINGS[key] = {"ru": ru, "en": en}


def tr(key, lang=None):
    """Строка по ключу и языку интерфейса. Нет ключа — вернётся сам
    ключ (бросать исключение нельзя: окно должно открыться всегда)."""
    item = STRINGS.get(key)
    if not item:
        return key
    if lang is None:
        lang = get_ui_lang()
    return item.get(lang) or item.get("ru") or key


# Вкладка «Настройки» — полный заход (01.12, docs/LOC_PLAN.md): секции,
# подписи полей, подсказки, кнопки, диалоги. Логи инструментов остаются
# русскими по границе плана («язык редактора-человека»); переведены
# статичные строки интерфейса и тосты-ответы самой вкладки.
_SETTINGS = {
    "settings.help": {
        "ru": "Внешние скрипты (эмодзи, замены, имена, refile) лежат "
              "отдельно от textools. Пресет «Авто» ищет их рядом с "
              "проектом и подставляет пути; «Вручную» оставляет поля "
              "как есть; «Выкл» отключает внешние инструменты. Все "
              "настройки сохраняются автоматически.",
        "en": "External scripts (emoji, replacements, names, refile) "
              "live apart from textools. The Auto preset looks for "
              "them next to the project and fills the paths; Manual "
              "leaves the fields as they are; Off disables external "
              "tools. Every setting is saved automatically.",
    },
    "settings.section.scripts": {
        "ru": "Пути к внешним скриптам",
        "en": "External script paths",
    },
    "settings.scripts.preset": {
        "ru": "Пресет:", "en": "Preset:",
    },
    "settings.preset.auto": {
        "ru": "Авто", "en": "Auto",
    },
    "settings.preset.manual": {
        "ru": "Вручную", "en": "Manual",
    },
    "settings.preset.off": {
        "ru": "Выкл", "en": "Off",
    },
    "settings.scripts.tip.auto": {
        "ru": "Путь к скрипту. Авто: {default}",
        "en": "Script path. Auto: {default}",
    },
    "settings.scripts.tip.manual": {
        "ru": "Путь к скрипту. Автопоиск не нашёл файл — укажите "
              "вручную или нажмите «Найти скрипты».",
        "en": "Script path. Auto-search found no file — enter it "
              "manually or press Find scripts.",
    },
    "settings.scripts.hint.empty": {
        "ru": "Пусто = автопоиск рядом с проектом; если скрипт лежит "
              "в другом месте, укажите путь вручную.",
        "en": "Empty = auto-search next to the project; if the script "
              "lives elsewhere, enter the path manually.",
    },
    "settings.scripts.find": {
        "ru": "Найти скрипты", "en": "Find scripts",
    },
    "settings.scripts.find.tt": {
        "ru": "Найти скрипты в знакомых папках рядом с проектом и "
              "заполнить пустые поля.",
        "en": "Look for scripts in the known folders next to the "
              "project and fill empty fields.",
    },
    "settings.scripts.check": {
        "ru": "Проверить пути", "en": "Check paths",
    },
    "settings.scripts.check.tt": {
        "ru": "Проверить все пути: настроен ли скрипт и существует "
              "ли файл.",
        "en": "Verify every path: is the script configured and does "
              "the file exist.",
    },
    "settings.section.common": {
        "ru": "Общее", "en": "General",
    },
    "settings.common.vault": {
        "ru": "Vault по умолчанию:", "en": "Default vault:",
    },
    "settings.common.vault.tt": {
        "ru": "Подставляется в пустые поля папок на других вкладках "
              "(тексты, хранилище, проверки).",
        "en": "Substituted into empty folder fields on other tabs "
              "(texts, vault, checks).",
    },
    "settings.common.vault.hint": {
        "ru": "Пусто = поля хранилища остаются пустыми.",
        "en": "Empty = vault fields stay empty.",
    },
    "settings.common.show_cmd": {
        "ru": "Показывать команды в логе", "en": "Show commands in log",
    },
    "settings.common.show_cmd.tt": {
        "ru": "Показывать в окне вывода командную строку перед "
              "результатом.",
        "en": "Show the command line in the output window before the "
              "result.",
    },
    "settings.common.jump_log": {
        "ru": "Переходить в журнал при запуске",
        "en": "Jump to the log on start",
    },
    "settings.common.jump_log.tt": {
        "ru": "После нажатия кнопки инструмента открывается вкладка "
              "«Журнал» с ходом работы. Без галочки остаётесь на "
              "текущей вкладке.",
        "en": "After pressing a tool button the Log tab opens with "
              "the progress. Without the box you stay on the current "
              "tab.",
    },
    "settings.common.sound": {
        "ru": "Звуковые сигналы", "en": "Sound alerts",
    },
    "settings.common.sound.tt": {
        "ru": "Короткие системные звуки: ошибка операции, «Уже "
              "запущено», завершение. С ошибкой звук всегда заметный.",
        "en": "Short system sounds: operation error, already running, "
              "finish. Errors are always clearly audible.",
    },
    "settings.common.toast_done": {
        "ru": "Тост при завершении", "en": "Toast on finish",
    },
    "settings.common.toast_done.tt": {
        "ru": "Всплывающее сообщение «Готово: инструмент» справа "
              "снизу экрана. Ошибки и предупреждения показываются "
              "независимо от этой галочки.",
        "en": "A popup Done: tool in the bottom-right corner. Errors "
              "and warnings are shown regardless of this box.",
    },
    "settings.common.editor": {
        "ru": "Редактор (путь к программе):", "en": "Editor (program path):",
    },
    "settings.common.optional": {
        "ru": "необязательно", "en": "optional",
    },
    "settings.common.editor.tt": {
        "ru": "Чем открывать конфиг, журнал операций и список "
              "паразитов: путь к редактору (например notepad++). "
              "Пусто = Блокнот на Windows, системный способ на "
              "других ОС.",
        "en": "What opens the config, operation log and parasite "
              "list: a path to an editor (for example notepad++). "
              "Empty = Notepad on Windows, the system opener "
              "elsewhere.",
    },
    "settings.common.toast_ms": {
        "ru": "Тост, мс:", "en": "Toast, ms:",
    },
    "settings.common.toast_ms.tt": {
        "ru": "Сколько висит всплывающее сообщение: 1500–15000 мс "
              "(по умолчанию 4200). Применяется к следующим тостам "
              "без перезапуска.",
        "en": "How long a popup stays: 1500–15000 ms (default 4200). "
              "Applies to the next toasts without a restart.",
    },
    "settings.common.stop_wait": {
        "ru": "Ожидание «Стоп», сек:", "en": "Stop wait, sec:",
    },
    "settings.common.stop_wait.tt": {
        "ru": "Сколько программа ждёт окончания текущего файла после "
              "нажатия «Стоп» перед принудительной остановкой: "
              "5–60 (по умолчанию 15).",
        "en": "How long the program waits for the current file to "
              "finish after pressing Stop before a hard stop: "
              "5–60 (default 15).",
    },
    "settings.common.review_to": {
        "ru": "Витрина, мин:", "en": "Showcase, min:",
    },
    "settings.common.review_to.tt": {
        "ru": "Сколько ждать сбора вхождений для витрины штампов: "
              "1–60 минут (по умолчанию 10). Для очень больших "
              "хранилищ увеличьте.",
        "en": "How long to collect occurrences for the cliche "
              "showcase: 1–60 minutes (default 10). Increase it for "
              "very large vaults.",
    },
    "settings.common.fuse_mb": {
        "ru": "Предохранитель: файл, МБ:", "en": "Fuse: file, MB:",
    },
    "settings.common.fuse_mb.tt": {
        "ru": "Файлы крупнее N МБ обход хранилища пропускает и "
              "сообщает в журнале (по умолчанию 64). 0 — "
              "предохранитель выключен. Растёт и на CLI: --max-mb "
              "перекрывает это значение.",
        "en": "Files larger than N MB are skipped by the vault walk "
              "and reported in the log (default 64). 0 disables the "
              "fuse. Applies to the CLI too: --max-mb overrides it.",
    },
    "settings.common.fuse_min": {
        "ru": "Предохранитель: время, мин:", "en": "Fuse: time, min:",
    },
    "settings.common.fuse_min.tt": {
        "ru": "Обход хранилища сам останавливается через N минут "
              "(по умолчанию 20) — как кнопка «Стоп», только "
              "срабатывает сама. 0 — выключить. На CLI перекрывается "
              "флагом --max-min.",
        "en": "The vault walk stops on its own after N minutes "
              "(default 20) — like the Stop button, but automatic. "
              "0 disables it. The CLI flag --max-min overrides it.",
    },
}

STRINGS.update(_SETTINGS)


def add_many(keys):
    """Пополнить словарь пакетом (для больших заходов перевода)."""
    STRINGS.update(keys)


_SETTINGS_2 = {
    "settings.section.checks": {
        "ru": "Проверки заметок", "en": "Note checks",
    },
    "settings.checks.cjk_ext": {
        "ru": "Расширения для иероглифов:", "en": "Extensions for CJK:",
    },
    "settings.checks.cjk_ext.tt": {
        "ru": "Список расширений для поиска иероглифов через запятую. "
              "Пусто = стандартный набор: .md, .txt, .json, .yaml "
              "и другие текстовые файлы.",
        "en": "Comma-separated extensions for CJK search. Empty = the "
              "standard set: .md, .txt, .json, .yaml and other text "
              "files.",
    },
    "settings.checks.obs_no_bak": {
        "ru": "Валидатор Obsidian: не создавать .bak",
        "en": "Obsidian validator: do not create .bak",
    },
    "settings.checks.obs_no_bak.tt": {
        "ru": "Для папок под git: историю хранит сам git, копии .bak "
              "рядом с заметками не нужны. Внимание: без бэкапа "
              "откатить правку будет нечем.",
        "en": "For git-managed folders: git keeps the history, .bak "
              "copies next to notes are redundant. Careful: without a "
              "backup there is nothing to roll back with.",
    },
    "settings.checks.hint": {
        "ru": "Расширения и поведение .bak применяются к карточкам "
              "«Валидатор заметок Obsidian» и «Иероглифы и порча "
              "кодировки» на вкладке «Хранилище».",
        "en": "The extensions and the .bak behavior apply to the "
              "Obsidian note validator and CJK/encoding cards on the "
              "Vault tab.",
    },
    "settings.section.view": {
        "ru": "Вид и журнал", "en": "Look and log",
    },
    "settings.view.report_dir": {
        "ru": "Папка отчётов:", "en": "Reports folder:",
    },
    "settings.view.report_dir.tt": {
        "ru": "Куда предлагать сохранение отчётов из журнала. "
              "Пусто = reports/ рядом с программой.",
        "en": "Where to offer saving reports from the log. "
              "Empty = reports/ next to the program.",
    },
    "settings.view.report_dir.hint": {
        "ru": "Пусто = reports/ рядом с программой.",
        "en": "Empty = reports/ next to the program.",
    },
    "settings.view.log_limit": {
        "ru": "Строк в журнале:", "en": "Lines in log:",
    },
    "settings.view.log_limit.tt": {
        "ru": "Сколько последних строк хранить в окне журнала. "
              "Старые строки сверх лимита убираются только из окна, "
              "файлы не затрагиваются. По умолчанию 5000.",
        "en": "How many recent lines the log window keeps. Lines over "
              "the limit leave the window only, files are untouched. "
              "Default 5000.",
    },
    "settings.view.scale": {
        "ru": "Масштаб интерфейса:", "en": "Interface scale:",
    },
    "settings.view.scale.tt": {
        "ru": "Масштаб всех элементов окна: от 0.5 до 2.0 "
              "(например 1.25 для больших мониторов). Применяется "
              "после перезапуска программы.",
        "en": "Scale of every window element: 0.5 to 2.0 (for example "
              "1.25 on large monitors). Applied after a restart.",
    },
    "settings.view.font_family": {
        "ru": "Шрифт интерфейса:", "en": "Interface font:",
    },
    "settings.view.font_family.tt": {
        "ru": "Семейство шрифта интерфейса. Пусто = Segoe UI "
              "(стандарт Windows). Примеры: Arial, Tahoma. "
              "Применяется после перезапуска.",
        "en": "Font family of the interface. Empty = Segoe UI (the "
              "Windows standard). Examples: Arial, Tahoma. Applied "
              "after a restart.",
    },
    "settings.view.font_size": {
        "ru": "Размер:", "en": "Size:",
    },
    "settings.view.font_size.tt": {
        "ru": "Базовый размер шрифта интерфейса: от 8 до 24 "
              "(по умолчанию 12; заголовки и подписи масштабируются "
              "от него). Применяется после перезапуска.",
        "en": "Base interface font size: 8 to 24 (default 12; "
              "headings and labels scale from it). Applied after a "
              "restart.",
    },
    "settings.view.mono_family": {
        "ru": "Шрифт журнала и путей:", "en": "Log and path font:",
    },
    "settings.view.mono_family.tt": {
        "ru": "Моноширинный шрифт журнала и полей путей. Пусто = "
              "Consolas. Альтернативы: Courier New, Lucida Console. "
              "Применяется после перезапуска.",
        "en": "Monospace font of the log and path fields. Empty = "
              "Consolas. Alternatives: Courier New, Lucida Console. "
              "Applied after a restart.",
    },
    "settings.view.hist_limit": {
        "ru": "Путей в истории поля:", "en": "Paths in field history:",
    },
    "settings.view.hist_limit.tt": {
        "ru": "Сколько недавних путей хранить для каждого поля "
              "(меню ▾): от 3 до 50, по умолчанию 10.",
        "en": "How many recent paths each field keeps (the ▾ menu): "
              "3 to 50, default 10.",
    },
    "settings.view.theme": {
        "ru": "Тема:", "en": "Theme:",
    },
    "settings.theme.light": {
        "ru": "Светлая", "en": "Light",
    },
    "settings.theme.dark": {
        "ru": "Тёмная", "en": "Dark",
    },
    "settings.view.log_wrap": {
        "ru": "Переносить длинные строки в журнале",
        "en": "Wrap long lines in the log",
    },
    "settings.view.log_wrap.tt": {
        "ru": "Длинные строки отчёта переносятся на следующую "
              "строку. Без галочки строка уезжает за край и смотрится "
              "горизонтальной прокруткой. Применяется сразу, без "
              "перезапуска.",
        "en": "Long report lines wrap to the next line. Without the "
              "box a line runs past the edge and needs horizontal "
              "scrolling. Applied at once, no restart.",
    },
    "settings.view.report_open": {
        "ru": "Открывать отчёт после сохранения",
        "en": "Open report after saving",
    },
    "settings.view.report_open.tt": {
        "ru": "Кнопка «Отчёт» на вкладке «Журнал»: после сохранения "
              "файл сразу открывается в редакторе (настройка "
              "«Редактор» на вкладке «Общее»), не надо искать его "
              "в папке.",
        "en": "The Report button on the Log tab: after saving the "
              "file opens in your editor right away (the Editor "
              "setting on the General tab) — no need to find it in "
              "the folder.",
    },
    "settings.view.confirm_close": {
        "ru": "Спрашивать при закрытии во время работы",
        "en": "Ask before closing while working",
    },
    "settings.view.confirm_close.tt": {
        "ru": "Если нажать крестик, пока инструмент ещё пишет файлы, "
              "программа спросит подтверждение и предложит мягкую "
              "остановку. Без галочки окно закрывается сразу.",
        "en": "If you close the window while a tool is still writing "
              "files, the program asks for confirmation and offers a "
              "soft stop. Without the box the window closes at once.",
    },
    "settings.view.remember_geometry": {
        "ru": "Запоминать размер окна", "en": "Remember window size",
    },
    "settings.view.remember_geometry.tt": {
        "ru": "Сохранять ширину, высоту и положение окна между "
              "запусками. Если окно уехало за край, снимите галочку "
              "или нажмите «Сбросить размер окна».",
        "en": "Keep the window width, height and position between "
              "runs. If the window drifted off-screen, clear the box "
              "or press Reset window size.",
    },
    "settings.view.remember_tab": {
        "ru": "Открывать последнюю вкладку", "en": "Open the last tab",
    },
    "settings.view.remember_tab.tt": {
        "ru": "При запуске возвращаться на тот раздел, где вы "
              "закончили. Без галочки всегда открывается первая "
              "вкладка.",
        "en": "On start, return to the section where you finished. "
              "Without the box the first tab always opens.",
    },
    "settings.view.reset_geometry": {
        "ru": "Сбросить размер окна", "en": "Reset window size",
    },
    "settings.view.reset_geometry.tt": {
        "ru": "Вернуть окно к рабочему размеру по центру экрана, "
              "если оно уехало за край или стало слишком маленьким.",
        "en": "Bring the window back to a working size, centered, if "
              "it drifted off-screen or became too small.",
    },
    "settings.lang.toast.text": {
        "ru": "Язык текстов: {code} (правила применит следующий "
              "запуск инструментов)",
        "en": "Text language: {code} (the rules apply on the next "
              "tool run)",
    },
    "settings.lang.toast.ui": {
        "ru": "Язык интерфейса: {code} — вкладки переводятся по "
              "пайплайну (docs/LOC_PLAN.md), часть строк пока на "
              "русском",
        "en": "Interface language: {code} — tabs are translated by "
              "the pipeline (docs/LOC_PLAN.md), some strings are "
              "still Russian",
    },
    "settings.view.theme.fail": {
        "ru": "Тема не переключилась: {e}",
        "en": "Theme did not switch: {e}",
    },
    "settings.section.pomo": {
        "ru": "Помодоро (таймер писателя)",
        "en": "Pomodoro (writer timer)",
    },
    "settings.pomo.work": {
        "ru": "Работа, мин:", "en": "Work, min:",
    },
    "settings.pomo.work.tt": {
        "ru": "Длительность сфокусированной работы: целое число от 1 "
              "до 240. Пусто или не число — классические 25. Новая "
              "длительность берёт следующая фаза; пока таймер стоит "
              "в начале фазы — сразу.",
        "en": "Length of focused work: an integer 1 to 240. Empty or "
              "not a number — the classic 25. The next phase takes "
              "the new length; if the timer sits at a phase start — "
              "at once.",
    },
    "settings.pomo.short": {
        "ru": "Короткий перерыв, мин:", "en": "Short break, min:",
    },
    "settings.pomo.short.tt": {
        "ru": "Пауза после каждого помидора: целое число от 1 до "
              "240. Пусто или не число — классические 5.",
        "en": "The pause after each pomodoro: an integer 1 to 240. "
              "Empty or not a number — the classic 5.",
    },
    "settings.pomo.long": {
        "ru": "Длинный перерыв, мин:", "en": "Long break, min:",
    },
    "settings.pomo.long.tt": {
        "ru": "Отдых после всей серии помидоров: целое число от 1 "
              "до 240. Пусто или не число — классические 15.",
        "en": "The rest after the whole pomodoro series: an integer "
              "1 to 240. Empty or not a number — the classic 15.",
    },
    "settings.pomo.rounds": {
        "ru": "Помидоров до длинного перерыва:",
        "en": "Pomodoros before the long break:",
    },
    "settings.pomo.rounds.tt": {
        "ru": "Сколько помидоров в серии: от 1 до 12. Пусто или не "
              "число — классические 4.",
        "en": "How many pomodoros in a series: 1 to 12. Empty or not "
              "a number — the classic 4.",
    },
    "settings.pomo.preset": {
        "ru": "Пресет:", "en": "Preset:",
    },
    "settings.pomo.preset25": {
        "ru": "25/5 (классика)", "en": "25/5 (classic)",
    },
    "settings.pomo.preset25.tt": {
        "ru": "Классический Помодоро: 25 работы, 5 перерыв, "
              "15 длинный после 4 помидоров.",
        "en": "The classic Pomodoro: 25 work, 5 break, 15 long after "
              "4 pomodoros.",
    },
    "settings.pomo.preset50": {
        "ru": "50/10", "en": "50/10",
    },
    "settings.pomo.preset50.tt": {
        "ru": "Режим 50/10: 50 работы, 10 перерыв, 30 длинный после "
              "4 помидоров — длинные интервалы глубокой работы.",
        "en": "The 50/10 mode: 50 work, 10 break, 30 long after "
              "4 pomodoros — long stretches of deep work.",
    },
    "settings.pomo.auto_break": {
        "ru": "Автоматически начинать перерыв",
        "en": "Start breaks automatically",
    },
    "settings.pomo.auto_break.tt": {
        "ru": "Фаза работы кончилась — перерыв стартует сам, чтобы "
              "отдохнуть не забыть.",
        "en": "The work phase is over — the break starts by itself, "
              "so the rest is never forgotten.",
    },
    "settings.pomo.auto_work": {
        "ru": "Автоматически начинать работу",
        "en": "Start work automatically",
    },
    "settings.pomo.auto_work.tt": {
        "ru": "Перерыв кончился — новая работа стартует сама. По "
              "умолчанию выключено: когда садиться писать, решает "
              "автор.",
        "en": "The break is over — new work starts by itself. Off by "
              "default: when to sit down and write is the author's "
              "call.",
    },
    "settings.pomo.sound": {
        "ru": "Звук в конце фазы", "en": "Sound at phase end",
    },
    "settings.pomo.sound.tt": {
        "ru": "В конце фазы — системный звук и всплывающая "
              "подсказка. Общий звук программы (галочка «Звуковые "
              "сигналы» в «Общем») тоже учитывается.",
        "en": "At the end of a phase — a system sound and a popup. "
              "The app-wide sound (the Sound alerts box in General) "
              "is respected too.",
    },
    "settings.pomo.hint": {
        "ru": "Правка применяется к следующей фазе; пока таймер "
              "стоит в начале фазы, новая длительность видна сразу. "
              "Кнопки таймера и счётчики дня — на вкладке "
              "«Помодоро».",
        "en": "A change applies to the next phase; if the timer sits "
              "at a phase start, the new length shows at once. Timer "
              "buttons and day counters live on the Pomodoro tab.",
    },
    "settings.section.save": {
        "ru": "Сохранение настроек", "en": "Settings storage",
    },
    "settings.save.hint": {
        "ru": "Все настройки сохраняются автоматически при каждом "
              "изменении (путь, галочка, тема). Кнопки ниже — для "
              "ручного управления.",
        "en": "Every setting is saved automatically on each change "
              "(path, box, theme). The buttons below are for manual "
              "control.",
    },
    "settings.save.now": {
        "ru": "Сохранить сейчас", "en": "Save now",
    },
    "settings.save.now.tt": {
        "ru": "Принудительно записать все текущие значения в "
              "gui_config.json.",
        "en": "Force-write all current values into gui_config.json.",
    },
    "settings.save.open_cfg": {
        "ru": "Открыть конфиг", "en": "Open config",
    },
    "settings.save.open_cfg.tt": {
        "ru": "Открыть файл настроек в Блокноте. Можно править "
              "вручную; изменения подхватятся после перезапуска.",
        "en": "Open the settings file in Notepad. It can be edited "
              "by hand; changes are picked up after a restart.",
    },
    "settings.save.reset_all": {
        "ru": "Сбросить всё", "en": "Reset all",
    },
    "settings.save.reset_all.tt": {
        "ru": "Очистить все сохранённые настройки (пути, галочки, "
              "тема). Действие спрашивает подтверждение; после "
              "сброса перезапустите программу.",
        "en": "Clear every saved setting (paths, boxes, theme). The "
              "action asks for confirmation; after a reset restart "
              "the program.",
    },
    "settings.reset.dialog.title": {
        "ru": "Сброс настроек", "en": "Reset settings",
    },
    "settings.reset.dialog.text": {
        "ru": "Очистить все сохранённые настройки?\n\nПути, галочки "
              "и тема будут удалены. Тексты и бэкапы не "
              "затрагиваются.",
        "en": "Clear every saved setting?\n\nPaths, boxes and the "
              "theme will be removed. Texts and backups are not "
              "touched.",
    },
}

STRINGS.update(_SETTINGS_2)


_SETTINGS_3 = {
    "settings.section.backups": {
        "ru": "Обслуживание бэкапов (.bak и md_replace_backups)",
        "en": "Backup care (.bak and md_replace_backups)",
    },
    "settings.bak.dir": {
        "ru": "Папка хранилища:", "en": "Vault folder:",
    },
    "settings.bak.dir.tt": {
        "ru": "Папка, в которой искать .bak рядом с файлами и снимки "
              "md_replace_backups.",
        "en": "The folder to look for .bak files next to the texts "
              "and md_replace_backups snapshots.",
    },
    "settings.bak.file": {
        "ru": "Файл (необязательно):", "en": "File (optional):",
    },
    "settings.bak.all": {
        "ru": "все", "en": "all",
    },
    "settings.bak.file.tt": {
        "ru": "Восстановить только один файл по имени. Пусто = все "
              "найденные.",
        "en": "Restore just one file by name. Empty = every match.",
    },
    "settings.bak.restore": {
        "ru": "Восстановить", "en": "Restore",
    },
    "settings.bak.restore.tt": {
        "ru": "Без галочки — только обзор. С галочкой — вернуть "
              "прежнее содержимое (текущее сохраняется как "
              ".pre-restore.bak).",
        "en": "Without the box — a review only. With it — bring back "
              "the former content (the current one is kept as "
              ".pre-restore.bak).",
    },
    "settings.bak.run": {
        "ru": "Показать / восстановить бэкапы",
        "en": "Show / restore backups",
    },
    "settings.bak.run.tt": {
        "ru": "Обзор всех бэкапов; с галочкой «Восстановить» — откат "
              "к прежнему содержимому.",
        "en": "A review of all backups; with the Restore box — a "
              "rollback to the former content.",
    },
    "settings.bak.days": {
        "ru": "Старше (дней):", "en": "Older than (days):",
    },
    "settings.bak.days.tt": {
        "ru": "Архивируются бэкапы старше этого числа дней.",
        "en": "Backups older than this many days are archived.",
    },
    "settings.bak.move": {
        "ru": "Архивировать (перенести)", "en": "Archive (move)",
    },
    "settings.bak.move.tt": {
        "ru": "Без галочки — только обзор. С галочкой — переносит "
              "старые бэкапы в archive/backups (НИЧЕГО не удаляется, "
              "структура сохраняется).",
        "en": "Without the box — a review only. With it — old backups "
              "move to archive/backups (NOTHING is deleted, the "
              "structure is kept).",
    },
    "settings.bak.run_arch": {
        "ru": "Показать старые бэкапы / Архивировать",
        "en": "Show old backups / Archive",
    },
    "settings.bak.run_arch.tt": {
        "ru": "Бэкапы старше N дней переносятся в централизованный "
              "архив textools — с сохранением структуры и без "
              "перезаписи.",
        "en": "Backups older than N days move into the centralized "
              "textools archive — structure kept, nothing "
              "overwritten.",
    },
    "settings.bak.dir_needed": {
        "ru": "Укажите папку хранилища.", "en": "Enter the vault folder.",
    },
    "settings.bak.days_bad": {
        "ru": "«Старше (дней)»: введите целое число 1 или больше.",
        "en": "Older than (days): enter an integer of 1 or more.",
    },
    "settings.section.copies": {
        "ru": "Старые копии и ярлыки (почему «GUI не обновляется»)",
        "en": "Stale copies and shortcuts (why the GUI does not update)",
    },
    "settings.copies.subtitle": {
        "ru": "форматы: папки-копии и .lnk на диске",
        "en": "formats: copy folders and .lnk files on disk",
    },
    "settings.copies.text": {
        "ru": "Ищет старые копии TextTools на диске (Рабочий стол, "
              "Загрузки, Документы, меню «Пуск») и ярлыки, которые "
              "их запускают: из-за них неделями не видно обновлений "
              "интерфейса. Старая копия — та, где нет маркера "
              "версии. Отчёт ничего не меняет; убрать найденное — "
              "python textools.py copy-doctor --fix (папка "
              "переименовывается в *_СТАРАЯ, ярлык переезжает в "
              "_старые_ярлыки_TextTools — всё обратимо).\n"
              "Кнопка «Создать свежий ярлык» ставит на рабочий стол "
              "ярлык в ЭТУ копию — он сам обновляется перед запуском, "
              "старые ярлыки после этого можно просто удалить.",
        "en": "Looks for stale TextTools copies on disk (Desktop, "
              "Downloads, Documents, the Start menu) and the "
              "shortcuts that launch them — that is why GUI updates "
              "stay invisible for weeks. A copy is stale when it has "
              "no version marker. The report changes nothing; to "
              "remove what it finds run python textools.py "
              "copy-doctor --fix (the folder is renamed to "
              "*_СТАРАЯ, the shortcut moves to "
              "_старые_ярлыки_TextTools — all reversible).\n"
              "The Create fresh shortcut button puts a shortcut to "
              "THIS copy on the desktop — it updates itself before "
              "every launch, and old shortcuts can simply be "
              "deleted afterwards.",
    },
    "settings.copies.find": {
        "ru": "Найти старые копии и ярлыки",
        "en": "Find stale copies and shortcuts",
    },
    "settings.copies.find.tt": {
        "ru": "Скан типовых папок: копии TextTools и ярлыки .lnk к "
              "ним. Только отчёт, ничего не меняет.",
        "en": "A scan of the typical folders: TextTools copies and "
              "their .lnk shortcuts. Report only, changes nothing.",
    },
    "settings.copies.shortcut": {
        "ru": "Создать свежий ярлык", "en": "Create fresh shortcut",
    },
    "settings.copies.shortcut.tt": {
        "ru": "Создаёт «TextTools.lnk» на рабочем столе, который "
              "ведёт в эту копию (textools_gui.bat сам подтягивает "
              "обновления перед запуском). Старые ярлыки после этого "
              "можно удалить.",
        "en": "Creates a TextTools.lnk on the desktop that points to "
              "this copy (textools_gui.bat pulls updates itself "
              "before launch). Old shortcuts can be deleted "
              "afterwards.",
    },
    "settings.section.history": {
        "ru": "Журнал операций", "en": "Operation log",
    },
    "settings.history.text": {
        "ru": "Каждый запуск инструмента из GUI пишется в "
              "logs/history.log: время, команда, код завершения и "
              "длительность. Удобно вспомнить, что и когда делалось "
              "с текстами.",
        "en": "Every tool run from the GUI is written to "
              "logs/history.log: time, command, exit code and "
              "duration. Handy for recalling what was done to the "
              "texts and when.",
    },
    "settings.history.open": {
        "ru": "Открыть журнал", "en": "Open the log",
    },
    "settings.history.open.tt": {
        "ru": "Открыть logs/history.log в Блокноте. Файл можно "
              "удалять целиком — при следующей операции он создастся "
              "заново.",
        "en": "Open logs/history.log in Notepad. The file can be "
              "deleted as a whole — the next operation recreates it.",
    },
    "settings.history.empty": {
        "ru": "Журнал пуст — ещё ни одной операции не было.",
        "en": "The log is empty — no operation has run yet.",
    },
    "settings.section.about": {
        "ru": "О программе", "en": "About",
    },
    "settings.about.deps": {
        "ru": "Зависимости", "en": "Dependencies",
    },
    "settings.about.deps.tt": {
        "ru": "Проверить, установлены ли обязательные пакеты и какие "
              "у них версии.",
        "en": "Check whether the required packages are installed and "
              "their versions.",
    },
    "settings.about.copy_info": {
        "ru": "Сведения в буфер", "en": "Copy details",
    },
    "settings.about.copy_info.tt": {
        "ru": "Скопировать версию, Python, систему и версии "
              "зависимостей в буфер обмена — удобно приложить к "
              "сообщению об ошибке.",
        "en": "Copy the version, Python, OS and dependency versions "
              "to the clipboard — handy to attach to a bug report.",
    },
    "settings.about.readme": {
        "ru": "README", "en": "README",
    },
    "settings.about.readme.tt": {
        "ru": "README.md: описание проекта и список возможностей.",
        "en": "README.md: the project description and feature list.",
    },
    "settings.about.doctor": {
        "ru": "Полная проверка (doctor)", "en": "Full check (doctor)",
    },
    "settings.about.doctor.tt": {
        "ru": "Целиком проверяет программу: файлы, словари, "
              "зависимости, внешние скрипты, версии — то же самое, "
              "что python textools.py doctor. Только чтение.",
        "en": "Checks the whole program: files, dictionaries, "
              "dependencies, external scripts, versions — the same "
              "as python textools.py doctor. Read-only.",
    },
    "settings.about.project_dir": {
        "ru": "Папка проекта", "en": "Project folder",
    },
    "settings.about.project_dir.tt": {
        "ru": "Открыть папку, из которой запущена программа.",
        "en": "Open the folder the program runs from.",
    },
    "settings.section.update": {
        "ru": "Обновление и целостность", "en": "Update and integrity",
    },
    "settings.update.subtitle": {
        "ru": "GitHub как источник; сеть трогается только по кнопке",
        "en": "GitHub as the source; the network is touched only by a button",
    },
    "settings.update.text": {
        "ru": "«Проверить обновления» сверяет вашу версию с GitHub "
              "(сеть работает только в этот момент). «Обновить "
              "сейчас» докачивает файлы и обновляет программу "
              "поверх, не трогая настройки, журнал и отчёты; после "
              "обновления перезапустите TextTools. «Проверка "
              "целостности» без сети сверяет файлы, зависимости и "
              "версии этой копии — то же, что doctor.",
        "en": "Check for updates compares your version with GitHub "
              "(the network works only at that moment). Update now "
              "fetches the files and updates the program in place, "
              "leaving settings, the log and reports untouched; "
              "restart TextTools afterwards. Check integrity compares "
              "the files, dependencies and versions of this copy "
              "offline — the same as doctor.",
    },
    "settings.update.check": {
        "ru": "Проверить обновления", "en": "Check for updates",
    },
    "settings.update.check.tt": {
        "ru": "Сверить версию с GitHub: сеть включается только на "
              "эту проверку.",
        "en": "Compare the version with GitHub: the network turns on "
              "for this check only.",
    },
    "settings.update.apply": {
        "ru": "Обновить сейчас", "en": "Update now",
    },
    "settings.update.apply.tt": {
        "ru": "Скачает свежие файлы с GitHub и обновит программу "
              "поверх (настройки и журнал останутся). Потом "
              "перезапустите программу.",
        "en": "Downloads fresh files from GitHub and updates the "
              "program in place (settings and the log stay). Restart "
              "the program afterwards.",
    },
    "settings.update.integrity": {
        "ru": "Проверка целостности", "en": "Integrity check",
    },
    "settings.update.integrity.tt": {
        "ru": "Проверить эту копию без сети: файлы, словари, "
              "зависимости, версии. То же, что python textools.py "
              "doctor.",
        "en": "Check this copy offline: files, dictionaries, "
              "dependencies, versions. The same as python "
              "textools.py doctor.",
    },
    "settings.update.meta_check": {
        "ru": "Проверить документацию", "en": "Check documentation",
    },
    "settings.update.meta_check.tt": {
        "ru": "Сверить метафайлы проекта: версии и счётчики в "
              "README, ссылки, разделы GUIDE, таблицу техдолгов. "
              "Только чтение — то же, что python textools.py "
              "meta-check.",
        "en": "Cross-check the project metafiles: versions and "
              "counters in the READMEs, links, GUIDE sections, the "
              "tech-debt table. Read-only — the same as python "
              "textools.py meta-check.",
    },
    "settings.update.smoke": {
        "ru": "Проверка команд (смоук)", "en": "Command check (smoke)",
    },
    "settings.update.smoke.tt": {
        "ru": "Прогнать все команды на демо-полигоне: читающие — по "
              "оригиналу, пишущие — по временной копии; ничего "
              "своего не меняется. То же, что python textools.py "
              "smoke.",
        "en": "Run every command on the demo ground: read-only ones "
              "on the original, writing ones on a temporary copy; "
              "nothing of yours changes. The same as python "
              "textools.py smoke.",
    },
    "settings.section.info": {
        "ru": "Информация", "en": "Information",
    },
    "settings.info.text": {
        "ru": "Настройки хранятся в: {cfg}\n"
              "Отчёты сохраняются в: reports/ (рядом с программой)\n\n"
              "Безопасность:\n"
              "  • Всё, что меняет файлы, по умолчанию в dry-run "
              "(только отчёт)\n"
              "  • Реальная запись — только явный чекбокс «Применить "
              "изменения»\n"
              "  • Бэкапы: .bak рядом с файлами или "
              "md_replace_backups в хранилище\n"
              "  • Кнопка «Стоп» в статусной строке над вкладками "
              "прерывает запущенную операцию",
        "en": "Settings live in: {cfg}\n"
              "Reports are saved to: reports/ (next to the program)\n\n"
              "Safety:\n"
              "  • Anything that changes files defaults to dry-run "
              "(report only)\n"
              "  • A real write needs the explicit Apply changes box\n"
              "  • Backups: .bak next to the files or "
              "md_replace_backups in the vault\n"
              "  • The Stop button in the status bar above the tabs "
              "interrupts a running operation",
    },
    "settings.info.open_reports": {
        "ru": "Открыть папку отчётов", "en": "Open reports folder",
    },
    "settings.info.open_reports.tt": {
        "ru": "Папка отчётов из настроек (по умолчанию reports/). "
              "Сюда же предлагается сохранять журнал.",
        "en": "The reports folder from the settings (default "
              "reports/). The log is offered to be saved here too.",
    },
    "settings.info.open_parasites": {
        "ru": "Открыть список паразитов", "en": "Open parasite list",
    },
    "settings.info.open_parasites.tt": {
        "ru": "tools/parasites.yaml — свой список слов-паразитов для "
              "статистики. При первом открытии создаётся шаблон из "
              "встроенного списка.",
        "en": "tools/parasites.yaml — your own parasite word list for "
              "statistics. The first open creates a template from "
              "the built-in list.",
    },
    "settings.info.open_guide": {
        "ru": "Открыть инструкцию", "en": "Open the guide",
    },
    "settings.info.open_guide.tt": {
        "ru": "GUI_GUIDE.md: пошаговое руководство по окну для "
              "пользователей без опыта программирования.",
        "en": "GUI_GUIDE.md: a step-by-step guide to the window for "
              "users without programming experience.",
    },
    "settings.preset.hint.off": {
        "ru": "внешние скрипты отключены",
        "en": "external scripts are off",
    },
    "settings.preset.hint.found": {
        "ru": "найдено {n} из {m}",
        "en": "found {n} of {m}",
    },
    "settings.toast.open_file": {
        "ru": "Не удалось открыть файл: {e}",
        "en": "Could not open the file: {e}",
    },
    "settings.toast.open_dir": {
        "ru": "Не удалось открыть папку: {e}",
        "en": "Could not open the folder: {e}",
    },
    "settings.toast.readme_missing": {
        "ru": "README не найден: {p}", "en": "README not found: {p}",
    },
    "settings.toast.readme_fail": {
        "ru": "Не удалось открыть README: {e}",
        "en": "Could not open the README: {e}",
    },
    "settings.toast.guide_missing": {
        "ru": "Инструкция не найдена: {p}",
        "en": "Guide not found: {p}",
    },
    "settings.toast.copy_info_fail": {
        "ru": "Не удалось скопировать сведения: {e}",
        "en": "Could not copy the details: {e}",
    },
    "settings.toast.reset_fail": {
        "ru": "Ошибка сброса настроек: {e}",
        "en": "Settings reset failed: {e}",
    },
    "settings.toast.save_fail": {
        "ru": "Ошибка сохранения настроек: {e}",
        "en": "Saving settings failed: {e}",
    },
    "settings.toast.geometry_fail": {
        "ru": "Не удалось сбросить размер окна: {e}",
        "en": "Could not reset the window size: {e}",
    },
}

# Вкладка «Помодоро» — полный заход (03.12, docs/LOC_PLAN.md): помощь,
# секции, кнопки с подсказками, фазы и состояния, счётчики дня, диалог
# отвлечения, окно итога. Строки журнала (self._log) остаются русскими
# до захода «Журнал» — шапка/тосты/диалоги последний чанк плана.
_POMODORO = {
    # 05.12: журнальные строки обнуления счётчиков — раньше были
    # литералами без \n: слипались со следующей записью журнала и
    # не переводились (нашёл tools/log_audit.py)
    "pomo.log.new_day": {
        "ru": "Помодоро: новый день — счётчики обнулены.\n",
        "en": "Pomodoro: new day — counters reset.\n",
    },
    "pomo.log.zeroed": {
        "ru": "Помодоро: дневные счётчики обнулены, таймер не тронут.\n",
        "en": "Pomodoro: daily counters reset, timer untouched.\n",
    },
    "pomo.help": {
        "ru": "Как это работает:\n"
              "• Помодоро — техника тайм-менеджмента писателя: 25 минут "
              "работы без отвлечений, затем 5 минут перерыва; после 4 "
              "помидоров подряд — длинный перерыв 15 минут.\n"
              "• Нажмите «Старт» — таймер сам посчитает фазы и подскажет, "
              "когда отдохнуть: звук и всплывающая подсказка в конце фазы. "
              "«Пропустить фазу» ведёт к следующей сразу, пропущенная "
              "работа в счёт не идёт; с паузы пропуск следующую фазу "
              "сам не запускает.\n"
              "• Длительности, серия и автостарт задаются на вкладке "
              "«Настройки» (раздел «Помодоро», есть пресет 50/10) и "
              "применяются со следующей фазы; пока таймер стоит в начале "
              "фазы — сразу. По классике перерыв начинается сам, а работу "
              "начинает автор.\n"
              "• Поле «Задача» называет работу цикла: название попадает "
              "в журнал сессии и в итоговый отчёт. Кнопка «Отвлечение» "
              "записывает причину, пауза дольше 5 минут в работе помечает "
              "цикл прерванным.\n"
              "• Счётчики дня (раздел 2) ведутся по датам: в полночь "
              "начинаются с нуля. Статистика хранится офлайн — в "
              "gui_config.json рядом с программой.\n"
              "• Всё работает без сети: таймер живёт в окне программы.",
        "en": "How it works:\n"
              "• Pomodoro is a writer's time-management technique: 25 "
              "minutes of undistracted work, then a 5-minute break; after "
              "4 pomodoros in a row — a long 15-minute break.\n"
              "• Press Start — the timer counts the phases for you and "
              "tells you when to rest: a sound and a toast at the end of "
              "each phase. Skip phase jumps to the next one right away; "
              "skipped work does not count. When paused, skipping does "
              "not start the next phase by itself.\n"
              "• Durations, series length and auto-start are set on the "
              "Settings tab (Pomodoro section, a 50/10 preset is there) "
              "and apply from the next phase; while the timer stands at "
              "the start of a phase — immediately. The classic flow: a "
              "break starts by itself, work is started by the author.\n"
              "• The Task field names the work of the cycle: the title "
              "goes into the session journal and the final summary. The "
              "Distraction button records the reason; a pause longer "
              "than 5 minutes during work marks the cycle interrupted.\n"
              "• Day counters (section 2) are kept per date: at midnight "
              "they start from zero. Statistics are stored offline — in "
              "gui_config.json next to the program.\n"
              "• Everything works without the network: the timer lives "
              "inside the program window.",
    },
    "pomo.section.timer": {
        "ru": "1. Таймер", "en": "1. Timer",
    },
    "pomo.timer.subtitle": {
        "ru": "классика: 25 работы · 5 перерыв · "
              "15 после 4 помидоров · пресет 50/10 — "
              "в «Настройках»",
        "en": "classic: 25 work · 5 break · "
              "15 after 4 pomodoros · the 50/10 preset — "
              "in Settings",
    },
    "pomo.task.label": {
        "ru": "Задача:", "en": "Task:",
    },
    "pomo.task.placeholder": {
        "ru": "над чем работаете?", "en": "what are you working on?",
    },
    "pomo.start": {"ru": "Старт", "en": "Start"},
    "pomo.pause": {"ru": "Пауза", "en": "Pause"},
    "pomo.start.tip": {
        "ru": "Начать отсчёт (или поставить на паузу). В конце фазы "
              "таймер подскажет звуком и всплывающей подсказкой.",
        "en": "Start the countdown (or pause it). At the end of a "
              "phase the timer will signal with a sound and a toast.",
    },
    "pomo.reset": {"ru": "Сброс", "en": "Reset"},
    "pomo.reset.tip": {
        "ru": "Вернуть текущую фазу к полной длительности и "
              "остановить отсчёт.",
        "en": "Return the current phase to its full length and stop "
              "the countdown.",
    },
    "pomo.skip": {"ru": "Пропустить фазу", "en": "Skip phase"},
    "pomo.skip.tip": {
        "ru": "Сразу перейти к следующей фазе. Пропущенная работа "
              "в счёт помидоров не идёт. С паузы следующая фаза "
              "ждёт «Старт».",
        "en": "Jump to the next phase at once. Skipped work does not "
              "count toward pomodoros. When paused, the next phase "
              "waits for Start.",
    },
    "pomo.interrupt": {"ru": "Отвлечение", "en": "Distraction"},
    "pomo.interrupt.tip": {
        "ru": "Записать, что отвлекло от работы: причина попадёт "
              "в журнал сессии и в итоговый отчёт.",
        "en": "Note what pulled you away from writing: the reason goes "
              "into the session journal and the final summary.",
    },
    "pomo.report": {"ru": "Итог сессии", "en": "Session summary"},
    "pomo.report.tip": {
        "ru": "Завершить сессию и показать итог: помидоры, "
              "задача, отвлечения, журнал. Таймер останавливается.",
        "en": "Finish the session and show the summary: pomodoros, "
              "task, distractions, journal. The timer stops.",
    },
    "pomo.section.today": {
        "ru": "2. Сегодня", "en": "2. Today",
    },
    "pomo.today.subtitle": {
        "ru": "в полночь счётчики начинаются с нуля",
        "en": "counters start from zero at midnight",
    },
    "pomo.zero": {"ru": "Обнулить счётчик", "en": "Zero the counters"},
    "pomo.zero.tip": {
        "ru": "Сбросить дневные помидоры и чистое время работы. "
              "Сам таймер не трогается.",
        "en": "Reset today's pomodoros and pure writing time. The "
              "timer itself is not touched.",
    },
    "pomo.phase.work": {"ru": "Работа", "en": "Work"},
    "pomo.phase.short": {"ru": "Короткий перерыв", "en": "Short break"},
    "pomo.phase.long": {"ru": "Длинный перерыв", "en": "Long break"},
    "pomo.state.running": {"ru": "идёт", "en": "running"},
    "pomo.state.ready": {"ru": "готова к старту", "en": "ready to start"},
    "pomo.state.paused": {"ru": "пауза", "en": "paused"},
    "pomo.series": {
        "ru": "Серия: {x} из {y} помидоров",
        "en": "Series: {x} of {y} pomodoros",
    },
    "pomo.today.done": {
        "ru": "Помидоров сегодня: {n}",
        "en": "Pomodoros today: {n}",
    },
    "pomo.today.total": {
        "ru": "Чистое время работы: {t}",
        "en": "Pure writing time: {t}",
    },
    "pomo.fmt.min": {"ru": "{m} мин", "en": "{m} min"},
    "pomo.fmt.hmin": {"ru": "{h} ч {m} мин", "en": "{h} h {m} min"},
    "pomo.interrupt.title": {
        "ru": "Помодоро — отвлечение", "en": "Pomodoro — distraction",
    },
    "pomo.interrupt.prompt": {
        "ru": "Что отвлекло? (Enter — записать, Esc — отмена)",
        "en": "What distracted you? (Enter — save, Esc — cancel)",
    },
    "pomo.notify.end": {
        "ru": "{title} — время вышло", "en": "{title} — time is up",
    },
    "pomo.report.done": {
        "ru": "Сессия завершена — итог на экране",
        "en": "Session finished — the summary is on screen",
    },
    "pomo.report.title": {
        "ru": "Помодоро — итог сессии",
        "en": "Pomodoro — session summary",
    },
    "pomo.close": {"ru": "Закрыть", "en": "Close"},
}

STRINGS.update(_SETTINGS_3)
STRINGS.update(_POMODORO)

# Вкладка «Чистка» — полный заход (03.12, docs/LOC_PLAN.md): помощь,
# шесть секций, поля и галочки с подсказками, кнопки, статичные
# подсказки-абзацы и журнальные ответы вкладки на пустой ввод.
# Терминология — по README.en.md (ANTIRESONANCE, clichés, typography).
_CLEAN = {
    "clean.help": {
        "ru": "Как это работает:\n"
              "• Чистка эмодзи — удаляет эмодзи и текстовые смайлы из "
              ".txt/.md/.docx. Шахматы, ноты, масти карт и Mac-символы "
              "НЕ трогаются.\n"
              "• Чистка мусора — удаляет служебный мусор и CJK-символы "
              "(китайские/японские) из .txt/.md по белому списку "
              "разрешённых символов.\n"
              "• Эмодзи → SVG-иконки — заменяет эмодзи-иконки интерфейса "
              "на векторные SVG в html-файлах (вид одинаковый на любой "
              "системе).\n"
              "• Чистка разделителей — убирает строки-отбойники из "
              "повторяющихся символов (///// ***** ====== ———), к тексту "
              "они отношения не имеют.\n"
              "Инструменты стиля рукописи (АНТИРЕШИМОСТЬ, штампы, "
              "стилистика, статистика, ё/е, типографика) — на вкладке "
              "«Писателям».\n"
              "Безопасность: по умолчанию всё в режиме dry-run (только "
              "отчёт). Чтобы реально изменить файлы — снимите dry-run / "
              "поставьте «Применить». С бэкапом (.bak рядом с файлом) "
              "всегда можно откатить.",
        "en": "How it works:\n"
              "• Emoji clean — removes emoji and text emoticons from "
              ".txt/.md/.docx. Chess pieces, musical notes, card suits "
              "and Mac symbols are NOT touched.\n"
              "• Garbage clean — removes service garbage and CJK "
              "characters (Chinese/Japanese) from .txt/.md against the "
              "whitelist of allowed characters.\n"
              "• Emoji → SVG icons — replaces interface emoji icons with "
              "vector SVG in html files (the look is identical on any "
              "system).\n"
              "• Separator clean — removes fence lines made of repeated "
              "characters (///// ***** ====== ———); they have nothing to "
              "do with the text.\n"
              "Manuscript style tools (ANTIRESONANCE, clichés, "
              "stylistics, statistics, Ё/Е, typography) live on the "
              "Writers tab.\n"
              "Safety: everything is dry-run (report only) by default. "
              "To actually change files — untick dry-run / tick Apply. "
              "With a backup (.bak next to the file) you can always "
              "roll back.",
    },
    "clean.section.emoji": {
        "ru": "1. Чистка эмодзи и смайлов",
        "en": "1. Emoji and smiley clean",
    },
    "clean.fmt.word": {
        "ru": "форматы: .txt, .md, .docx (Word)",
        "en": "formats: .txt, .md, .docx (Word)",
    },
    "clean.fmt.md": {
        "ru": "форматы: .txt, .md (только заметки)",
        "en": "formats: .txt, .md (notes only)",
    },
    "clean.fmt.html": {
        "ru": "форматы: .html (иконки интерфейса)",
        "en": "formats: .html (interface icons)",
    },
    "clean.path.both": {"ru": "Папка или файл:", "en": "Folder or file:"},
    "clean.path.folder": {"ru": "Папка:", "en": "Folder:"},
    "clean.tip.path_any": {
        "ru": "Можно выбрать как папку (обработаются все txt/md/docx "
              "внутри), так и один файл.",
        "en": "Pick either a folder (every txt/md/docx inside is "
              "processed) or a single file.",
    },
    "clean.tip.path_folder": {
        "ru": "Папка с txt/md файлами. Обход рекурсивный.",
        "en": "A folder with txt/md files. The walk is recursive.",
    },
    "clean.tip.file_or_folder": {
        "ru": "Папка (обход рекурсивный) или один файл .md/.txt/.docx.",
        "en": "A folder (recursive walk) or a single .md/.txt/.docx "
              "file.",
    },
    "clean.tip.path_utf8": {
        "ru": "Старые файлы (koi8-r, cp1251…) перекодируются в UTF-8. "
              ".docx — это zip, к нему не применяется.",
        "en": "Old files (koi8-r, cp1251…) are converted to UTF-8. "
              ".docx is a zip and is not touched.",
    },
    "clean.tip.path_icons": {
        "ru": "HTML-файл или папка с html-файлами (обход рекурсивный).",
        "en": "An html file or a folder with html files (recursive "
              "walk).",
    },
    "clean.c.dry": {"ru": "Только отчёт (dry-run)",
                    "en": "Report only (dry-run)"},
    "clean.tip.dry": {
        "ru": "Файлы не изменяются, показывается, что было бы удалено.",
        "en": "Files are not changed; the report shows what would be "
              "removed.",
    },
    "clean.c.bak": {"ru": "Бэкап .bak", "en": ".bak backup"},
    "clean.tip.bak": {
        "ru": "Перед изменением рядом с файлом создаётся копия "
              "<имя>.bak. Откат — кнопкой ниже.",
        "en": "Before changing a file, a <name>.bak copy is created "
              "next to it. Roll back with the checkbox below.",
    },
    "clean.c.res": {"ru": "Вернуть .bak", "en": "Restore .bak"},
    "clean.tip.res": {
        "ru": "Откат: вернуть содержимое из копий .bak. Сами копии "
              "не удаляются.",
        "en": "Roll back: restore the content from .bak copies. The "
              "copies themselves are not deleted.",
    },
    "clean.b.emoji": {"ru": "Запустить чистку эмодзи",
                      "en": "Run emoji clean"},
    "clean.tip.emoji": {
        "ru": "Удаляет эмодзи и текстовые смайлы. Шахматы, ноты "
              "и масти карт не трогаются.",
        "en": "Removes emoji and text emoticons. Chess pieces, notes "
              "and card suits are not touched.",
    },
    "clean.c.invisible": {"ru": "Невидимые символы",
                          "en": "Invisible characters"},
    "clean.tip.invisible": {
        "ru": "Нулевые символы, двунаправленные метки, теги-водяные "
              "знаки ИИ, мягкий перенос — чистятся и в код-блоках.",
        "en": "Zero-width characters, bidirectional marks, AI watermark "
              "tag characters, soft hyphens — cleaned even inside code "
              "blocks.",
    },
    "clean.c.ws": {"ru": "Пробелы и табы", "en": "Spaces and tabs"},
    "clean.tip.ws": {
        "ru": "Табы между словами - один пробел, необычные "
              "unicode-пробелы - обычный. Отступы и код не трогаются.",
        "en": "Tabs between words become one space, unusual unicode "
              "spaces become a regular one. Indents and code are not "
              "touched.",
    },
    "clean.b.ai": {"ru": "Следы ИИ (отчёт)", "en": "AI traces (report)"},
    "clean.tip.ai": {
        "ru": "Только чтение: невидимые символы, слова с подменой "
              "алфавита (латиница/кириллица), в docx - скрытый и "
              "белый текст. Файлы не меняются.",
        "en": "Read-only: invisible characters, mixed-alphabet words "
              "(Latin/Cyrillic), hidden and white text in docx. Files "
              "are not changed.",
    },
    "clean.section.garbage": {
        "ru": "2. Чистка мусора и CJK-символов",
        "en": "2. Garbage and CJK clean",
    },
    "clean.c.fix": {"ru": "Применить изменения (--fix)",
                    "en": "Apply changes (--fix)"},
    "clean.tip.fix": {
        "ru": "Без галочки — только отчёт. С галочкой — реально "
              "чистит, создавая .bak бэкапы.",
        "en": "Unchecked — report only. Checked — actually cleans, "
              "creating .bak backups.",
    },
    "clean.hint.report_only": {
        "ru": "Без галочки — только отчёт (что было бы удалено), файлы "
              "не меняются.",
        "en": "Unchecked — report only (what would be removed); files "
              "are not changed.",
    },
    "clean.b.garbage": {"ru": "Запустить чистку мусора",
                        "en": "Run garbage clean"},
    "clean.tip.garbage": {
        "ru": "Удаляет служебный мусор и CJK-символы по белому списку "
              "разрешённых.",
        "en": "Removes service garbage and CJK characters against the "
              "whitelist of allowed ones.",
    },
    "clean.section.ws": {
        "ru": "3. Чистка пробелов и пустых строк",
        "en": "3. Whitespace and blank lines clean",
    },
    "clean.c.apply": {"ru": "Применить изменения", "en": "Apply changes"},
    "clean.tip.apply_plain": {
        "ru": "Без галочки — dry-run (только отчёт). С галочкой — "
              "реально правит, создавая .bak рядом с файлом.",
        "en": "Unchecked — dry-run (report only). Checked — actually "
              "edits, creating a .bak next to the file.",
    },
    "clean.c.keep_breaks": {"ru": "Сохранять переносы (2 пробела)",
                            "en": "Keep line breaks (2 spaces)"},
    "clean.tip.keep_breaks": {
        "ru": "Markdown-перенос строки — два пробела в конце строки. "
              "Без галочки они удаляются как обычные пробелы.",
        "en": "A Markdown line break is two spaces at the end of a "
              "line. Unchecked, they are removed as ordinary spaces.",
    },
    "clean.hint.ws": {
        "ru": "Убирает: пробелы/табы в конце строк, лишние пустые строки "
              "(оставляет одну между абзацами), пустые строки в начале "
              "файла. Блоки кода ``` не трогаются. В docx правится "
              "только текст — форматирование (жирный, курсив, таблицы) "
              "сохраняется.",
        "en": "Removes: spaces/tabs at the ends of lines, extra blank "
              "lines (keeps one between paragraphs), blank lines at the "
              "start of a file. ``` code blocks are not touched. In "
              "docx only the text is edited — formatting (bold, "
              "italics, tables) is preserved.",
    },
    "clean.b.ws": {"ru": "Запустить чистку пробелов",
                   "en": "Run whitespace clean"},
    "clean.tip.ws_run": {
        "ru": "Хвосты пробелов, табы, лишние пустые строки. "
              "Код-блоки не трогаются.",
        "en": "Trailing spaces, tabs, extra blank lines. Code blocks "
              "are not touched.",
    },
    "clean.section.utf8": {
        "ru": "4. Кодировки: приведение к UTF-8",
        "en": "4. Encodings: convert to UTF-8",
    },
    "clean.tip.utf8_fix": {
        "ru": "Без галочки — отчёт «в какой кодировке что». С галочкой — "
              "перекодирует (с .bak).",
        "en": "Unchecked — a report of which file is in which encoding. "
              "Checked — converts (with .bak).",
    },
    "clean.b.utf8": {"ru": "Проверить кодировки", "en": "Check encodings"},
    "clean.tip.utf8": {
        "ru": "Покажет, какие файлы не в UTF-8; с галочкой «Применить» — "
              "перекодирует (koi8-r, cp1251 и т.п.).",
        "en": "Shows which files are not in UTF-8; with Apply checked — "
              "converts them (koi8-r, cp1251 and the like).",
    },
    "clean.section.icons": {
        "ru": "5. Эмодзи → SVG-иконки в интерфейсе",
        "en": "5. Emoji → SVG icons in the interface",
    },
    "clean.tip.icons_fix": {
        "ru": "Без галочки — отчёт: какие файлы и сколько иконок будут "
              "заменены. С галочкой — замена, копия .bak рядом с файлом.",
        "en": "Unchecked — a report: which files and how many icons "
              "would be replaced. Checked — replacement, a .bak copy "
              "next to the file.",
    },
    "clean.c.no_bak": {"ru": "Без бэкапа .bak", "en": "No .bak backup"},
    "clean.tip.no_bak": {
        "ru": "Для папок под git: копии .bak не создаются. Внимание: "
              "без бэкапа откатить замену нечем.",
        "en": "For git-tracked folders: no .bak copies are created. "
              "Warning: without a backup there is nothing to roll the "
              "replacement back with.",
    },
    "clean.hint.icons": {
        "ru": "Эмодзи-иконки интерфейса (💰 ❤️ ⏩ 🔊 …) заменяются на "
              "векторные SVG: вид одинаковый на любой системе и не "
              "зависит от шрифтов эмодзи. Повторный запуск безопасен — "
              "уже обработанные файлы пропускаются. Свой набор замен — "
              "ключ --map в командной строке.",
        "en": "Interface emoji icons (💰 ❤️ ⏩ 🔊 …) are replaced with "
              "vector SVG: the look is identical on any system and does "
              "not depend on emoji fonts. A second run is safe — already "
              "processed files are skipped. Your own replacement set — "
              "the --map key on the command line.",
    },
    "clean.b.icons": {"ru": "Заменить иконки", "en": "Replace icons"},
    "clean.tip.icons": {
        "ru": "Эмодзи-иконки → SVG в html. Dry-run по умолчанию, "
              "с галочкой «Применить» — замена с .bak.",
        "en": "Emoji icons → SVG in html. Dry-run by default; with "
              "Apply checked — replacement with .bak.",
    },
    "clean.section.sep": {
        "ru": "6. Чистка мусорных разделителей",
        "en": "6. Junk separator clean",
    },
    "clean.tip.sep_fix": {
        "ru": "Без галочки — dry-run (только отчёт). С галочкой — "
              "реально чистит, создавая .bak рядом с файлом.",
        "en": "Unchecked — dry-run (report only). Checked — actually "
              "cleans, creating a .bak next to the file.",
    },
    "clean.e.min": {"ru": "Минимальная серия:", "en": "Minimum run:"},
    "clean.tip.min": {
        "ru": "Сколько одинаковых символов подряд считать разделителем. "
              "Пусто — 3 (по умолчанию).",
        "en": "How many identical characters in a row make a separator. "
              "Empty — 3 (the default).",
    },
    "clean.e.syms": {"ru": "Символы разделителей:",
                     "en": "Separator characters:"},
    "clean.tip.syms": {
        "ru": "Из каких символов может состоять строка-разделитель. "
              "Пусто — набор по умолчанию.",
        "en": "Which characters a separator line may consist of. "
              "Empty — the default set.",
    },
    "clean.hint.sep": {
        "ru": "Убирает строки-отбойники из повторяющихся символов: "
              "/////, *****, ======, ———, * * *. Frontmatter, код-блоки, "
              "заголовки из решёток и таблицы не трогаются. На месте "
              "разделителя остаётся пустая строка — текст не склеивается.",
        "en": "Removes fence lines of repeated characters: /////, "
              "*****, ======, ———, * * *. Frontmatter, code blocks, "
              "hash headings and tables are not touched. An empty line "
              "stays where the separator was — the text does not glue "
              "together.",
    },
    "clean.b.sep": {"ru": "Запустить чистку разделителей",
                    "en": "Run separator clean"},
    "clean.tip.sep": {
        "ru": "Строки из повторяющихся символов (///// ***** ======). "
              "Dry-run по умолчанию, с галочкой «Применить» — "
              "правка с .bak.",
        "en": "Lines of repeated characters (///// ***** ======). "
              "Dry-run by default; with Apply checked — editing with "
              ".bak.",
    },
    "clean.log.no_input": {
        "ru": "Укажите папку или файл.\n",
        "en": "Specify a folder or a file.\n",
    },
    "clean.log.no_folder": {
        "ru": "Укажите папку.\n",
        "en": "Specify a folder.\n",
    },
    "clean.log.min_int": {
        "ru": "Минимальная серия — целое число, например 3.\n",
        "en": "The minimum run must be an integer, for example 3.\n",
    },
}

STRINGS.update(_CLEAN)

# Вкладка «Замены» — полный заход (03.12, docs/LOC_PLAN.md): помощь,
# четыре секции md_replace/спецрежимы/char_search/refile, поля и
# галочки с подсказками, кнопки, журнальные ответы на пустой ввод.
# Примеры-имена (Кайзо/Кайдзо) остаются как есть — это данные.
_REPLACE = {
    "replace.help": {
        "ru": "Как это работает:\n"
              "• Замена текста — массово заменяет текст во всех "
              ".md/.txt/.docx файлах хранилища. Типичный случай: "
              "переименовали персонажа — замените старое имя на новое "
              "везде. В docx правится только текст, форматирование "
              "сохраняется.\n"
              "• Спецрежимы — диагностика и починка проблемных символов "
              "и кодировки (fix-encoding работает для .md/.txt; docx — "
              "это zip, кодировка файла к нему неприменима).\n"
              "• Имена персонажей — проверка по реестру characters.yaml "
              "(старые имена, опечатки) и авто-замена старых на текущие.\n"
              "• Regex по папке — замена по регулярному выражению в "
              "любых файлах (docx подключается только явно: расширение "
              "docx в поле «Расширения»).\n"
              "Безопасность: по умолчанию dry-run (покажет, что "
              "заменится). Реальная замена — только с чекбоксом "
              "«Применить». Бэкап создаётся автоматически в "
              "md_replace_backups внутри хранилища.",
        "en": "How it works:\n"
              "• Text replace — mass-replaces text across all "
              ".md/.txt/.docx files of the vault. The typical case: a "
              "character was renamed — replace the old name with the "
              "new one everywhere. In docx only the text is edited, "
              "formatting is preserved.\n"
              "• Special modes — diagnostics and repair of problem "
              "characters and encodings (fix-encoding works for "
              ".md/.txt; docx is a zip, a file encoding does not apply "
              "to it).\n"
              "• Character names — a check against the characters.yaml "
              "registry (old names, typos) and auto-replacement of old "
              "names with current ones.\n"
              "• Regex in a folder — replace by regular expression in "
              "any files (docx is included only explicitly: the docx "
              "extension in the Extensions field).\n"
              "Safety: dry-run by default (shows what would be "
              "replaced). A real replacement only with the Apply "
              "checkbox. A backup is created automatically in "
              "md_replace_backups inside the vault.",
    },
    "replace.section.md": {
        "ru": "1. Замена текста (md_replace)",
        "en": "1. Text replace (md_replace)",
    },
    "replace.fmt.word": {
        "ru": "форматы: .md, .txt, .docx (Word)",
        "en": "formats: .md, .txt, .docx (Word)",
    },
    "replace.fmt.custom": {
        "ru": "форматы: настраиваются (--exts)",
        "en": "formats: configurable (--exts)",
    },
    "replace.path.vault": {"ru": "Хранилище (vault):", "en": "Vault:"},
    "replace.tip.vault": {
        "ru": "Папка хранилища (обход по всем .md/.txt/.docx внутри) "
              "или один файл.",
        "en": "The vault folder (walking all .md/.txt/.docx inside) or "
              "a single file.",
    },
    "replace.tip.vault_shared": {
        "ru": "Тот же vault, что и выше (общее поле). Можно папку или "
              "один файл.",
        "en": "The same vault as above (a shared field). A folder or a "
              "single file.",
    },
    "replace.tip.cs_vault": {
        "ru": "Папка хранилища или один файл (.md/.txt/.docx) для "
              "проверки имён.",
        "en": "The vault folder or a single file (.md/.txt/.docx) for "
              "the name check.",
    },
    "replace.path.both": {"ru": "Папка или файл:", "en": "Folder or file:"},
    "replace.tip.rf_path": {
        "ru": "Папка (обход рекурсивный) или один файл.",
        "en": "A folder (recursive walk) or a single file.",
    },
    "replace.e.find": {"ru": "Найти:", "en": "Find:"},
    "replace.tip.find": {
        "ru": "Текст или регулярное выражение (с галочкой Regex).",
        "en": "Text or a regular expression (with Regex ticked).",
    },
    "replace.e.repl": {"ru": "Заменить на:", "en": "Replace with:"},
    "replace.tip.repl": {
        "ru": "Новый текст. Пусто = просто удалить найденное.",
        "en": "The new text. Empty = just remove what was found.",
    },
    "replace.c.regex": {"ru": "Regex (паттерн)", "en": "Regex (pattern)"},
    "replace.tip.regex": {
        "ru": "Искать по регулярному выражению, например "
              "\\d{2}\\.\\d{2}\\.\\d{4} — любая дата.",
        "en": "Search by regular expression, for example "
              "\\d{2}\\.\\d{2}\\.\\d{4} — any date.",
    },
    "replace.c.apply": {"ru": "Применить изменения", "en": "Apply changes"},
    "replace.tip.apply": {
        "ru": "Без галочки — dry-run. С галочкой — реально заменяет "
              "(бэкап создаётся автоматически).",
        "en": "Unchecked — dry-run. Checked — actually replaces (a "
              "backup is created automatically).",
    },
    "replace.tip.rf_apply": {
        "ru": "Без галочки — dry-run. С галочкой — реально меняет "
              "файлы.",
        "en": "Unchecked — dry-run. Checked — actually changes files.",
    },
    "replace.c.nobak": {"ru": "Без бэкапа", "en": "No backup"},
    "replace.tip.nobak": {
        "ru": "Не создавать бэкап. Не рекомендуется.",
        "en": "Do not create a backup. Not recommended.",
    },
    "replace.b.md": {"ru": "Заменить", "en": "Replace"},
    "replace.tip.md": {
        "ru": "Массовая замена по всем .md/.txt/.docx. Без «Применить» — "
              "только отчёт.",
        "en": "Mass replacement across all .md/.txt/.docx. Without "
              "Apply — report only.",
    },
    "replace.section.spec": {
        "ru": "2. Спецрежимы md_replace (диагностика и починка)",
        "en": "2. md_replace special modes (diagnostics and repair)",
    },
    "replace.b.find_bad": {"ru": "Найти проблемные символы",
                           "en": "Find problem characters"},
    "replace.tip.find_bad": {
        "ru": "Показать все подозрительные unicode-символы в .md файлах "
              "(битые кавычки, невидимые символы и т.п.). Ничего "
              "не меняет.",
        "en": "Show all suspicious unicode characters in .md files "
              "(broken quotes, invisible characters and so on). Changes "
              "nothing.",
    },
    "replace.b.fix_utf8": {"ru": "Починить UTF-8", "en": "Fix UTF-8"},
    "replace.tip.fix_utf8": {
        "ru": "Пересохранить файлы в нормальную кодировку UTF-8. "
              "С «Применить» — реально исправляет, с бэкапом.",
        "en": "Re-save the files into proper UTF-8 encoding. With "
              "Apply — actually repairs, with a backup.",
    },
    "replace.b.strip": {"ru": "Вырезать мусор", "en": "Strip junk"},
    "replace.tip.strip": {
        "ru": "Удалить мусорные unicode-символы из .md файлов. "
              "С «Применить» — реально вырезает, с бэкапом.",
        "en": "Remove junk unicode characters from .md files. With "
              "Apply — actually strips them, with a backup.",
    },
    "replace.c.spec": {"ru": "Применить", "en": "Apply"},
    "replace.tip.spec": {
        "ru": "Без галочки — только отчёт. С галочкой — реально "
              "исправляет.",
        "en": "Unchecked — report only. Checked — actually repairs.",
    },
    "replace.section.cs": {
        "ru": "3. Имена персонажей по реестру (char_search)",
        "en": "3. Character names by registry (char_search)",
    },
    "replace.e.cs_char": {"ru": "Персонаж:", "en": "Character:"},
    "replace.ph.all": {"ru": "пусто = все", "en": "empty = all"},
    "replace.tip.cs_char": {
        "ru": "Имя одного персонажа для проверки. Пусто = проверить "
              "всех из реестра.",
        "en": "The name of one character to check. Empty = check "
              "everyone from the registry.",
    },
    "replace.c.cs_fix": {"ru": "Исправить старые имена (--fix)",
                         "en": "Fix old names (--fix)"},
    "replace.tip.cs_fix": {
        "ru": "Без галочки — только отчёт. С галочкой — заменяет старые "
              "имена на текущие (с бэкапом).",
        "en": "Unchecked — report only. Checked — replaces old names "
              "with current ones (with a backup).",
    },
    "replace.e.word_bad": {"ru": "Слово (неверно):",
                           "en": "Word (incorrect):"},
    "replace.tip.word_bad": {
        "ru": "Найденное слово для замены: опечатка или старое имя. "
              "Заменяется ТОЛЬКО оно.",
        "en": "The found word to replace: a typo or an old name. ONLY "
              "that word is replaced.",
    },
    "replace.tip.word_good": {
        "ru": "Правильное написание.",
        "en": "The correct spelling.",
    },
    "replace.c.dry": {"ru": "Только отчёт (dry-run)",
                      "en": "Report only (dry-run)"},
    "replace.tip.fw_dry": {
        "ru": "С галочкой — показать что заменится. Без — реально "
              "заменить (с бэкапом).",
        "en": "Checked — show what would be replaced. Unchecked — "
              "actually replace (with a backup).",
    },
    "replace.b.cs": {"ru": "Проверить", "en": "Check"},
    "replace.tip.cs": {
        "ru": "Ищет формы персонажа по реестру characters.yaml "
              "(у внешнего скрипта).",
        "en": "Searches the character's forms against the "
              "characters.yaml registry (kept by the external script).",
    },
    "replace.b.fix_word": {"ru": "Заменить слово", "en": "Replace word"},
    "replace.tip.fix_word": {
        "ru": "Точечная замена одного слова по всем .md/.txt/.docx "
              "хранилища.",
        "en": "A targeted replacement of one word across all "
              ".md/.txt/.docx of the vault.",
    },
    "replace.section.rf": {
        "ru": "4. Regex-замена по папке (refile)",
        "en": "4. Regex replace in a folder (refile)",
    },
    "replace.e.pattern": {"ru": "Паттерн (regex):", "en": "Pattern (regex):"},
    "replace.tip.pattern": {
        "ru": "Регулярное выражение. Пример: \\bИван\\b — слово Иван "
              "целиком.",
        "en": "A regular expression. Example: \\bIvan\\b — the word "
              "Ivan as a whole.",
    },
    "replace.e.replacement": {"ru": "Замена:", "en": "Replacement:"},
    "replace.tip.replacement": {
        "ru": "Чем заменить. Пусто = удалить.",
        "en": "What to replace with. Empty = remove.",
    },
    "replace.e.exts": {"ru": "Расширения:", "en": "Extensions:"},
    "replace.tip.exts": {
        "ru": "Какие файлы обрабатывать. Через пробел: md txt py js",
        "en": "Which files to process. Space-separated: md txt py js",
    },
    "replace.b.run": {"ru": "Запустить", "en": "Run"},
    "replace.tip.run": {
        "ru": "Regex-замена по файлам с выбранными расширениями. "
              "Без «Применить» — только отчёт.",
        "en": "Regex replacement in files with the chosen extensions. "
              "Without Apply — report only.",
    },
    "replace.log.vault_old": {
        "ru": "Укажите хранилище и текст «Найти».\n",
        "en": "Specify the vault and the Find text.\n",
    },
    "replace.log.vault": {
        "ru": "Укажите хранилище.\n",
        "en": "Specify the vault.\n",
    },
    "replace.log.words": {
        "ru": "Укажите «Слово (неверно)» и «Заменить на».\n",
        "en": "Specify Word (incorrect) and Replace with.\n",
    },
    "replace.log.folder_pattern": {
        "ru": "Укажите папку и паттерн.\n",
        "en": "Specify the folder and the pattern.\n",
    },
}

STRINGS.update(_REPLACE)

# Вкладка «Хранилище» — полный заход (03.12, docs/LOC_PLAN.md): помощь,
# секция vault с пятью проверками, валидатор Obsidian, поиск иероглифов.
# Кнопка «Orphans» двуязычна по построению — остаётся литералом.
_VAULT = {
    "vault.help": {
        "ru": "Как это работает:\n"
              "Укажите папку хранилища (vault) — инструмент обойдёт все "
              ".md/.txt/.docx файлы внутри.\n"
              "• Orphans — заметки, на которые никто не ссылается и "
              "которые сами ни на кого не ссылаются (одиночки, возможно "
              "забыты).\n"
              "• Битые ссылки — ссылки [[вот так]], ведущие на "
              "несуществующую заметку.\n"
              "• Дубликаты — заметки с очень похожим содержимым или "
              "почти одинаковым именем — кандидаты на слияние (ищутся и "
              "в Word-файлах .docx).\n"
              "• Целостность — пустые файлы, битая кодировка, "
              "незакрытый frontmatter, отсутствие заголовка.\n"
              "• Валидатор Obsidian — всё то, что Obsidian молча ломает "
              "при чтении: таблицы, заголовки, теги, ссылки, code fence. "
              "По умолчанию только читает; галочка «Исправить "
              "однозначное» включает запись с бэкапом .bak.\n"
              "• Иероглифы — китайские знаки, японские азбуки, мойбейк "
              "и невидимые символы: частая порча текста после языковых "
              "моделей.\n"
              "Все проверки, кроме «Исправить однозначное», ТОЛЬКО "
              "читают файлы.",
        "en": "How it works:\n"
              "Point at the vault folder — the tool walks every "
              ".md/.txt/.docx file inside.\n"
              "• Orphans — notes nobody links to and that link to "
              "nobody themselves (loners, possibly forgotten).\n"
              "• Broken links — [[links like this]] pointing to a note "
              "that does not exist.\n"
              "• Duplicates — notes with very similar content or almost "
              "identical names — merge candidates (also searched in "
              "Word .docx files).\n"
              "• Integrity — empty files, broken encoding, unclosed "
              "frontmatter, a missing heading.\n"
              "• Obsidian validator — everything Obsidian silently "
              "breaks when reading: tables, headings, tags, links, code "
              "fence. Read-only by default; the Fix the unambiguous "
              "checkbox enables writing with a .bak backup.\n"
              "• CJK — Chinese characters, Japanese kana, mojibake and "
              "invisible characters: a frequent corruption of text "
              "after language models.\n"
              "All checks except Fix the unambiguous ONLY read files.",
    },
    "vault.section.vault": {"ru": "Хранилище (vault)", "en": "Vault"},
    "vault.fmt.md": {
        "ru": "форматы: заметки .md; дубликаты — и .docx",
        "en": "formats: .md notes; duplicates — also .docx",
    },
    "vault.fmt.obs": {
        "ru": "форматы: .md (заметки Obsidian)",
        "en": "formats: .md (Obsidian notes)",
    },
    "vault.fmt.word": {
        "ru": "форматы: .md, .txt, .docx (Word)",
        "en": "formats: .md, .txt, .docx (Word)",
    },
    "vault.path.folder": {"ru": "Папка vault:", "en": "Vault folder:"},
    "vault.path.both": {"ru": "Папка или файл:", "en": "Folder or file:"},
    "vault.tip.vault": {
        "ru": "Обычно это папка хранилища Obsidian (например Daro "
              "Coding) — обход рекурсивный. Но можно выбрать и один .md "
              "файл — инструмент проверит только его.",
        "en": "Usually this is the Obsidian vault folder (for example "
              "Daro Coding) — the walk is recursive. But you can pick a "
              "single .md file — the tool will check only it.",
    },
    "vault.tip.broken": {
        "ru": "Ссылки [[такие]], ведущие на несуществующие заметки.",
        "en": "[[Links like this]] pointing to notes that do not "
              "exist.",
    },
    "vault.tip.orphans": {
        "ru": "Заметки без входящих и исходящих ссылок.",
        "en": "Notes with no incoming and no outgoing links.",
    },
    "vault.b.broken": {"ru": "Битые ссылки", "en": "Broken links"},
    "vault.b.merge": {"ru": "Дубликаты", "en": "Duplicates"},
    "vault.tip.merge": {
        "ru": "Похожие заметки (.md/.txt/.docx) — кандидаты на слияние.",
        "en": "Similar notes (.md/.txt/.docx) — merge candidates.",
    },
    "vault.b.integrity": {"ru": "Целостность", "en": "Integrity"},
    "vault.tip.integrity": {
        "ru": "Пустые файлы, битый UTF-8, незакрытый frontmatter, "
              "отсутствие заголовка ##. Только чтение.",
        "en": "Empty files, broken UTF-8, unclosed frontmatter, a "
              "missing ## heading. Read-only.",
    },
    "vault.b.all": {"ru": "Проверить всё (6 проверок)",
                    "en": "Check all (6 checks)"},
    "vault.tip.all": {
        "ru": "валидатор Obsidian → иероглифы → целостность → дубликаты "
              "→ штампы ИИ (скан) → АНТИРЕШИМОСТЬ (скан, без зачистки). "
              "Только чтение, сводка в журнале. Серьёзные находки "
              "(валидатор, иероглифы, целостность) — статус «есть "
              "замечания».",
        "en": "Obsidian validator → CJK → integrity → duplicates → AI "
              "clichés (scan) → ANTIRESONANCE (scan, no cleanup). "
              "Read-only, a summary in the journal. Serious findings "
              "(validator, CJK, integrity) — the «has remarks» status.",
    },
    "vault.c.save_report": {"ru": "Сохранять отчёт в папку отчётов",
                            "en": "Save the report to the reports folder"},
    "vault.tip.save_report": {
        "ru": "Кроме окна, отчёт будет записан в папку отчётов "
              "(по умолчанию reports/ внутри textools).",
        "en": "Besides the window, the report will be written to the "
              "reports folder (reports/ inside textools by default).",
    },
    "vault.tip.obs_report": {
        "ru": "Пишет полный отчёт со всеми замечаниями в папку отчётов "
              "(по умолчанию reports/).",
        "en": "Writes the full report with all remarks to the reports "
              "folder (reports/ by default).",
    },
    "vault.section.obs": {
        "ru": "Валидатор заметок Obsidian (obsidian-check)",
        "en": "Obsidian note validator (obsidian-check)",
    },
    "vault.tip.obs_path": {
        "ru": "Папка хранилища или одна заметка. Проверяет frontmatter, "
              "таблицы, заголовки, теги, ссылки и code fence.",
        "en": "The vault folder or a single note. Checks frontmatter, "
              "tables, headings, tags, links and the code fence.",
    },
    "vault.c.obs_fix": {"ru": "Исправить однозначное (--fix)",
                        "en": "Fix the unambiguous (--fix)"},
    "vault.tip.obs_fix": {
        "ru": "Правит только машинно-однозначное: кавычки в значениях "
              "frontmatter, '|' внутри `кода` в таблице, посимвольно "
              "разбитый текст. Перед записью создаётся .bak.",
        "en": "Fixes only what is machine-unambiguous: quotes in "
              "frontmatter values, '|' inside `code` in a table, text "
              "split character by character. A .bak is created before "
              "writing.",
    },
    "vault.b.obs": {"ru": "Проверить заметки", "en": "Check notes"},
    "vault.tip.obs": {
        "ru": "ERROR — Obsidian отрисует неверно или потеряет данные, "
              "WARN — сломана структура, INFO — косметика. Без галочки "
              "только читает.",
        "en": "ERROR — Obsidian will render it wrongly or lose data, "
              "WARN — the structure is broken, INFO — cosmetics. "
              "Unchecked, it only reads.",
    },
    "vault.section.cjk": {
        "ru": "Иероглифы и порча кодировки (find_cjk)",
        "en": "CJK and encoding corruption (find_cjk)",
    },
    "vault.tip.cjk_path": {
        "ru": "Проверяет .md/.txt/.json/.yaml на китайские иероглифы, "
              "японские и корейские азбуки, мойбейк, невидимые символы. "
              "Только чтение.",
        "en": "Checks .md/.txt/.json/.yaml for Chinese characters, "
              "Japanese and Korean kana, mojibake, invisible characters. "
              "Read-only.",
    },
    "vault.c.json": {"ru": "Сохранять полный отчёт в JSON",
                     "en": "Save the full report as JSON"},
    "vault.tip.json": {
        "ru": "JSON со всеми находками (файл, строка, колонка, код "
              "символа) в папке отчётов.",
        "en": "A JSON with all findings (file, line, column, character "
              "code) in the reports folder.",
    },
    "vault.b.cjk": {"ru": "Найти иероглифы", "en": "Find CJK"},
    "vault.tip.cjk": {
        "ru": "Иероглифы, мойбейк (UTF-8, прочитанный как "
              "latin-1/cp1251) и BOM внутри текста. Файлы не меняются.",
        "en": "CJK characters, mojibake (UTF-8 read as latin-1/cp1251) "
              "and a BOM inside the text. Files are not changed.",
    },
    "vault.log.vault": {
        "ru": "Укажите папку vault.\n",
        "en": "Specify the vault folder.\n",
    },
    "vault.log.obs": {
        "ru": "Укажите папку vault для проверки Obsidian.\n",
        "en": "Specify the vault folder for the Obsidian check.\n",
    },
    "vault.log.cjk": {
        "ru": "Укажите папку или файл для поиска иероглифов.\n",
        "en": "Specify a folder or file for the CJK search.\n",
    },
}

STRINGS.update(_VAULT)

# Вкладка «Имена персонажей» — полный заход (03.12, docs/LOC_PLAN.md):
# три шага (registry-builder / consistency / матрица), падежные формы,
# кандидаты → реестр, MOC-заметки, список персонажей. YAML-пример реестра
# остаётся литералом — это данные русской схемы, которую едят скрипты.
_NAMES = {
    "names.help": {
        "ru": "Как это работает:\n"
              "1) Registry-builder сканирует ваши тексты и находит "
              "повторяющиеся слова-кандидаты — это могут быть имена "
              "персонажей.\n"
              "2) Вы смотрите список, оставляете нужные и сохраняете их "
              "в «реестр» — это простой YAML-файл со списком имён (кто "
              "текущее имя, кто старые варианты).\n"
              "3) Consistency проверяет тексты по реестру: находит "
              "старые имена, опечатки и опасные формы (например, падежи "
              "старого имени).",
        "en": "How it works:\n"
              "1) Registry-builder scans your texts and finds repeated "
              "candidate words — these can be character names.\n"
              "2) You look through the list, keep the ones you need and "
              "save them into the «registry» — a plain YAML file with a "
              "list of names (which is the current name, which are the "
              "old variants).\n"
              "3) Consistency checks the texts against the registry: it "
              "finds old names, typos and dangerous forms (for example, "
              "cases of an old name).",
    },
    "names.section.registry": {
        "ru": "Реестр (YAML) — что это",
        "en": "The registry (YAML) — what it is",
    },
    "names.fmt.yaml": {"ru": "форматы: .yaml (реестр)",
                       "en": "formats: .yaml (the registry)"},
    "names.fmt.word": {
        "ru": "форматы: .md, .txt, .docx (Word)",
        "en": "formats: .md, .txt, .docx (Word)",
    },
    "names.fmt.obs": {"ru": "форматы: .md (заметки Obsidian)",
                      "en": "formats: .md (Obsidian notes)"},
    "names.fmt.all": {
        "ru": "форматы: .md, .txt, .docx (Word), .html",
        "en": "formats: .md, .txt, .docx (Word), .html",
    },
    "names.tip.registry0": {
        "ru": "Реестр — обычный текстовый файл .yaml со списком "
              "персонажей. Его создаёт registry-builder (кнопка ниже), "
              "а вы потом редактируете вручную в блокноте.",
        "en": "The registry is a plain .yaml text file with the list of "
              "characters. Registry-builder creates it (the button "
              "below), and you edit it by hand in a text editor later.",
    },
    "names.registry.note": {
        "ru": "Consistency читает этот файл и проверяет: нет ли в "
              "текстах старых имён и опечаток из реестра.",
        "en": "Consistency reads this file and checks whether the texts "
              "contain old names and typos from the registry.",
    },
    "names.section.step1": {
        "ru": "Шаг 1 — найти имена-кандидаты (registry-builder)",
        "en": "Step 1 — find name candidates (registry-builder)",
    },
    "names.path.texts": {"ru": "Тексты (папка):", "en": "Texts (folder):"},
    "names.tip.texts": {
        "ru": "Папка или файл .md/.txt/.docx, где искать имена.",
        "en": "A folder or .md/.txt/.docx file to search for names.",
    },
    "names.path.registry": {"ru": "Реестр (yaml):", "en": "Registry (yaml):"},
    "names.tip.registry_skip": {
        "ru": "Существующий реестр — его имена будут исключены из "
              "кандидатов. Можно не указывать.",
        "en": "An existing registry — its names will be excluded from "
              "the candidates. Optional.",
    },
    "names.tip.registry_ex": {
        "ru": "Файл реестра со списком персонажей (см. пример выше).",
        "en": "The registry file with the list of characters (see the "
              "example above).",
    },
    "names.tip.registry_same": {
        "ru": "Реестр персонажей (тот же, что в шаге 2).",
        "en": "The character registry (the same one as in step 2).",
    },
    "names.tip.registry_plain": {
        "ru": "Реестр персонажей.",
        "en": "The character registry.",
    },
    "names.tip.registry_main": {
        "ru": "Ваш основной реестр персонажей. Существующие имена "
              "не дублируются.",
        "en": "Your main character registry. Existing names are not "
              "duplicated.",
    },
    "names.path.out": {"ru": "Сохранить в:", "en": "Save to:"},
    "names.tip.out": {
        "ru": "Куда записать найденных кандидатов (yaml). Пусто = "
              "только показать в окне.",
        "en": "Where to write the found candidates (yaml). Empty = "
              "show them in the window only.",
    },
    "names.e.min": {"ru": "Мин. упоминаний:", "en": "Min. mentions:"},
    "names.tip.min": {
        "ru": "Слова, встречающиеся реже этого числа, не показываются. "
              "Для больших текстов ставьте 5–10, чтобы отсечь "
              "техно-лексикон (bass, serum, cyberpunk и т.п.).",
        "en": "Words occurring less often than this number are not "
              "shown. For long texts set 5–10 to cut off the tech "
              "lexicon (bass, serum, cyberpunk and so on).",
    },
    "names.hint.min": {
        "ru": "5–10 для больших текстов — меньше мусора",
        "en": "5–10 for long texts — less noise",
    },
    "names.b.builder": {"ru": "Найти кандидатов", "en": "Find candidates"},
    "names.tip.builder": {
        "ru": "Сканирует тексты и показывает слова-кандидаты в имена.",
        "en": "Scans the texts and shows candidate words for names.",
    },
    "names.section.step2": {
        "ru": "Шаг 2 — проверить тексты по реестру (consistency)",
        "en": "Step 2 — check texts against the registry (consistency)",
    },
    "names.tip.cons_input": {
        "ru": "Папка или файл (.md/.txt/.docx), где проверять имена.",
        "en": "A folder or file (.md/.txt/.docx) where to check names.",
    },
    "names.b.consistency": {"ru": "Проверить имена", "en": "Check names"},
    "names.tip.consistency": {
        "ru": "Проверяет тексты по реестру: старые имена, опечатки. "
              "Падежные формы находятся автоматически (pymorphy3).",
        "en": "Checks the texts against the registry: old names, "
              "typos. Case forms are found automatically (pymorphy3).",
    },
    "names.section.step3": {
        "ru": "Шаг 3 — матрица упоминаний (кто где встречается)",
        "en": "Step 3 — the mention matrix (who appears where)",
    },
    "names.tip.mat_input": {
        "ru": "Папка или файл, где считать упоминания.",
        "en": "A folder or file where to count mentions.",
    },
    "names.b.matrix": {"ru": "Построить матрицу", "en": "Build the matrix"},
    "names.tip.matrix": {
        "ru": "Таблица «персонаж × файл»: где и сколько раз упоминается "
              "каждый персонаж (включая падежи).",
        "en": "A «character × file» table: where and how many times "
              "each character is mentioned (cases included).",
    },
    "names.section.forms": {
        "ru": "Падежные формы реестра (pymorphy3)",
        "en": "Registry case forms (pymorphy3)",
    },
    "names.hint.forms": {
        "ru": "Показывает, каких падежных форм не хватает в реестре. "
              "Дописывает по кнопке ниже, с .bak-бэкапом.",
        "en": "Shows which case forms are missing in the registry. "
              "Fills them in with the button below, with a .bak backup.",
    },
    "names.c.fill": {"ru": "Дописать в реестр",
                     "en": "Fill into the registry"},
    "names.tip.fill": {
        "ru": "Не только показать, но и дописать формы в YAML (с .bak).",
        "en": "Not only show, but also write the forms into the YAML "
              "(with .bak).",
    },
    "names.b.forms": {"ru": "Показать недостающие падежи",
                      "en": "Show missing cases"},
    "names.tip.forms": {
        "ru": "Сравнивает реестр с формами pymorphy3 и выводит "
              "недостающие (тот же реестр, что в шаге 2).",
        "en": "Compares the registry with the pymorphy3 forms and lists "
              "the missing ones (the same registry as in step 2).",
    },
    "names.section.merge": {
        "ru": "Кандидаты -> реестр (без ручного копирования)",
        "en": "Candidates -> registry (no manual copying)",
    },
    "names.path.cands": {"ru": "Кандидаты (yaml):", "en": "Candidates (yaml):"},
    "names.tip.cands": {
        "ru": "Файл кандидатов, который создал registry-builder (поле "
              "«Сохранить в» выше).",
        "en": "The candidates file created by registry-builder (the "
              "Save to field above).",
    },
    "names.e.names": {"ru": "Имена (через запятую):",
                      "en": "Names (comma-separated):"},
    "names.ph.all": {"ru": "все", "en": "all"},
    "names.tip.names": {
        "ru": "Пусто = добавить всех кандидатов. Или перечислите "
              "нужные: Эрика, Кайдзо.",
        "en": "Empty = add all candidates. Or list the ones you need: "
              "Эрика, Кайдзо.",
    },
    "names.c.merge_apply": {"ru": "Применить (дописать в реестр)",
                            "en": "Apply (fill into the registry)"},
    "names.tip.merge_apply": {
        "ru": "Без галочки — только отчёт. С галочкой — дописывает "
              "(с .bak).",
        "en": "Unchecked — report only. Checked — appends (with .bak).",
    },
    "names.b.merge": {"ru": "Добавить кандидатов в реестр",
                      "en": "Add candidates to the registry"},
    "names.tip.merge": {
        "ru": "Сводит кандидатов registry-builder'а с реестром и "
              "дописывает недостающих персонажей.",
        "en": "Merges registry-builder's candidates with the registry "
              "and appends the missing characters.",
    },
    "names.section.moc": {
        "ru": "MOC-заметки персонажей (Obsidian)",
        "en": "Character MOC notes (Obsidian)",
    },
    "names.tip.moc_input": {
        "ru": "Хранилище, где искать упоминания.",
        "en": "The vault where to search for mentions.",
    },
    "names.path.moc_dir": {"ru": "Папка заметок:", "en": "Notes folder:"},
    "names.tip.moc_dir": {
        "ru": "Например <vault>/Персонажи. Существующие заметки "
              "не перезаписываются.",
        "en": "For example <vault>/Characters. Existing notes are not "
              "overwritten.",
    },
    "names.c.moc_apply": {"ru": "Создать заметки", "en": "Create notes"},
    "names.tip.moc_apply": {
        "ru": "Без галочки — только отчёт. С галочкой — создаёт заметки "
              "<Имя>.md со ссылками на файлы с упоминаниями.",
        "en": "Unchecked — report only. Checked — creates <Name>.md "
              "notes with links to the files containing mentions.",
    },
    "names.c.moc_update": {"ru": "Дописать в существующие",
                           "en": "Append to existing"},
    "names.tip.moc_update": {
        "ru": "CLI-ключ --update: существующие заметки не пропускаются — "
              "в них добавляются свежие ссылки в конец. Работает вместе "
              "с «Создать заметки».",
        "en": "The --update CLI key: existing notes are not skipped — "
              "fresh links are appended to their end. Works together "
              "with Create notes.",
    },
    "names.b.moc": {"ru": "MOC-заметки персонажей",
                    "en": "Character MOC notes"},
    "names.tip.moc": {
        "ru": "Заметка на каждого персонажа: кто где встречается, "
              "вики-ссылками — Obsidian покажет обратные ссылки.",
        "en": "A note per character: who appears where, as wiki links — "
              "Obsidian will show backlinks.",
    },
    "names.section.cast": {
        "ru": "Список персонажей и проверка названий",
        "en": "Character list and title check",
    },
    "names.path.cast": {"ru": "Тексты (папка/файл):",
                        "en": "Texts (folder/file):"},
    "names.tip.cast": {
        "ru": "Роман целиком или папка с главами. Инструмент сам "
              "собирает все имена с заглавной буквы, без реестра.",
        "en": "The whole novel or a folder with chapters. The tool "
              "collects every capitalized name by itself, without a "
              "registry.",
    },
    "names.b.cast": {"ru": "Список персонажей (лог)",
                     "en": "Character list (log)"},
    "names.tip.cast_btn": {
        "ru": "Все имена без повторов + счётчик вхождений + пары «Имя "
              "Фамилия» + места, где одно имя пишется по-разному "
              "(Семён/Семен). Лог: reports/cast_list.txt.",
        "en": "All names without repeats + an occurrence counter + "
              "First/Last name pairs + places where one name is spelled "
              "differently (Семён/Семен). Log: reports/cast_list.txt.",
    },
    "names.e.name": {"ru": "Название или имя:", "en": "Title or name:"},
    "names.ph.name": {"ru": "например, название корпорации",
                      "en": "e.g. a corporation name"},
    "names.tip.name": {
        "ru": "Проверка придуманного названия на занятость: "
              "оффлайн-справочник известных приложений и брендов + "
              "советы, где проверить, + готовый дисклеймер для книги.",
        "en": "Checks a made-up title for collisions: an offline "
              "reference of known apps and brands + advice where to "
              "check + a ready disclaimer for the book.",
    },
    "names.b.name_check": {"ru": "Проверить имя (занятость)",
                           "en": "Check name (availability)"},
    "names.tip.name_check": {
        "ru": "Оффлайн-проверка: точные совпадения с известными "
              "названиями, оценка риска и план проверки до печати "
              "книги.",
        "en": "An offline check: exact matches with known titles, a "
              "risk estimate and a verification plan before the book is "
              "printed.",
    },
    "names.log.texts": {
        "ru": "Укажите папку текстов.\n",
        "en": "Specify the texts folder.\n",
    },
    "names.log.min_int": {
        "ru": "Мин. упоминаний: введите целое число 1 или больше.\n",
        "en": "Min. mentions: enter an integer of 1 or more.\n",
    },
    "names.log.registry": {
        "ru": "Укажите файл реестра (yaml).\n",
        "en": "Specify the registry file (yaml).\n",
    },
    "names.log.cands": {
        "ru": "Укажите файл кандидатов (yaml).\n",
        "en": "Specify the candidates file (yaml).\n",
    },
    "names.log.vault": {
        "ru": "Укажите vault.\n",
        "en": "Specify the vault.\n",
    },
    "names.log.moc_dir": {
        "ru": "Укажите папку для заметок.\n",
        "en": "Specify the notes folder.\n",
    },
    "names.log.cast_path": {
        "ru": "Укажите папку или файл с текстами.\n",
        "en": "Specify a folder or file with the texts.\n",
    },
    "names.log.collecting": {
        "ru": "Собираю персонажей...\n",
        "en": "Collecting characters...\n",
    },
    "names.log.name_empty": {
        "ru": "Введите название или имя для проверки.\n",
        "en": "Enter a title or name to check.\n",
    },
    "names.log.checking": {
        "ru": "Проверяю название «{name}»...\n",
        "en": "Checking the title «{name}»...\n",
    },
}

STRINGS.update(_NAMES)

# Вкладка «Писателям» — полный заход (03.12, docs/LOC_PLAN.md):
# редакторский цикл из восьми карточек — АНТИРЕШИМОСТЬ, штампы,
# стилистика, статистика, Ё/Е, типографика, экспорт, эхо. Заголовки
# окна занятости, журнальные сообщения и подписи полей переведены;
# маркеры движка ([ОЧИЩЕН], [Ё]) остаются русскими — это протокол.
_WRITERS = {
    "writers.help": {
        "ru": "Как это работает:\n"
              "Вкладка собрана для работы с рукописью — романом, "
              "повестью, длинными текстами. Сверху вниз — редакторский "
              "цикл:\n"
              "• АНТИРЕШИМОСТЬ — ищет запрещённую лексику памятки "
              "(решимость, лозунги, пафос) и умеет вырезать её с "
              "подсказками для ручной правки. Эмоции — через действие, "
              "а не через выводы.\n"
              "• Штампы ИИ-текста и канцелярит — находит шаблонные "
              "обороты («стоит отметить, что», «в современном мире»); "
              "чистит по словарю или выборочно через витрину.\n"
              "• Стилистика — повторы слов рядом (тавтологии) и слишком "
              "длинные предложения. Только отчёт, файлы не меняются.\n"
              "• Статистика — объём, средняя длина предложения, доля "
              "диалогов, слова-паразиты; умеет вести CSV-дневник "
              "объёма.\n"
              "• Ё/Е-аудит — спорные места с ё: имена из реестра, "
              "словарные пары, омографы (все/всё). Замена — выборочно "
              "в витрине.\n"
              "• Типографика — «ёлочки», тире, многоточия, пунктуация и "
              "неразрывные пробелы; вычитка показывает проблемные места "
              "по строкам (для Word — по абзацам).\n"
              "• Экспорт в Word — глава .md превращается в .docx для "
              "беты и редактора.\n"
              "• Эхо-фразы — одинаковые зачины и конструкции, "
              "повторяющиеся между главами.\n"
              "Форматы: подпись у каждой карточки говорит, что она "
              "читает. (Word) — .docx читается и правится; «только "
              "заметки» — только .md/.txt, Word не трогается.\n"
              "Безопасность: по умолчанию всё только читает и пишет "
              "отчёт. Реальная запись — по галочке, с бэкапом (.bak "
              "рядом с файлом).",
        "en": "How it works:\n"
              "The tab is built for manuscript work — a novel, a "
              "novella, long texts. Top to bottom — the editing cycle:\n"
              "• ANTIRESONANCE — looks for the forbidden vocabulary of "
              "the memo (resolve, slogans, pathos) and can cut it with "
              "hints for manual editing. Emotions go through action, "
              "not through conclusions.\n"
              "• AI-text clichés and officialese — finds stock phrases "
              "(«it is worth noting that», «in the modern world»); "
              "cleans by dictionary or selectively via the showcase.\n"
              "• Stylistics — nearby word repeats (tautologies) and "
              "overly long sentences. Report only, files are not "
              "changed.\n"
              "• Statistics — volume, average sentence length, dialogue "
              "share, parasite words; can keep a CSV volume diary.\n"
              "• Ё/Е audit — debatable ё spots: names from the "
              "registry, dictionary pairs, homographs (все/всё). "
              "Replacement — selectively in the showcase.\n"
              "• Typography — «guillemets», dashes, ellipses, "
              "punctuation and non-breaking spaces; proofreading shows "
              "problem spots by line (for Word — by paragraph).\n"
              "• Export to Word — a .md chapter becomes a .docx for "
              "beta readers and the editor.\n"
              "• Echo phrases — identical openers and constructions "
              "repeated across chapters.\n"
              "Formats: the caption of each card says what it reads. "
              "(Word) — .docx is read and edited; «notes only» — only "
              ".md/.txt, Word is not touched.\n"
              "Safety: by default everything only reads and writes a "
              "report. Real writing — by checkbox, with a backup (.bak "
              "next to the file).",
    },
    "writers.section.ar": {
        "ru": "1. АНТИРЕШИМОСТЬ — запрещённая лексика и пафос",
        "en": "1. ANTIRESONANCE — forbidden vocabulary and pathos",
    },
    "writers.fmt.word": {
        "ru": "форматы: .md, .txt, .docx (Word)",
        "en": "formats: .md, .txt, .docx (Word)",
    },
    "writers.fmt.txt_first": {
        "ru": "форматы: .txt, .md, .docx (Word)",
        "en": "formats: .txt, .md, .docx (Word)",
    },
    "writers.fmt.md2docx": {
        "ru": "форматы: .md/.markdown → .docx",
        "en": "formats: .md/.markdown → .docx",
    },
    "writers.path.both": {"ru": "Папка или файл:", "en": "Folder or file:"},
    "writers.tip.file_or_folder": {
        "ru": "Папка (обход рекурсивный) или один файл .md/.txt/.docx.",
        "en": "A folder (recursive walk) or a single .md/.txt/.docx "
              "file.",
    },
    "writers.c.ar_clean": {"ru": "Зачистить (вырезать hard)",
                           "en": "Clean up (cut the hard ones)"},
    "writers.tip.ar_clean": {
        "ru": "Без галочки — только поиск, лог и отчёт. С галочкой — "
              "вырезает жёсткие вхождения (решимость, лозунги, "
              "превозмогание…), создавая .bak рядом с файлом. "
              "soft-слова (надежда, штампы) только подсвечиваются — "
              "решает автор.",
        "en": "Unchecked — search, log and report only. Checked — cuts "
              "the hard occurrences (resolve, slogans, "
              "perseverance-porn…), creating a .bak next to the file. "
              "soft words (hope, clichés) are only highlighted — the "
              "author decides.",
    },
    "writers.hint.ar": {
        "ru": "Словари: data/resolve_db.yaml (лексика памятки) и "
              "data/pathos_db.yaml (антипафос) — правятся вручную. "
              "Находки с подсказками («Она смотрела в одну точку. "
              "Не мигала») дописываются в лог reports/antiresolve.log. "
              "Эмоции — через действие.",
        "en": "Dictionaries: data/resolve_db.yaml (memo vocabulary) "
              "and data/pathos_db.yaml (anti-pathos) — edited by hand. "
              "Findings with hints («She stared at one spot. Did not "
              "blink») are appended to the log "
              "reports/antiresolve.log. Emotions go through action.",
    },
    "writers.b.ar": {"ru": "Запустить АНТИРЕШИМОСТЬ",
                     "en": "Run ANTIRESONANCE"},
    "writers.tip.ar": {
        "ru": "Поиск запрещённой лексики и пафоса. С галочкой "
              "«Зачистить» — правка с .bak.",
        "en": "Search for forbidden vocabulary and pathos. With Clean "
              "up ticked — editing with .bak.",
    },
    "writers.section.pc": {
        "ru": "2. Штампы ИИ-текста и канцелярит",
        "en": "2. AI-text clichés and officialese",
    },
    "writers.tip.pc_input": {
        "ru": "Папка с текстами (.md/.txt/.docx) или один файл. "
              "Обход рекурсивный.",
        "en": "A folder with texts (.md/.txt/.docx) or a single file. "
              "The walk is recursive.",
    },
    "writers.e.custom": {"ru": "Свой словарь (yaml):",
                         "en": "Custom dictionary (yaml):"},
    "writers.ph.optional": {"ru": "необязательно", "en": "optional"},
    "writers.tip.custom": {
        "ru": "YAML-файл со списком своих фраз. Пусто = встроенный "
              "словарь (~60 штампов).",
        "en": "A YAML file with your own list of phrases. Empty = the "
              "built-in dictionary (~60 clichés).",
    },
    "writers.e.phrase": {"ru": "Своя фраза:", "en": "Custom phrase:"},
    "writers.tip.phrase": {
        "ru": "Фраза для разового поиска (регистр не важен).",
        "en": "A phrase for a one-off search (case does not matter).",
    },
    "writers.c.pc_add": {"ru": "Запомнить фразу в словарь",
                         "en": "Remember the phrase in the dictionary"},
    "writers.tip.pc_add": {
        "ru": "Добавит фразу в phrases.yaml — она будет искаться "
              "всегда.",
        "en": "Adds the phrase to phrases.yaml — it will always be "
              "searched for.",
    },
    "writers.b.pc_find": {"ru": "Найти штампы", "en": "Find clichés"},
    "writers.tip.pc_find": {
        "ru": "Ищет шаблонные нейросетевые обороты и канцелярит по всем "
              ".md/.txt/.docx. Только отчёт, ничего не изменяет.",
        "en": "Searches stock neural-network phrases and officialese "
              "across all .md/.txt/.docx. Report only, changes "
              "nothing.",
    },
    "writers.c.dry": {"ru": "Только отчёт (не менять)",
                      "en": "Report only (do not change)"},
    "writers.tip.pc_dry": {
        "ru": "ВКЛ — показывается план замен без правки файлов. "
              "ВЫКЛ — реальные замены (с бэкапом).",
        "en": "ON — a replacement plan is shown without editing files. "
              "OFF — real replacements (with a backup).",
    },
    "writers.tip.par_dry": {
        "ru": "ВКЛ — отчёт: где и сколько паразитов. ВЫКЛ — чистка: "
              "паразиты удаляются с бэкапом .bak (движок чистки "
              "штампов).",
        "en": "ON — a report: where and how many parasites. OFF — "
              "cleaning: parasites are removed with a .bak backup (the "
              "cliché-cleaning engine).",
    },
    "writers.b.pc_clean": {"ru": "Почистить штампы", "en": "Clean clichés"},
    "writers.tip.pc_clean": {
        "ru": "Удаляет/заменяет штампы по словарю очистки "
              "(phrases_clean.yaml можно дополнить своими правилами). "
              "Например: «в современном мире» -> «сегодня», «стоит "
              "отметить, что» -> удалить. С бэкапом.",
        "en": "Removes/replaces clichés by the cleaning dictionary "
              "(phrases_clean.yaml can be extended with your own "
              "rules). For example: «in the modern world» -> «today», "
              "«it is worth noting that» -> remove. With a backup.",
    },
    "writers.c.review": {"ru": "Выборочно (витрина)",
                         "en": "Selective (showcase)"},
    "writers.tip.review": {
        "ru": "Показать каждое вхождение с контекстом и выбрать, что "
              "чистить. Работает с кнопкой «Почистить штампы».",
        "en": "Show every occurrence with context and choose what to "
              "clean. Works with the Clean clichés button.",
    },
    "writers.section.style": {
        "ru": "3. Стилистика: повторы рядом и длинные предложения",
        "en": "3. Stylistics: nearby repeats and long sentences",
    },
    "writers.tip.style_input": {
        "ru": "Папка с текстами (.md/.txt/.docx) или один файл. Только "
              "чтение, файлы не изменяются.",
        "en": "A folder with texts (.md/.txt/.docx) or a single file. "
              "Read-only, files are not changed.",
    },
    "writers.e.registry": {"ru": "Реестр персонажей (yaml):",
                           "en": "Character registry (yaml):"},
    "writers.tip.registry": {
        "ru": "Формы имён из реестра не будут считаться повторами.",
        "en": "Name forms from the registry will not count as "
              "repeats.",
    },
    "writers.e.window": {"ru": "Окно повтора (слов):",
                         "en": "Repeat window (words):"},
    "writers.tip.window": {
        "ru": "Слово считается повтором, если встретилось второй раз в "
              "пределах этого числа слов.",
        "en": "A word counts as a repeat if it occurs a second time "
              "within this number of words.",
    },
    "writers.e.long": {"ru": "Длинное предложение (слов):",
                       "en": "Long sentence (words):"},
    "writers.tip.long": {
        "ru": "Предложения длиннее этого числа слов попадают в отчёт.",
        "en": "Sentences longer than this number of words go into the "
              "report.",
    },
    "writers.b.style": {"ru": "Построить стилистический отчёт",
                        "en": "Build the stylistic report"},
    "writers.tip.style": {
        "ru": "Повторы слов в пределах окна (тавтологии, кроме "
              "служебных и форм имён) и слишком длинные предложения. "
              "Файлы не изменяются.",
        "en": "Word repeats within the window (tautologies, except "
              "service words and name forms) and overly long "
              "sentences. Files are not changed.",
    },
    "writers.section.stats": {
        "ru": "4. Статистика текста (объём, диалоги, паразиты)",
        "en": "4. Text statistics (volume, dialogues, parasites)",
    },
    "writers.tip.stats_input": {
        "ru": "Папка с текстами (.md/.txt/.docx) или один файл. Только "
              "чтение.",
        "en": "A folder with texts (.md/.txt/.docx) or a single file. "
              "Read-only.",
    },
    "writers.c.csv": {"ru": "Дописывать в CSV-дневник",
                      "en": "Append to the CSV diary"},
    "writers.tip.csv": {
        "ru": "Каждый запуск добавляет строку «дата; файл; слова; …» в "
              "reports/stats_log.csv — удобно следить за прогрессом в "
              "Excel.",
        "en": "Every run appends a line «date; file; words; …» to "
              "reports/stats_log.csv — handy for tracking progress in "
              "Excel.",
    },
    "writers.c.history": {"ru": "Динамика объёма из дневника (--history)",
                          "en": "Volume dynamics from the diary (--history)"},
    "writers.tip.history": {
        "ru": "CLI-ключ --history: слова по датам, дельты и темп из "
              "reports/stats_log.csv (дневник заполняют обычный прогон "
              "с «Дописывать в CSV-дневник»). Тексты не сканируются — "
              "папку указывать не обязательно.",
        "en": "The --history CLI key: words per date, deltas and pace "
              "from reports/stats_log.csv (the diary is filled by a "
              "regular run with Append to the CSV diary). Texts are "
              "not scanned — the folder is optional.",
    },
    "writers.b.stats": {"ru": "Построить статистику",
                        "en": "Build the statistics"},
    "writers.tip.stats": {
        "ru": "Объём, средняя длина предложения, доля диалогов, "
              "частотные слова-паразиты на 1000 слов.",
        "en": "Volume, average sentence length, dialogue share, "
              "frequent parasite words per 1000 words.",
    },
    "writers.b.par": {"ru": "Почистить паразитов", "en": "Clean parasites"},
    "writers.tip.par": {
        "ru": "Слова-паразиты из tools/parasites.yaml (дописывайте свои "
              "в файл!). Слабые кандидаты («даже», «только», «еще») "
              "лучше чистить выборочно — CLI: --words «очень, как бы».",
        "en": "Parasite words from tools/parasites.yaml (add your own "
              "to the file!). Weak candidates («даже», «только», "
              "«еще») are better cleaned selectively — CLI: --words "
              "«очень, как бы».",
    },
    "writers.section.yo": {"ru": "5. Ё/Е-аудит", "en": "5. Ё/Е audit"},
    "writers.path.texts": {"ru": "Тексты (папка/файл):",
                           "en": "Texts (folder/file):"},
    "writers.tip.yo_input": {
        "ru": "Папка или файл .md/.txt/.docx. В docx правки применяются "
              "пословно по отмеченным формам во всём документе (строки "
              "витрины там условны).",
        "en": "A folder or .md/.txt/.docx file. In docx the edits are "
              "applied word by word for the marked forms across the "
              "whole document (showcase lines are approximate there).",
    },
    "writers.path.registry": {"ru": "Реестр (yaml):", "en": "Registry (yaml):"},
    "writers.tip.yo_reg": {
        "ru": "Реестр персонажей: имена с ё (Семён) сверяются с "
              "написанием в тексте (Семен).",
        "en": "The character registry: names with ё (Семён) are checked "
              "against the spelling in the text (Семен).",
    },
    "writers.b.yo": {"ru": "Ё/Е-аудит (витрина)", "en": "Ё/Е audit (showcase)"},
    "writers.tip.yo": {
        "ru": "Собирает спорные места: имена из реестра, словарные пары "
              "и омографы (все/всё). Замена — только по выбранным "
              "вхождением в диалоге.",
        "en": "Collects the debatable spots: names from the registry, "
              "dictionary pairs and homographs (все/всё). Replacement — "
              "only for the occurrences selected in the dialog.",
    },
    "writers.section.typo": {
        "ru": "6. Типографика: «ёлочки», тире, пунктуация",
        "en": "6. Typography: «guillemets», dashes, punctuation",
    },
    "writers.c.apply": {"ru": "Применить изменения", "en": "Apply changes"},
    "writers.tip.apply": {
        "ru": "Без галочки — dry-run (только отчёт). С галочкой — "
              "реально правит, создавая .bak рядом с файлом.",
        "en": "Unchecked — dry-run (report only). Checked — actually "
              "edits, creating a .bak next to the file.",
    },
    "writers.c.nbsp": {"ru": "Неразрывные пробелы",
                       "en": "Non-breaking spaces"},
    "writers.tip.nbsp": {
        "ru": "Неразрывный пробел: предлоги/союзы (в, и, с, на…), «№», "
              "перед тире; инициалы «И. И. Иванов»; «т. д.», «и др.»; "
              "число не отрывается от слова («10 лет», «1812 г.»).",
        "en": "A non-breaking space: prepositions/conjunctions (в, и, "
              "с, на…), «№», before a dash; initials «И. И. Иванов»; "
              "«т. д.», «и др.»; a number is not separated from its "
              "word («10 лет», «1812 г.»).",
    },
    "writers.hint.typo": {
        "ru": "Кавычки \"...\" и „лапки“ → «ёлочки», 3+ точки → …, "
              "«?...» → «?..», «слово - слово» → «слово — слово», "
              "диапазон лет «1941-1945» → «1941—1945», «- Реплика» → "
              "«— Реплика» (txt/docx). Пунктуация: «Да,нет» → "
              "«Да, нет», «слово ,» → «слово,», «А.С.Пушкин» → "
              "«А. С. Пушкин», двойные пробелы сжимаются. Код-блоки, "
              "frontmatter и inline-код не трогаются. Вычитка — только "
              "список проблем, файлы не меняет.",
        "en": "Straight quotes \"...\" and „low“ quotes → «guillemets», "
              "3+ dots → …, «?...» → «?..», «word - word» → «word — "
              "word», a year range «1941-1945» → «1941—1945», «- Line» "
              "→ «— Line» (txt/docx). Punctuation: «Да,нет» → "
              "«Да, нет», «word ,» → «word,», «А.С.Пушкин» → "
              "«А. С. Пушкин», double spaces are squeezed. Code "
              "blocks, frontmatter and inline code are not touched. "
              "Proofreading — a list of problems only, it changes no "
              "files.",
    },
    "writers.b.typo_check": {"ru": "Вычитка: найти проблемы",
                             "en": "Proofread: find problems"},
    "writers.tip.typo_check": {
        "ru": "Список проблем с адресами (файл:строка, для Word — "
              "абзац): прямые кавычки, ёлочки без пары, дефис вместо "
              "тире, двойные пробелы, «?...» вместо «?..» и другое. "
              "Файлы не изменяются.",
        "en": "A list of problems with addresses (file:line, for Word "
              "— paragraph): straight quotes, unpaired guillemets, a "
              "hyphen instead of a dash, double spaces, «?...» instead "
              "of «?..» and more. Files are not changed.",
    },
    "writers.b.typo": {"ru": "Запустить типографику", "en": "Run typography"},
    "writers.tip.typo": {
        "ru": "«Ёлочки», тире, многоточия, пунктуация, неразрывные "
              "пробелы (опция). Dry-run по умолчанию.",
        "en": "«Guillemets», dashes, ellipses, punctuation, "
              "non-breaking spaces (option). Dry-run by default.",
    },
    "writers.section.export": {"ru": "7. Экспорт в Word",
                               "en": "7. Export to Word"},
    "writers.path.from": {"ru": "Откуда (.md):", "en": "From (.md):"},
    "writers.tip.export_in": {
        "ru": "Глава или папка с главами .md/.markdown. Папка: каждый "
              ".md → одноимённый .docx, вложенные папки "
              "воспроизводятся.",
        "en": "A chapter or a folder with .md/.markdown chapters. For "
              "a folder: each .md → a same-named .docx, subfolders are "
              "reproduced.",
    },
    "writers.path.to": {"ru": "Куда (.docx):", "en": "To (.docx):"},
    "writers.tip.export_out": {
        "ru": "Файл .docx (для одной главы) или папка приёмник (для "
              "папки глав).",
        "en": "A .docx file (for one chapter) or a destination folder "
              "(for a folder of chapters).",
    },
    "writers.c.force": {"ru": "Перезаписывать существующие .docx",
                        "en": "Overwrite existing .docx"},
    "writers.tip.force": {
        "ru": "Без галочки существующий .docx не затирается — экспорт "
              "молча терять главы нельзя. С галочкой — перезапись "
              "всегда.",
        "en": "Unchecked, an existing .docx is not overwritten — the "
              "export must not lose chapters silently. Checked — "
              "always overwrite.",
    },
    "writers.b.export": {"ru": "Экспорт в Word", "en": "Export to Word"},
    "writers.tip.export": {
        "ru": "Собирает .docx: заголовки, списки, курсив. Пишет новые "
              "файлы — существующие только с галочкой перезаписи.",
        "en": "Assembles the .docx: headings, lists, italics. Writes "
              "new files — existing ones only with the overwrite "
              "checkbox.",
    },
    "writers.section.echo": {
        "ru": "8. Эхо-фразы — повторы конструкций между главами",
        "en": "8. Echo phrases — repeated constructions across chapters",
    },
    "writers.path.chapters": {"ru": "Главы (папка/файл):",
                              "en": "Chapters (folder/file):"},
    "writers.tip.echo_input": {
        "ru": "Главы .md/.txt/.docx или папка. Эхо — это повтор между "
              "РАЗНЫМИ файлами, внутри одного файла ищет «Стилистика».",
        "en": "Chapters .md/.txt/.docx or a folder. An echo is a "
              "repeat across DIFFERENT files; within one file, "
              "Stylistics does the searching.",
    },
    "writers.e.n": {"ru": "Слов во фразе:", "en": "Words in a phrase:"},
    "writers.lbl.n": {"ru": "Слов во фразе", "en": "Words in a phrase"},
    "writers.tip.n": {
        "ru": "Длина n-граммы: сколько слов должны повторяться подряд. "
              "По умолчанию 3.",
        "en": "The n-gram length: how many words must repeat in a row. "
              "Default 3.",
    },
    "writers.e.min": {"ru": "Мин. глав:", "en": "Min. chapters:"},
    "writers.lbl.min": {"ru": "Мин. глав", "en": "Min. chapters"},
    "writers.tip.min": {
        "ru": "Фраза попадает в отчёт, если встретилась минимум в этом "
              "числе РАЗНЫХ файлов. По умолчанию 2.",
        "en": "A phrase goes into the report if it occurs in at least "
              "this many DIFFERENT files. Default 2.",
    },
    "writers.e.top": {"ru": "В топ:", "en": "In top:"},
    "writers.lbl.top": {"ru": "В топ", "en": "In top"},
    "writers.tip.top": {
        "ru": "Сколько самых частых эхо показывать в отчёте. По "
              "умолчанию 25.",
        "en": "How many of the most frequent echoes to show in the "
              "report. Default 25.",
    },
    "writers.b.echo": {"ru": "Найти эхо-фразы", "en": "Find echo phrases"},
    "writers.tip.echo": {
        "ru": "N-граммы (по умолчанию 3 слова), встретившиеся в двух и "
              "более главах: «мир сжался», «задышал ровнее». Топ-25 в "
              "отчёте. Файлы не меняются.",
        "en": "N-grams (3 words by default) that occurred in two or "
              "more chapters: «мир сжался», «задышал ровнее». Top-25 in "
              "the report. Files are not changed.",
    },
    "writers.bg.review": {"ru": "Витрина штампов", "en": "Cliché showcase"},
    "writers.bg.yo": {"ru": "Ё/Е-аудит", "en": "Ё/Е audit"},
    "writers.section.passive": {
        "ru": "9. Пассивный залог — кандидаты конструкций",
        "en": "9. Passive voice — construction candidates",
    },
    "writers.hint.passive": {
        "ru": "Пассив — не ошибка: подсвечиваются кандидаты («был "
              "построен», «строится рабочими», was eaten), а решение "
              "по контексту — за автором. Язык текстов — из настроек "
              "(text_lang). Файлы не меняются.",
        "en": "Passive voice is not an error: candidates are highlighted "
              "(«был построен», «строится рабочими», was eaten) and the "
              "context call is yours. Text language comes from settings "
              "(text_lang). Files are not changed.",
    },
    "writers.b.passive": {
        "ru": "Найти пассив",
        "en": "Find passive voice",
    },
    "writers.tip.passive": {
        "ru": "Краткие страдательные причастия с «быть» и без, глагол "
              "на -ся при творительном деятеля (ru); be + причастие "
              "(en). Отчёт только читает.",
        "en": "Short passive participles with/without «быть», «-ся» "
              "verbs with an instrumental agent (ru); be + participle "
              "(en). Read-only report.",
    },
    "writers.log.passive_run": {
        "ru": "Пассив: сканирую {p}...\n",
        "en": "Passive voice: scanning {p}...\n",
    },
    "writers.log.path": {
        "ru": "Укажите папку или файл.\n",
        "en": "Specify a folder or a file.\n",
    },
    "writers.log.proof": {
        "ru": "Вычитка: ищу проблемные места (файл:строка)...\n",
        "en": "Proofread: looking for problem spots (file:line)...\n",
    },
    "writers.log.export_paths": {
        "ru": "Укажите, откуда брать .md и куда класть .docx.\n",
        "en": "Specify where to take .md from and where to put "
              ".docx.\n",
    },
    "writers.log.export": {
        "ru": "Экспорт в Word: {src} → {dst}\n",
        "en": "Export to Word: {src} → {dst}\n",
    },
    "writers.log.echo_path": {
        "ru": "Укажите папку или файл для поиска эхо-фраз.\n",
        "en": "Specify a folder or file for the echo-phrase search.\n",
    },
    "writers.log.echo_int": {
        "ru": "Эхо-фразы, «{label}»: введите целое число.\n",
        "en": "Echo phrases, «{label}»: enter an integer.\n",
    },
    "writers.log.echo_run": {
        "ru": "Ищу эхо-фразы — повторы между главами...\n",
        "en": "Looking for echo phrases — repeats across chapters...\n",
    },
    "writers.log.pc_path": {
        "ru": "Укажите папку или файл для поиска штампов.\n",
        "en": "Specify a folder or file for the cliché search.\n",
    },
    "writers.log.phrase_saved": {
        "ru": "Фраза учтена в словаре.\n",
        "en": "The phrase is saved into the dictionary.\n",
    },
    "writers.log.remember_fail": {
        "ru": "Не удалось запомнить фразу: {e}\n",
        "en": "Could not remember the phrase: {e}\n",
    },
    "writers.log.pc_run": {
        "ru": "Ищу штампы в {p} — прогресс внизу над логом...\n",
        "en": "Searching clichés in {p} — the progress is above the "
              "log below...\n",
    },
    "writers.log.pc_clean_path": {
        "ru": "Укажите папку или файл для чистки штампов.\n",
        "en": "Specify a folder or file for cliché cleaning.\n",
    },
    "writers.log.plan": {
        "ru": "План чистки (dry-run)", "en": "Cleaning plan (dry-run)",
    },
    "writers.log.cleaning": {
        "ru": "ЧИСТКА (реальная замена)", "en": "CLEANING (real replacement)",
    },
    "writers.log.progress": {
        "ru": "{what}: {p} — прогресс внизу над логом...\n",
        "en": "{what}: {p} — the progress is above the log below...\n",
    },
    "writers.log.win_int": {
        "ru": "«Окно повтора»: введите целое число.\n",
        "en": "«Repeat window»: enter an integer.\n",
    },
    "writers.log.long_int": {
        "ru": "«Длинное предложение»: введите целое число.\n",
        "en": "«Long sentence»: enter an integer.\n",
    },
    "writers.log.history": {
        "ru": "Динамика объёма: читаю reports/stats_log.csv...\n",
        "en": "Volume dynamics: reading reports/stats_log.csv...\n",
    },
    "writers.log.par_path": {
        "ru": "Укажите папку или файл для паразитов.\n",
        "en": "Specify a folder or file for the parasites.\n",
    },
    "writers.log.par_report": {
        "ru": "Отчёт по паразитам: {p}...\n",
        "en": "Parasite report: {p}...\n",
    },
    "writers.log.par_clean": {
        "ru": "ЧИСТКА паразитов (с .bak): {p}...\n",
        "en": "PARASITE CLEANING (with .bak): {p}...\n",
    },
    "writers.log.review_timeout": {
        "ru": "Витрина не успела за {m} мин и была остановлена.\n",
        "en": "The showcase did not finish within {m} min and was "
              "stopped.\n",
    },
    "writers.log.review_fail": {
        "ru": "Витрина не запустилась: {e}\n",
        "en": "The showcase did not start: {e}\n",
    },
    "writers.log.review_stopped": {
        "ru": "Витрина остановлена.\n",
        "en": "The showcase was stopped.\n",
    },
    "writers.log.review_run": {
        "ru": "Витрина: собираю вхождения штампов...\n",
        "en": "Showcase: collecting cliché occurrences...\n",
    },
    "writers.log.review_empty": {
        "ru": "Штампов не найдено — витрина пуста.\n",
        "en": "No clichés found — the showcase is empty.\n",
    },
    "writers.log.review_count": {
        "ru": "Витрина: {n} вхождений.\n",
        "en": "Showcase: {n} occurrences.\n",
    },
    "writers.log.yo_path": {
        "ru": "Укажите папку или файл для Ё/Е-аудита.\n",
        "en": "Specify a folder or file for the Ё/Е audit.\n",
    },
    "writers.log.yo_fail": {
        "ru": "Ё/Е-аудит не удался: {e}",
        "en": "The Ё/Е audit failed: {e}",
    },
    "writers.log.yo_stopped": {
        "ru": "Ё/Е-аудит остановлен.\n",
        "en": "The Ё/Е audit was stopped.\n",
    },
    "writers.log.yo_start_fail": {
        "ru": "Ё/Е-аудит не запустился: {e}\n",
        "en": "The Ё/Е audit did not start: {e}\n",
    },
    "writers.log.yo_run": {
        "ru": "Ё/Е-аудит: собираю спорные места...\n",
        "en": "Ё/Е audit: collecting debatable spots...\n",
    },
    "writers.log.yo_empty": {
        "ru": "Ё/Е-аудит: спорных мест не найдено.\n",
        "en": "Ё/Е audit: no debatable spots found.\n",
    },
    "writers.log.yo_count": {
        "ru": "Ё/Е-аудит: {n} вхождений.\n",
        "en": "Ё/Е audit: {n} occurrences.\n",
    },
}

STRINGS.update(_WRITERS)

# Шапка, журнал, тосты и диалоги каркаса (03.12, docs/LOC_PLAN.md —
# последний заход перевода интерфейса). Ключи _tabs остаются русскими
# LABEL-ами (на них завязаны тесты и горячие клавиши); переводится
# только видимый текст кнопок навигации — через карту TAB_TITLES
# в gui_ctk.pyw. Маркеры-протоколы инструментов не трогаются.
_APP = {
    "tab.clean": {"ru": "Чистка", "en": "Cleanup"},
    "tab.replace": {"ru": "Замены", "en": "Replace"},
    "tab.vault": {"ru": "Хранилище", "en": "Vault"},
    "tab.names": {"ru": "Имена персонажей", "en": "Characters"},
    "tab.writers": {"ru": "Писателям", "en": "Writers"},
    "tab.pomodoro": {"ru": "Помодоро", "en": "Pomodoro"},
    "tab.settings": {"ru": "Настройки", "en": "Settings"},
    "tab.log": {"ru": "Журнал", "en": "Journal"},
    "app.logo.sub": {"ru": "текстовые инструменты для авторов",
                     "en": "text tools for authors"},
    "app.nav.tip": {
        "ru": "Перейти в раздел «{label}»",
        "en": "Go to the «{label}» section",
    },
    "app.theme.tip": {
        "ru": "Светлая или тёмная тема. Выбор сохраняется.",
        "en": "Light or dark theme. The choice is saved.",
    },
    "app.status.ready": {"ru": "готов", "en": "ready"},
    "app.status.busy": {"ru": "выполняется: {label}",
                        "en": "running: {label}"},
    "app.status.busy_time": {
        "ru": "выполняется: {label} • {t}",
        "en": "running: {label} • {t}",
    },
    "app.status.stage": {
        "ru": "этап «{stage}» идёт {t} с…",
        "en": "stage «{stage}» running for {t} s…",
    },
    "app.status.working": {"ru": "идёт работа…", "en": "working…"},
    "app.status.stopped": {"ru": "остановлено", "en": "stopped"},
    "app.status.remarks": {"ru": "есть замечания", "en": "has remarks"},
    "app.status.code": {"ru": "готов (код {code})",
                        "en": "ready (code {code})"},
    "app.stop": {"ru": "Стоп", "en": "Stop"},
    "app.stop.tip": {
        "ru": "Мягко остановить операцию: программа завершает текущий "
              "файл и корректно заканчивает работу.",
        "en": "Softly stop the operation: the program finishes the "
              "current file and wraps up cleanly.",
    },
    "app.operation": {"ru": "операция", "en": "operation"},
    "app.already_running": {
        "ru": "Уже запущено: {label}. Дождитесь окончания или нажмите "
              "«Стоп».",
        "en": "Already running: {label}. Wait for it to finish or "
              "press Stop.",
    },
    "app.started": {"ru": "Запущено: {label}", "en": "Started: {label}"},
    "app.stopping": {
        "ru": "Останавливаю операцию — текущий файл будет докончен",
        "en": "Stopping the operation — the current file will be "
              "finished first",
    },
    "app.stop_flag_log": {
        "ru": "\n[остановка: жду окончания текущего файла…]\n",
        "en": "\n[stopping: waiting for the current file to finish…]\n",
    },
    "app.bg_stop_flag": {
        "ru": "\n[остановка фоновой задачи…]\n",
        "en": "\n[stopping the background task…]\n",
    },
    "app.bg_stopping": {
        "ru": "Останавливаю фоновую задачу",
        "en": "Stopping the background task",
    },
    "app.tool.app_check": {"ru": "полная проверка", "en": "full check"},
    "app.tool.meta_check": {"ru": "проверка документации",
                            "en": "docs check"},
    "app.tool.cli_smoke": {"ru": "смоук-прогон", "en": "smoke run"},
    "app.tool.updater": {"ru": "обновление", "en": "update"},
    "app.tool.copy_doctor": {"ru": "копия-доктор", "en": "copy doctor"},
    "app.tool.backup_restore": {"ru": "бэкапы", "en": "backups"},
    "app.tool.backup_archive": {"ru": "архивация", "en": "archiving"},
    "app.tool.full_check": {"ru": "проверить всё", "en": "check all"},
    "app.warn.external_missing": {
        "ru": "Внешний скрипт не настроен.\n"
              "Откройте «Настройки» → «Пути к внешним скриптам» "
              "и нажмите «Найти скрипты» (или укажите путь вручную).\n",
        "en": "The external script is not configured.\n"
              "Open Settings → External script paths and press Find "
              "scripts (or set the path by hand).\n",
    },
    "app.warn.script_missing": {
        "ru": "Скрипт не найден: {path}\n"
              "Нажмите «Найти скрипты» на вкладке «Настройки» "
              "или укажите правильный путь вручную.\n",
        "en": "The script was not found: {path}\n"
              "Press Find scripts on the Settings tab or set the "
              "correct path by hand.\n",
    },
    "app.warn.need_python": {
        "ru": "Для внешнего скрипта нужен Python: интерпретатор "
              "не найден (PATH).\nУстановите Python и "
              "перезапустите программу.\n",
        "en": "An external script needs Python: the interpreter was "
              "not found (PATH).\nInstall Python and restart the "
              "program.\n",
    },
    "app.warn.unavailable": {
        "ru": "{name}: скрипт недоступен (см. «Настройки»).\n",
        "en": "{name}: the script is unavailable (see Settings).\n",
    },
    "app.script_unavailable": {"ru": "Скрипт недоступен",
                               "en": "Script unavailable"},
    "app.err.internal": {"ru": "Внутренняя ошибка: {val}",
                         "en": "Internal error: {val}"},
    "app.close.title": {"ru": "Операция выполняется",
                        "en": "Operation in progress"},
    "app.close.text": {
        "ru": "Инструмент ещё работает.\n\n"
              "Остановить его и закрыть окно? Программа "
              "докончит текущий файл, чтобы не повредить его.",
        "en": "A tool is still running.\n\n"
              "Stop it and close the window? The program will finish "
              "the current file first so it is not damaged.",
    },
    "app.toast.stopped": {
        "ru": "Остановлено: {label} ({mins}).\nТекущий файл докончен.",
        "en": "Stopped: {label} ({mins}).\nThe current file was "
              "finished.",
    },
    "app.toast.remarks": {
        "ru": "Есть замечания: {label} ({mins}).\nПодробности — в "
              "журнале.",
        "en": "Remarks: {label} ({mins}).\nDetails are in the journal.",
    },
    "app.toast.done": {
        "ru": "Готово: {label} ({mins}).\nПодробности — в журнале.",
        "en": "Done: {label} ({mins}).\nDetails are in the journal.",
    },
    "app.toast.error": {
        "ru": "Ошибка: {label} завершился с кодом {code}.\n"
              "Подробности — в журнале.",
        "en": "Error: {label} exited with code {code}.\n"
              "Details are in the journal.",
    },
    "app.cfg.saved_log": {"ru": "Настройки сохранены.\n",
                          "en": "Settings saved.\n"},
    "app.cfg.saved_toast": {"ru": "Настройки сохранены",
                            "en": "Settings saved"},
    "app.cfg.save_fail": {"ru": "Ошибка сохранения настроек: {e}\n",
                          "en": "Settings saving failed: {e}\n"},
    "app.cfg.write_fail": {
        "ru": "Не удалось сохранить настройки: {exc}\n"
              "Проверьте права доступа к папке программы и свободное "
              "место на диске.\n",
        "en": "Could not save the settings: {exc}\n"
              "Check the permissions of the program folder and free "
              "disk space.\n",
    },
    "app.log.empty": {"ru": "Журнал пуст — сохранять нечего",
                      "en": "The journal is empty — nothing to save"},
    "app.log.filetype_txt": {"ru": "Текст", "en": "Text files"},
    "app.log.filetype_md": {"ru": "Markdown", "en": "Markdown"},
    "app.log.save_fail": {"ru": "Ошибка сохранения отчёта: {e}\n",
                          "en": "Report saving failed: {e}\n"},
    "app.log.save_fail_toast": {
        "ru": "Не удалось сохранить отчёт: проверьте папку",
        "en": "Could not save the report: check the folder",
    },
    "app.log.saved_log": {"ru": "Отчёт сохранён: ", "en": "Report saved: "},
    "app.log.saved_toast": {"ru": "Отчёт сохранён: {name}",
                            "en": "Report saved: {name}"},
    "app.open_fail": {"ru": "Не удалось открыть файл: {e}\n",
                      "en": "Could not open the file: {e}\n"},
    "app.welcome": {
        "ru": "TextTools {v} — офлайн-инструменты для авторов. "
              "Без сети, без AI, файлы на вашем диске.\n"
              "Выберите раздел слева и инструмент в нём — ход работы и "
              "результат появятся здесь.\n\n"
              "Подсказки:\n"
              "  • Ctrl+1…8 — переход по разделам, Ctrl+F — поиск "
              "по журналу, Ctrl+S — сохранить настройки;\n"
              "  • правый клик в любом поле — копировать, вставить, "
              "вырезать;\n"
              "  • «Стоп» мягко останавливает операцию — текущий файл "
              "будет докончен.\n\n"
              "Безопасность: по умолчанию всё только читает файлы и "
              "пишет отчёт. Реальная запись — по галочке «Применить», "
              "с бэкапом .bak рядом с файлом.\n",
        "en": "TextTools {v} — offline tools for authors. No network, "
              "no AI, the files stay on your disk.\n"
              "Pick a section on the left and a tool in it — the "
              "progress and the result will appear here.\n\n"
              "Hints:\n"
              "  • Ctrl+1…8 — jump between sections, Ctrl+F — search "
              "in the journal, Ctrl+S — save settings;\n"
              "  • right click in any field — copy, paste, cut;\n"
              "  • Stop softly halts an operation — the current file "
              "will be finished first.\n\n"
              "Safety: by default everything only reads files and "
              "writes a report. Real writing — by the Apply checkbox, "
              "with a .bak backup next to the file.\n",
    },
    "app.stale.title": {"ru": "TextTools — запускаю свежую копию",
                        "en": "TextTools — starting the fresh copy"},
    "app.stale.text": {
        "ru": "Запущена старая копия {v}:\n{here}\n\n"
              "Свежая версия {cv} живёт здесь:\n{canon}\n\nОткрываю её.",
        "en": "An old copy {v} was started:\n{here}\n\n"
              "The fresh version {cv} lives here:\n{canon}\n\n"
              "Opening it.",
    },
}

STRINGS.update(_APP)

# Общие виджеты (widgets_ctk) и диалог-витрина (review_dialog) —
# последний словарь захода перевода интерфейса (03.12). Контекстные
# меню переключаются по индексам, не по подписям: подпись теперь
# двуязычна, а индекс стабилен.
_WIDGETS = {
    "w.menu.cut": {"ru": "Вырезать", "en": "Cut"},
    "w.menu.copy": {"ru": "Копировать", "en": "Copy"},
    "w.menu.paste": {"ru": "Вставить из буфера", "en": "Paste from clipboard"},
    "w.menu.select_all": {"ru": "Выделить всё", "en": "Select all"},
    "w.menu.clear_field": {"ru": "Очистить поле", "en": "Clear the field"},
    "w.menu.copy_sel": {"ru": "Копировать выделенное",
                        "en": "Copy selection"},
    "w.menu.copy_all": {"ru": "Копировать всё", "en": "Copy all"},
    "w.path.filetypes_text": {"ru": "Текст и документы",
                              "en": "Text and documents"},
    "w.path.filetypes_all": {"ru": "Все файлы", "en": "All files"},
    "w.tip.pick_dir": {
        "ru": "Выбрать папку. Обход рекурсивный, включая подпапки.",
        "en": "Pick a folder. The walk is recursive, subfolders "
              "included.",
    },
    "w.tip.pick_file": {"ru": "Выбрать файл.", "en": "Pick a file."},
    "w.path.file_btn": {"ru": "Файл", "en": "File"},
    "w.tip.pick_single": {
        "ru": "Выбрать отдельный файл — обработается только он.",
        "en": "Pick a single file — only it will be processed.",
    },
    "w.tip.recent": {
        "ru": "Недавние пути этого поля (последние {n}).",
        "en": "Recent paths of this field (the last {n}).",
    },
    "w.path.paste_dir": {"ru": "Вставить и выбрать папку…",
                         "en": "Paste and pick a folder…"},
    "w.path.paste_file": {"ru": "Вставить и выбрать файл…",
                          "en": "Paste and pick a file…"},
    "w.help.title": {"ru": "Как это работает", "en": "How it works"},
    "w.log.search_ph": {"ru": "Поиск в журнале…", "en": "Search the journal…"},
    "w.tip.search": {
        "ru": "Поиск по тексту журнала без учёта регистра. Enter — "
              "подсветить все вхождения, Esc — сброс.",
        "en": "Search the journal text case-insensitively. Enter — "
              "highlight all matches, Esc — reset.",
    },
    "w.log.find": {"ru": "Найти", "en": "Find"},
    "w.log.reset": {"ru": "Сброс", "en": "Reset"},
    "w.tip.reset": {
        "ru": "Снять подсветку поиска и очистить строку.",
        "en": "Remove the search highlight and clear the field.",
    },
    "w.tip.bigger": {
        "ru": "Крупнее шрифт журнала. Размер запоминается.",
        "en": "Bigger journal font. The size is remembered.",
    },
    "w.tip.smaller": {
        "ru": "Мельче шрифт журнала. Размер запоминается.",
        "en": "Smaller journal font. The size is remembered.",
    },
    "w.log.clear": {"ru": "Очистить", "en": "Clear"},
    "w.tip.clear": {
        "ru": "Очистить окно вывода (файлы не затрагиваются).",
        "en": "Clear the output pane (files are not touched).",
    },
    "w.tip.copy_all": {
        "ru": "Скопировать весь журнал в буфер обмена.",
        "en": "Copy the whole journal to the clipboard.",
    },
    "w.log.report": {"ru": "Отчёт", "en": "Report"},
    "w.tip.report": {
        "ru": "Сохранить журнал в файл (reports/ или выбранная папка).",
        "en": "Save the journal to a file (reports/ or the chosen "
              "folder).",
    },
    "w.log.hints": {
        "ru": "Ctrl+F — поиск, Ctrl+S — сохранить настройки",
        "en": "Ctrl+F — search, Ctrl+S — save settings",
    },
    "w.log.cleared": {"ru": "журнал очищен", "en": "journal cleared"},
    "w.log.empty": {"ru": "журнал пуст", "en": "journal is empty"},
    "w.log.copied": {"ru": "скопировано в буфер",
                     "en": "copied to the clipboard"},
    "w.log.found": {"ru": "найдено: {n}", "en": "found: {n}"},
    "w.log.not_found": {"ru": "не найдено", "en": "not found"},
}

_WIDGETS_REVIEW = {
    "rv.title": {"ru": "Выберите вхождения", "en": "Pick the occurrences"},
    "rv.found": {"ru": "Найдено вхождений: {n}",
                 "en": "Occurrences found: {n}"},
    "rv.truncated": {"ru": "(показаны первые {n})",
                     "en": "(showing the first {n})"},
    "rv.selected": {"ru": "выбрано {n} из {t}",
                    "en": "selected {n} of {t}"},
    "rv.all": {"ru": "все", "en": "all"},
    "rv.to_remove": {"ru": "→ удалить", "en": "→ remove"},
    "rv.bg": {"ru": "Применение витрины", "en": "Applying the showcase"},
    "rv.apply_error": {"ru": "Ошибка применения: {msg}\n",
                       "en": "Applying failed: {msg}\n"},
    "rv.apply_btn": {"ru": "Применить выбранные", "en": "Apply selected"},
    "rv.cancel": {"ru": "Отмена", "en": "Cancel"},
}

STRINGS.update(_WIDGETS)
STRINGS.update(_WIDGETS_REVIEW)



