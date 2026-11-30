"""Вкладка «Настройки»: пути к внешним скриптам, проверки, общие параметры.
18.09: переделана на CustomTkinter (widgets_ctk)."""
import sys

import customtkinter as ctk

from pathlib import Path

from gui_config import CFG, CONFIG_FILE
from core.i18n import tr
from widgets_ctk import (PathField, EntryField, CheckField, HelpBox,
                         Section, Tooltip, ActionButton, button_row,
                         FONT_SMALL)
from wrappers import (default_scripts, find_scripts, script_path,
                     script_source, script_preset)

HERE = Path(__file__).resolve().parent
# 26.10: exe-режим (PyInstaller one-file): HERE указывает во временный
# _MEIPASS. Доки пакуются в exe (DOC_DIR = _MEIPASS), «Открыть папку
# проекта» показывает папку рядом с exe (APP_DIR).
if getattr(sys, "frozen", False):
    DOC_DIR = Path(getattr(sys, "_MEIPASS", str(HERE)))
    APP_DIR = Path(sys.executable).parent
else:
    DOC_DIR = HERE
    APP_DIR = HERE

SCRIPT_FIELDS = (("emoji-cleaner:", "emoji_cleaner"),
                 ("clean_text_files:", "clean_text"),
                 ("md_replace:", "md_replace"),
                 ("char_search:", "char_search"),
                 ("refile:", "refile"))

PRESET_LABELS = {"auto": "Авто", "manual": "Вручную", "off": "Выкл"}
PRESET_KEYS = {v: k for k, v in PRESET_LABELS.items()}


LANG_LABELS = {"Русский": "ru", "English": "en"}


class SettingsTab(ctk.CTkFrame):
    LABEL = "Настройки"

    def _build(self, parent):
        HelpBox(parent, text=(
            "Внешние скрипты (эмодзи, замены, имена, refile) лежат отдельно "
            "от textools. Пресет «Авто» ищет их рядом с проектом и "
            "подставляет пути; «Вручную» оставляет поля как есть; «Выкл» "
            "отключает внешние инструменты. Все настройки сохраняются "
            "автоматически."))

        s1 = Section(parent, "Пути к внешним скриптам")
        row_p = ctk.CTkFrame(s1.inner, fg_color="transparent")
        row_p.pack(fill="x", pady=(2, 4))
        ctk.CTkLabel(row_p, text="Пресет:", font=FONT_SMALL).pack(side="left")
        self.preset = ctk.CTkSegmentedButton(
            row_p, values=list(PRESET_LABELS.values()),
            command=self._on_preset, width=250, height=28,
            dynamic_resizing=False, font=FONT_SMALL)
        self.preset.pack(side="left", padx=(8, 12))
        self.preset_hint = ctk.CTkLabel(
            row_p, text="", font=FONT_SMALL,
            text_color=("gray45", "gray60"))
        self.preset_hint.pack(side="left")

        self._script_fields = {}
        for label, key in SCRIPT_FIELDS:
            default = default_scripts().get(key, "")
            tip = (f"Путь к скрипту. Авто: {default}" if default else
                   "Путь к скрипту. Автопоиск не нашёл файл — укажите вручную "
                   "или нажмите «Найти скрипты».")
            field = PathField(s1.inner, label, f"script_{key}", CFG,
                              file_mode="file", tooltip=tip)
            self._script_fields[key] = field

        ctk.CTkLabel(s1.inner, anchor="w", font=FONT_SMALL,
                     text_color=("gray45", "gray60"), wraplength=500,
                     text="Пусто = автопоиск рядом с проектом; если скрипт "
                          "лежит в другом месте, укажите путь вручную."
                     ).pack(anchor="w", pady=(2, 0))

        current = PRESET_LABELS[script_preset()]
        self.preset.set(current)
        if current == PRESET_LABELS["auto"]:
            self._autofill_silent()
        self._update_preset_hint()

        row1 = button_row(s1.inner)
        ActionButton(row1, "Найти скрипты",
                     lambda: self._fill_auto(switch=False),
                     kind="safe", width=180,
                     tooltip="Найти скрипты в знакомых папках рядом с "
                             "проектом и заполнить пустые поля.").pack(
                                 side="left", padx=(0, 8))
        ActionButton(row1, "Проверить пути", self._check_scripts,
                     kind="safe", width=200,
                     tooltip="Проверить все пути: настроен ли скрипт и "
                             "существует ли файл.").pack(side="left")

        s2 = Section(parent, "Общее")
        self.f_default_vault = PathField(
            s2.inner, "Vault по умолчанию:", "default_vault", CFG, file_mode="dir",
            tooltip="Подставляется в пустые поля папок на других вкладках "
                    "(тексты, хранилище, проверки).")
        ctk.CTkLabel(s2.inner, anchor="w", font=FONT_SMALL,
                     text_color=("gray45", "gray60"),
                     text="Пусто = поля хранилища остаются пустыми."
                     ).pack(anchor="w", pady=(0, 2))
        CheckField(s2.inner, "Показывать команды в логе", "show_cmd", CFG, default=True,
                   tooltip="Показывать в окне вывода командную строку перед результатом."
                   ).pack(anchor="w")
        CheckField(s2.inner, "Переходить в журнал при запуске", "jump_log",
                   CFG, default=True,
                   tooltip="После нажатия кнопки инструмента открывается "
                           "вкладка «Журнал» с ходом работы. Без галочки "
                           "остаётесь на текущей вкладке."
                   ).pack(anchor="w")
        CheckField(s2.inner, "Звуковые сигналы", "sound", CFG, default=True,
                   tooltip="Короткие системные звуки: ошибка операции, "
                           "«Уже запущено», завершение. С ошибкой звук "
                           "всегда заметный."
                   ).pack(anchor="w")
        CheckField(s2.inner, "Тост при завершении", "toast_done", CFG, default=True,
                   tooltip="Всплывающее сообщение «Готово: инструмент» "
                           "справа снизу экрана. Ошибки и предупреждения "
                           "показываются независимо от этой галочки."
                   ).pack(anchor="w")
        # 04.11: редактор для конфига/журнала/паразитов вместо жёсткого
        # notepad.exe
        self.f_editor = EntryField(
            s2.inner, "Редактор (путь к программе):", "ui.editor", CFG,
            width_label=230, placeholder="необязательно",
            tooltip="Чем открывать конфиг, журнал операций и список "
                    "паразитов: путь к редактору (например notepad++). "
                    "Пусто = Блокнот на Windows, системный способ на "
                    "других ОС.")
        self.f_editor.pack(fill="x")
        # 04.11: поведенческие тайминги из жёстких констант — в настройки
        self.f_toast_ms = EntryField(
            s2.inner, "Тост, мс:", "toast_ms", CFG,
            width_label=230, placeholder="4200",
            tooltip="Сколько висит всплывающее сообщение: 1500–15000 мс "
                    "(по умолчанию 4200). Применяется к следующим тостам "
                    "без перезапуска.")
        self.f_toast_ms.pack(fill="x")
        self.f_stop_wait = EntryField(
            s2.inner, "Ожидание «Стоп», сек:", "stop_wait_sec", CFG,
            width_label=230, placeholder="15",
            tooltip="Сколько программа ждёт окончания текущего файла после "
                    "нажатия «Стоп» перед принудительной остановкой: "
                    "5–60 (по умолчанию 15).")
        self.f_stop_wait.pack(fill="x")
        self.f_review_to = EntryField(
            s2.inner, "Витрина, мин:", "review_timeout_min", CFG,
            width_label=230, placeholder="10",
            tooltip="Сколько ждать сбора вхождений для витрины штампов: "
                    "1–60 минут (по умолчанию 10). Для очень больших "
                    "хранилищ увеличьте.")
        self.f_review_to.pack(fill="x")
        # 21.11: предохранители от зависаний (core/fuse.py): пределы
        # размера файла и времени обхода хранилищ; 0 = выключить
        self.f_fuse_mb = EntryField(
            s2.inner, "Предохранитель: файл, МБ:", "fuse.max_mb", CFG,
            width_label=230, placeholder="64",
            tooltip="Файлы крупнее N МБ обход хранилища пропускает и "
                    "сообщает в журнале (по умолчанию 64). 0 — "
                    "предохранитель выключен. Растёт и на CLI: "
                    "--max-mb перекрывает это значение.")
        self.f_fuse_mb.pack(fill="x")
        self.f_fuse_min = EntryField(
            s2.inner, "Предохранитель: время, мин:", "fuse.max_min", CFG,
            width_label=230, placeholder="20",
            tooltip="Обход хранилища сам останавливается через N минут "
                    "(по умолчанию 20) — как кнопка «Стоп», только "
                    "срабатывает сама. 0 — выключить. На CLI перекрывается "
                    "флагом --max-min.")
        self.f_fuse_min.pack(fill="x")

        # --- Проверки заметок (24.10) ---
        s_checks = Section(parent, "Проверки заметок")
        self.f_cjk_ext = EntryField(
            s_checks.inner, "Расширения для иероглифов:", "cjk_ext", CFG,
            width_label=230, placeholder=".md,.txt",
            tooltip="Список расширений для поиска иероглифов через запятую. "
                    "Пусто = стандартный набор: .md, .txt, .json, .yaml "
                    "и другие текстовые файлы.")
        self.f_cjk_ext.pack(fill="x")
        CheckField(
            s_checks.inner, "Валидатор Obsidian: не создавать .bak",
            "obs_no_bak", CFG, default=False,
            tooltip="Для папок под git: историю хранит сам git, копии "
                    ".bak рядом с заметками не нужны. Внимание: без "
                    "бэкапа откатить правку будет нечем."
            ).pack(anchor="w")
        ctk.CTkLabel(
            s_checks.inner, justify="left", anchor="w", font=FONT_SMALL,
            text_color=("gray45", "gray60"),
            text="Расширения и поведение .bak применяются к карточкам "
                 "«Валидатор заметок Obsidian» и «Иероглифы и порча "
                 "кодировки» на вкладке «Хранилище»."
            ).pack(anchor="w", pady=(0, 2))

        # --- Вид и журнал (24.10) ---
        s_view = Section(parent, "Вид и журнал")
        self.f_report_dir = PathField(
            s_view.inner, "Папка отчётов:", "report_dir", CFG,
            file_mode="dir",
            tooltip="Куда предлагать сохранение отчётов из журнала. "
                    "Пусто = reports/ рядом с программой.")
        ctk.CTkLabel(s_view.inner, anchor="w", font=FONT_SMALL,
                     text_color=("gray45", "gray60"),
                     text="Пусто = reports/ рядом с программой."
                     ).pack(anchor="w", pady=(0, 2))
        self.f_log_limit = EntryField(
            s_view.inner, "Строк в журнале:", "ui.log_limit", CFG,
            width_label=170, placeholder="5000",
            tooltip="Сколько последних строк хранить в окне журнала. "
                    "Старые строки сверх лимита убираются только из окна, "
                    "файлы не затрагиваются. По умолчанию 5000.")
        self.f_log_limit.pack(fill="x")
        # 04.11: шрифт и масштаб интерфейса — применяются после перезапуска
        self.f_ui_scale = EntryField(
            s_view.inner, "Масштаб интерфейса:", "ui.scale", CFG,
            width_label=170, placeholder="1.0",
            tooltip="Масштаб всех элементов окна: от 0.5 до 2.0 "
                    "(например 1.25 для больших мониторов). "
                    "Применяется после перезапуска программы.")
        self.f_ui_scale.pack(fill="x")
        r_font = ctk.CTkFrame(s_view.inner, fg_color="transparent")
        r_font.pack(fill="x")
        self.f_font_family = EntryField(
            r_font, "Шрифт интерфейса:", "ui.font_family", CFG,
            width_label=170, placeholder="Segoe UI",
            tooltip="Семейство шрифта интерфейса. Пусто = Segoe UI "
                    "(стандарт Windows). Примеры: Arial, Tahoma. "
                    "Применяется после перезапуска.")
        self.f_font_family.pack(side="left", fill="x", expand=True,
                                padx=(0, 12))
        self.f_font_size = EntryField(
            r_font, "Размер:", "ui.font_size", CFG,
            width_label=70, placeholder="12",
            tooltip="Базовый размер шрифта интерфейса: от 8 до 24 "
                    "(по умолчанию 12; заголовки и подписи "
                    "масштабируются от него). Применяется после "
                    "перезапуска.")
        self.f_font_size.pack(side="left")
        self.f_mono_family = EntryField(
            s_view.inner, "Шрифт журнала и путей:", "ui.mono_family", CFG,
            width_label=170, placeholder="Consolas",
            tooltip="Моноширинный шрифт журнала и полей путей. "
                    "Пусто = Consolas. Альтернативы: Courier New, "
                    "Lucida Console. Применяется после перезапуска.")
        self.f_mono_family.pack(fill="x")
        self.f_hist_limit = EntryField(
            s_view.inner, "Путей в истории поля:", "path_history_limit", CFG,
            width_label=170, placeholder="10",
            tooltip="Сколько недавних путей хранить для каждого поля "
                    "(меню ▾): от 3 до 50, по умолчанию 10.")
        self.f_hist_limit.pack(fill="x")
        # 06.11: тема — теперь и здесь, не только в шапке; два
        # переключателя синхронизируются через _on_theme_change
        r_theme = ctk.CTkFrame(s_view.inner, fg_color="transparent")
        r_theme.pack(fill="x", pady=(2, 0))
        ctk.CTkLabel(r_theme, text="Тема:", font=FONT_SMALL).pack(side="left")
        _theme = str(CFG.get("theme", "dark") or "dark").lower()
        self.seg_theme = ctk.CTkSegmentedButton(
            r_theme, values=["Светлая", "Тёмная"], width=170, height=26,
            dynamic_resizing=False, font=FONT_SMALL, command=self._on_theme)
        self.seg_theme.set("Тёмная" if _theme == "dark" else "Светлая")
        self.seg_theme.pack(side="left", padx=(8, 0))
        # 06.11: Tooltip сюда не вешается — CTkSegmentedButton не
        # поддерживает bind (NotImplementedError), подпись «Тема:» рядом
        self.c_log_wrap = CheckField(
            s_view.inner, "Переносить длинные строки в журнале",
            "ui.log_wrap", CFG, default=True,
            tooltip="Длинные строки отчёта переносятся на следующую "
                    "строку. Без галочки строка уезжает за край и "
                    "смотрится горизонтальной прокруткой. Применяется "
                    "сразу, без перезапуска.")
        self.c_log_wrap.pack(anchor="w")
        CheckField(
            s_view.inner, "Открывать отчёт после сохранения",
            "ui.report_open", CFG, default=False,
            tooltip="Кнопка «Отчёт» на вкладке «Журнал»: после сохранения "
                    "файл сразу открывается в редакторе (настройка "
                    "«Редактор» на вкладке «Общее»), не надо искать его "
                    "в папке."
            ).pack(anchor="w")

        CheckField(
            s_view.inner, "Спрашивать при закрытии во время работы",
            "confirm_close", CFG, default=True,
            tooltip="Если нажать крестик, пока инструмент ещё пишет файлы, "
                    "программа спросит подтверждение и предложит мягкую "
                    "остановку. Без галочки окно закрывается сразу."
            ).pack(anchor="w")
        CheckField(
            s_view.inner, "Запоминать размер окна", "remember_geometry",
            CFG, default=True,
            tooltip="Сохранять ширину, высоту и положение окна между "
                    "запусками. Если окно уехало за край, снимите галочку "
                    "или нажмите «Сбросить размер окна»."
            ).pack(anchor="w")
        CheckField(
            s_view.inner, "Открывать последнюю вкладку", "remember_tab",
            CFG, default=True,
            tooltip="При запуске возвращаться на тот раздел, где вы "
                    "закончили. Без галочки всегда открывается первая "
                    "вкладка."
            ).pack(anchor="w")
        row_view = button_row(s_view.inner)
        ActionButton(row_view, "Сбросить размер окна", self._reset_geometry,
                     kind="neutral", width=230,
                     tooltip="Вернуть окно к рабочему размеру по центру "
                             "экрана, если оно уехало за край или стало "
                             "слишком маленьким.").pack(side="left")

        # 24.10: мягкая проверка полей — при уходе фокуса, без блокировки ввода
        self.f_default_vault.entry.bind("<FocusOut>", self._check_vault, add="+")
        self.f_report_dir.entry.bind("<FocusOut>", self._check_report_dir, add="+")
        self.f_log_limit.entry.bind("<FocusOut>", self._check_log_limit, add="+")
        self.f_cjk_ext.entry.bind("<FocusOut>", self._check_cjk_ext, add="+")
        self.f_editor.entry.bind("<FocusOut>", self._check_editor, add="+")
        self.f_ui_scale.entry.bind("<FocusOut>", self._check_ui_scale, add="+")
        self.f_font_family.entry.bind("<FocusOut>", self._check_font_family, add="+")
        self.f_font_size.entry.bind("<FocusOut>", self._check_font_size, add="+")
        self.f_mono_family.entry.bind("<FocusOut>", self._check_mono_family, add="+")
        self.f_hist_limit.entry.bind(
            "<FocusOut>", lambda e: self._check_int_range(
                self.f_hist_limit, 3, 50, 10, "Путей в истории"), add="+")
        # 06.11: перенос строк журнала применяется сразу при переключении
        self.c_log_wrap.var.trace_add("write", self._apply_log_wrap)
        self.f_toast_ms.entry.bind(
            "<FocusOut>", lambda e: self._check_int_range(
                self.f_toast_ms, 1500, 15000, 4200, "Тост, мс"), add="+")
        self.f_stop_wait.entry.bind(
            "<FocusOut>", lambda e: self._check_int_range(
                self.f_stop_wait, 5, 60, 15, "Ожидание «Стоп», сек"), add="+")
        self.f_review_to.entry.bind(
            "<FocusOut>", lambda e: self._check_int_range(
                self.f_review_to, 1, 60, 10, "Витрина, мин"), add="+")
        # 21.11: предохранители — 0 разрешён (выключить)
        self.f_fuse_mb.entry.bind(
            "<FocusOut>", lambda e: self._check_int_range(
                self.f_fuse_mb, 0, 4096, 64, "Предохранитель: файл, МБ"),
            add="+")
        self.f_fuse_min.entry.bind(
            "<FocusOut>", lambda e: self._check_int_range(
                self.f_fuse_min, 0, 240, 20, "Предохранитель: время, мин"),
            add="+")

        # --- Язык (18.11, docs/LOC_PLAN.md): текстов и интерфейса.
        # Две независимые оси: text_lang — по каким правилам работают
        # скрипты; ui_lang — какие строки видит человек (перевод вкладок
        # идёт по пайплайну, вкладка за вкладкой). Строки раздела —
        # через tr(): этот раздел — пилот подмены строк интерфейса.
        s_lang = Section(parent, tr("settings.lang.section"))
        r_tlang = ctk.CTkFrame(s_lang.inner, fg_color="transparent")
        r_tlang.pack(fill="x", pady=(2, 0))
        ctk.CTkLabel(r_tlang, text=tr("settings.lang.text"),
                     font=FONT_SMALL).pack(side="left")
        self.seg_text_lang = ctk.CTkSegmentedButton(
            r_tlang, values=list(LANG_LABELS), width=170, height=26,
            dynamic_resizing=False, font=FONT_SMALL,
            command=self._on_text_lang)
        self.seg_text_lang.set(self._lang_label(CFG.get("text_lang", "ru")))
        self.seg_text_lang.pack(side="left", padx=(8, 0))
        r_ulang = ctk.CTkFrame(s_lang.inner, fg_color="transparent")
        r_ulang.pack(fill="x", pady=(2, 0))
        ctk.CTkLabel(r_ulang, text=tr("settings.lang.ui"),
                     font=FONT_SMALL).pack(side="left")
        self.seg_ui_lang = ctk.CTkSegmentedButton(
            r_ulang, values=list(LANG_LABELS), width=170, height=26,
            dynamic_resizing=False, font=FONT_SMALL,
            command=self._on_ui_lang)
        self.seg_ui_lang.set(self._lang_label(CFG.get("ui_lang", "ru")))
        self.seg_ui_lang.pack(side="left", padx=(8, 0))
        # Tooltip на CTkSegmentedButton не вешается (NotImplementedError)
        # — объяснение рядом, под переключателями
        ctk.CTkLabel(
            s_lang.inner, justify="left", anchor="w", font=FONT_SMALL,
            text_color=("gray45", "gray60"), wraplength=500,
            text=tr("settings.lang.hint")
            ).pack(anchor="w", pady=(2, 0))

        # --- Помодоро (18.11): длительности и автостарт таймера писателя
        # переехали с вкладки «Помодоро» — все настройки в одном месте,
        # таймер подхватывает правки без перезапуска
        s_pomo = Section(parent, "Помодоро (таймер писателя)")
        self.f_pomo_work = EntryField(
            s_pomo.inner, "Работа, мин:", "pomo.work_min", CFG,
            width_label=230, placeholder="25",
            tooltip="Длительность сфокусированной работы: целое число "
                    "от 1 до 240. Пусто или не число — классические 25. "
                    "Новая длительность берёт следующая фаза; пока "
                    "таймер стоит в начале фазы — сразу.")
        self.f_pomo_short = EntryField(
            s_pomo.inner, "Короткий перерыв, мин:", "pomo.short_min", CFG,
            width_label=230, placeholder="5",
            tooltip="Пауза после каждого помидора: целое число от 1 "
                    "до 240. Пусто или не число — классические 5.")
        self.f_pomo_long = EntryField(
            s_pomo.inner, "Длинный перерыв, мин:", "pomo.long_min", CFG,
            width_label=230, placeholder="15",
            tooltip="Отдых после всей серии помидоров: целое число "
                    "от 1 до 240. Пусто или не число — классические 15.")
        self.f_pomo_rounds = EntryField(
            s_pomo.inner, "Помидоров до длинного перерыва:", "pomo.rounds",
            CFG, width_label=230, placeholder="4",
            tooltip="Сколько помидоров в серии: от 1 до 12. Пусто или "
                    "не число — классические 4.")

        # 22.11: пресеты таймера. 50/10 — длинные циклы:
        # 50 работы, 10 перерыв, 30 длинный после 4 помидоров.
        # Кнопка заполняет поля; правка едет в конфиг и таймер через
        # обычные трейсы, ничего нового не придумываем.
        def _apply_preset(preset):
            for field, val in (
                    (self.f_pomo_work, preset["work_min"]),
                    (self.f_pomo_short, preset["short_min"]),
                    (self.f_pomo_long, preset["long_min"]),
                    (self.f_pomo_rounds, preset["rounds"])):
                field.var.set(str(val))
                field._on_edit()
            _push_pomodoro()

        from core.pomodoro import PRESETS
        row_preset = button_row(s_pomo.inner)
        ctk.CTkLabel(row_preset, text="Пресет:", font=FONT_SMALL).pack(
            side="left")
        self.b_preset_25 = ActionButton(
            row_preset, "25/5 (классика)",
            command=lambda: _apply_preset(PRESETS["25/5"]),
            kind="neutral", width=170,
            tooltip="Классический Помодоро: 25 работы, 5 перерыв, "
                    "15 длинный после 4 помидоров.")
        self.b_preset_25.pack(side="left", padx=(8, 6), pady=3)
        self.b_preset_50 = ActionButton(
            row_preset, "50/10",
            command=lambda: _apply_preset(PRESETS["50/10"]),
            kind="primary", width=110,
            tooltip="Режим 50/10: 50 работы, 10 перерыв, 30 длинный "
                    "после 4 помидоров — длинные интервалы глубокой "
                    "работы.")
        self.b_preset_50.pack(side="left", pady=3)
        self.c_pomo_auto_break = CheckField(
            s_pomo.inner, "Автоматически начинать перерыв",
            "pomo.auto_break", CFG, default=True,
            tooltip="Фаза работы кончилась — перерыв стартует сам, "
                    "чтобы отдохнуть не забыть.")
        self.c_pomo_auto_work = CheckField(
            s_pomo.inner, "Автоматически начинать работу",
            "pomo.auto_work", CFG, default=False,
            tooltip="Перерыв кончился — новая работа стартует сама. "
                    "По умолчанию выключено: когда садиться писать, "
                    "решает автор.")
        self.c_pomo_sound = CheckField(
            s_pomo.inner, "Звук в конце фазы", "pomo.sound", CFG,
            default=True,
            tooltip="В конце фазы — системный звук и всплывающая "
                    "подсказка. Общий звук программы (галочка "
                    "«Звуковые сигналы» в «Общем») тоже учитывается.")
        ctk.CTkLabel(
            s_pomo.inner, justify="left", anchor="w", font=FONT_SMALL,
            text_color=("gray45", "gray60"),
            text="Правка применяется к следующей фазе; пока таймер "
                 "стоит в начале фазы, новая длительность видна сразу. "
                 "Кнопки таймера и счётчики дня — на вкладке "
                 "«Помодоро»."
            ).pack(anchor="w", pady=(0, 2))
        self.f_pomo_work.entry.bind(
            "<FocusOut>", lambda e: self._check_int_range(
                self.f_pomo_work, 1, 240, 25, "Работа, мин"), add="+")
        self.f_pomo_short.entry.bind(
            "<FocusOut>", lambda e: self._check_int_range(
                self.f_pomo_short, 1, 240, 5, "Короткий перерыв, мин"),
            add="+")
        self.f_pomo_long.entry.bind(
            "<FocusOut>", lambda e: self._check_int_range(
                self.f_pomo_long, 1, 240, 15, "Длинный перерыв, мин"),
            add="+")
        self.f_pomo_rounds.entry.bind(
            "<FocusOut>", lambda e: self._check_int_range(
                self.f_pomo_rounds, 1, 12, 4, "Помидоров в серии"),
            add="+")

        # 18.11: правки полей Помодоро сразу едут в таймер вкладки
        # «Помодоро». after_idle, а не прямой вызов: трейсы поля
        # срабатывают раньше его же автосохранения, и конфиг в момент
        # трейса ещё старый — очередь событий даёт автосохранению
        # дописаться первым.
        def _push_pomodoro(*_):
            try:
                from gui_ctk import _app
                pomo = getattr(_app, "_tabs", {}).get("Помодоро")
                if pomo is not None and hasattr(pomo, "_apply_cfg"):
                    pomo.after_idle(pomo._apply_cfg)
            except Exception:
                pass

        for f in (self.f_pomo_work, self.f_pomo_short, self.f_pomo_long,
                  self.f_pomo_rounds, self.c_pomo_auto_break,
                  self.c_pomo_auto_work, self.c_pomo_sound):
            try:
                f.var.trace_add("write", _push_pomodoro)
            except Exception:
                pass

        # --- Сохранение / сброс ---
        s3 = Section(parent, "Сохранение настроек")
        ctk.CTkLabel(s3.inner, justify="left", anchor="w", font=FONT_SMALL,
                     wraplength=500, text=(
            "Все настройки сохраняются автоматически при каждом изменении "
            "(путь, галочка, тема). Кнопки ниже — для ручного управления."
        )).pack(anchor="w", pady=(0, 4))
        r3 = button_row(s3.inner, pady=(2, 0))
        ActionButton(r3, "Сохранить сейчас", self._save_now,
                     kind="primary", width=190,
                     tooltip="Принудительно записать все текущие значения "
                             "в gui_config.json.").pack(side="left", padx=(0, 8))
        # 07.11: submenu=True — синяя кнопка со стрелкой «▸»: открывает
        # файл настроек, а не запускает инструмент
        b_open = ActionButton(r3, text="Открыть конфиг",
                              command=self._open_config,
                              submenu=True, width=160)
        b_open.pack(side="left", padx=(0, 8))
        Tooltip(b_open, "Открыть файл настроек в Блокноте. "
                        "Можно править вручную; изменения подхватятся после перезапуска.")
        b_reset = ActionButton(r3, "Сбросить всё", self._reset_all,
                               kind="danger", width=160)
        b_reset.pack(side="left")
        Tooltip(b_reset, "Очистить все сохранённые настройки (пути, галочки, тема). "
                         "Действие спрашивает подтверждение; после сброса "
                         "перезапустите программу.")

        # --- Обслуживание бэкапов (01.10) ---
        s_bak = Section(parent, "Обслуживание бэкапов (.bak и md_replace_backups)")
        self.f_bak_dir = PathField(s_bak.inner, "Папка хранилища:", "bak_dir", CFG,
                                   file_mode="both",
                                   tooltip="Папка, в которой искать .bak рядом с "
                                           "файлами и снимки md_replace_backups.")
        self.f_bak_file = EntryField(s_bak.inner, "Файл (необязательно):", "bak_file",
                                     CFG, placeholder="все",
                                     tooltip="Восстановить только один файл по имени. "
                                             "Пусто = все найденные.")
        self.c_bak_restore = CheckField(s_bak.inner, "Восстановить",
                                        "bak_restore", CFG, default=False,
                                        tooltip="Без галочки — только обзор. "
                                                "С галочкой — вернуть прежнее "
                                                "содержимое (текущее сохраняется "
                                                "как .pre-restore.bak).")
        self.c_bak_restore.pack(anchor="w")
        row_bak = button_row(s_bak.inner)
        b_bak = ActionButton(
            row_bak, "Показать / восстановить бэкапы", self._run_backup,
            kind="safe", width=300,
            tooltip="Обзор всех бэкапов; с галочкой «Восстановить» — "
                    "откат к прежнему содержимому.")
        b_bak.pack(side="left")
        b_bak.link_danger(self.c_bak_restore.var)
        self.f_bak_days = EntryField(s_bak.inner, "Старше (дней):", "bak_days", CFG,
                                     placeholder="30",
                                     tooltip="Архивируются бэкапы старше этого "
                                             "числа дней.")
        self.c_bak_move = CheckField(s_bak.inner, "Архивировать (перенести)",
                                     "bak_move", CFG, default=False,
                                     tooltip="Без галочки — только обзор. "
                                             "С галочкой — переносит старые бэкапы "
                                             "в archive/backups (НИЧЕГО не удаляется, "
                                             "структура сохраняется).")
        self.c_bak_move.pack(anchor="w")
        row_bak2 = button_row(s_bak.inner)
        b_arch = ActionButton(
            row_bak2, "Показать старые бэкапы / Архивировать", self._run_archive,
            kind="safe", width=320,
            tooltip="Бэкапы старше N дней переносятся в централизованный "
                    "архив textools — с сохранением структуры и без "
                    "перезаписи.")
        b_arch.pack(side="left")
        b_arch.link_danger(self.c_bak_move.var)

        # --- старые копии и ярлыки (07.11) ---
        s_doc = Section(parent, "Старые копии и ярлыки (почему «GUI не обновляется»)",
                        subtitle="форматы: папки-копии и .lnk на диске")
        ctk.CTkLabel(s_doc.inner, justify="left", anchor="w", font=FONT_SMALL,
                       wraplength=500, text=(
            "Ищет старые копии TextTools на диске (Рабочий стол, Загрузки, "
            "Документы, меню «Пуск») и ярлыки, которые их запускают: из-за "
            "них неделями не видно обновлений интерфейса. Старая копия — "
            "та, где нет маркера версии. Отчёт ничего не меняет; убрать "
            "найденное — python textools.py copy-doctor --fix (папка "
            "переименовывается в *_СТАРАЯ, ярлык переезжает в "
            "_старые_ярлыки_TextTools — всё обратимо).\n"
            "Кнопка «Создать свежий ярлык» ставит на рабочий стол ярлык "
            "в ЭТУ копию — он сам обновляется перед запуском, старые "
            "ярлыки после этого можно просто удалить."
        )).pack(anchor="w", pady=(0, 4))
        row_doc = button_row(s_doc.inner)
        ActionButton(row_doc, "Найти старые копии и ярлыки", self._run_doctor,
                     kind="safe", width=260,
                     tooltip="Скан типовых папок: копии TextTools и ярлыки "
                             ".lnk к ним. Только отчёт, ничего не меняет."
                     ).pack(side="left", padx=(0, 8))
        # 07.11: свежий ярлык — главное лекарство от «запускается старое GUI»:
        # ярлык на рабочем столе ведёт в актуальную копию, сам обновляется
        ActionButton(row_doc, "Создать свежий ярлык", self._make_shortcut,
                     kind="primary", width=230,
                     tooltip="Создаёт «TextTools.lnk» на рабочем столе, который "
                             "ведёт в эту копию (textools_gui.bat сам подтягивает "
                             "обновления перед запуском). Старые ярлыки после "
                             "этого можно удалить."
                     ).pack(side="left")

        # --- Журнал операций (02.10) ---
        s_h = Section(parent, "Журнал операций")
        ctk.CTkLabel(s_h.inner, justify="left", anchor="w", font=FONT_SMALL,
                     wraplength=500, text=(
            "Каждый запуск инструмента из GUI пишется в logs/history.log: "
            "время, команда, код завершения и длительность. "
            "Удобно вспомнить, что и когда делалось с текстами."
        )).pack(anchor="w", pady=(0, 4))
        b_hist = ActionButton(s_h.inner, "Открыть журнал", self._open_history,
                              submenu=True, width=180)
        b_hist.pack(anchor="w")
        Tooltip(b_hist, "Открыть logs/history.log в Блокноте. "
                        "Файл можно удалять целиком — при следующей операции "
                        "он создастся заново.")

        # --- О программе (24.10) ---
        s_about = Section(parent, "О программе")
        ctk.CTkLabel(
            s_about.inner, justify="left", anchor="w", font=FONT_SMALL,
            text=(f"TextTools {self._version()}  •  Python "
                  f"{sys.version.split()[0]}\n"
                  "Лицензия MIT, © 2026 DarkDaro\n"
                  "https://github.com/DarkDaro/TextTools")
            ).pack(anchor="w", pady=(0, 6))
        row_about = button_row(s_about.inner)
        # 05.11: подписи и ширины ужаты — ряд не вылезал за минимальное
        # окно 900px при масштабе интерфейса 1.25
        ActionButton(row_about, "Зависимости", self._check_deps,
                     kind="safe", width=160,
                     tooltip="Проверить, установлены ли обязательные пакеты "
                             "и какие у них версии."
                     ).pack(side="left", padx=(0, 8))
        ActionButton(row_about, "Сведения в буфер", self._copy_info,
                     kind="neutral", width=175,
                     tooltip="Скопировать версию, Python, систему и версии "
                             "зависимостей в буфер обмена — удобно приложить "
                             "к сообщению об ошибке."
                     ).pack(side="left", padx=(0, 8))
        # 08.11: два ряда вместо одного — при масштабе 1.25 не влезало в 900px
        row_about2 = button_row(s_about.inner, pady=(4, 0))
        ActionButton(row_about2, "README", self._open_readme,
                     submenu=True, width=110,
                     tooltip="README.md: описание проекта и список "
                             "возможностей.").pack(side="left", padx=(0, 8))
        ActionButton(row_about2, "Полная проверка (doctor)", self._run_app_check,
                     kind="safe", width=215,
                     tooltip="Целиком проверяет программу: файлы, словари, "
                             "зависимости, внешние скрипты, версии — то же "
                             "самое, что python textools.py doctor. "
                             "Только чтение.").pack(side="left", padx=(0, 8))
        ActionButton(row_about2, "Папка проекта", self._open_project_dir,
                     submenu=True, width=160,
                     tooltip="Открыть папку, из которой запущена программа."
                     ).pack(side="left")

        # --- Обновление и целостность (21.11) ---
        s_upd = Section(parent, "Обновление и целостность",
                        subtitle="GitHub как источник; сеть трогается "
                                 "только по кнопке")
        ctk.CTkLabel(s_upd.inner, justify="left", anchor="w",
                     font=FONT_SMALL, wraplength=500, text=(
            "«Проверить обновления» сверяет вашу версию с GitHub "
            "(сеть работает только в этот момент). «Обновить сейчас» "
            "докачивает файлы и обновляет программу поверх, не трогая "
            "настройки, журнал и отчёты; после обновления перезапустите "
            "TextTools. «Проверка целостности» без сети сверяет файлы, "
            "зависимости и версии этой копии — то же, что doctor."
        )).pack(anchor="w", pady=(0, 4))
        row_upd = button_row(s_upd.inner)
        ActionButton(row_upd, "Проверить обновления", self._run_update_check,
                     kind="safe", width=210,
                     tooltip="Сверить версию с GitHub: сеть включается "
                             "только на эту проверку."
                     ).pack(side="left", padx=(0, 8))
        ActionButton(row_upd, "Обновить сейчас", self._run_update_apply,
                     kind="primary", width=190,
                     tooltip="Скачает свежие файлы с GitHub и обновит "
                             "программу поверх (настройки и журнал "
                             "останутся). Потом перезапустите программу."
                     ).pack(side="left", padx=(0, 8))
        ActionButton(row_upd, "Проверка целостности", self._run_integrity,
                     kind="safe", width=200,
                     tooltip="Проверить эту копию без сети: файлы, "
                             "словари, зависимости, версии. То же, что "
                             "python textools.py doctor."
                     ).pack(side="left")
        # 21.11: повышение инструментов из рабочих скриптов —
        # метадоки и смоук всех команд
        row_upd2 = button_row(s_upd.inner, pady=(4, 0))
        ActionButton(row_upd2, "Проверить документацию", self._run_meta_check,
                     kind="safe", width=230,
                     tooltip="Сверить метафайлы проекта: версии и счётчики "
                             "в README, ссылки, разделы GUIDE, таблицу "
                             "техдолгов. Только чтение — то же, что "
                             "python textools.py meta-check."
                     ).pack(side="left", padx=(0, 8))
        ActionButton(row_upd2, "Проверка команд (смоук)", self._run_smoke,
                     kind="safe", width=235,
                     tooltip="Прогнать все команды на демо-полигоне: "
                             "читающие — по оригиналу, пишущие — по "
                             "временной копии; ничего своего не меняется. "
                             "То же, что python textools.py smoke."
                     ).pack(side="left")

        s4 = Section(parent, "Информация")
        ctk.CTkLabel(s4.inner, justify="left", anchor="w", font=FONT_SMALL, text=(
            f"Настройки хранятся в: {CONFIG_FILE}\n"
            "Отчёты сохраняются в: reports/ (рядом с программой)\n\n"
            "Безопасность:\n"
            "  • Всё, что меняет файлы, по умолчанию в dry-run (только отчёт)\n"
            "  • Реальная запись — только явный чекбокс «Применить изменения»\n"
            "  • Бэкапы: .bak рядом с файлами или md_replace_backups в хранилище\n"
            "  • Кнопка «Стоп» в статусной строке над вкладками "
            "прерывает запущенную операцию"
        )).pack(anchor="w")
        r4 = button_row(s4.inner, pady=(6, 0))
        b_rep = ActionButton(r4, "Открыть папку отчётов", self._open_reports,
                             submenu=True, width=200)
        b_rep.pack(side="left", padx=(0, 8))
        Tooltip(b_rep, "Папка отчётов из настроек (по умолчанию reports/). "
                       "Сюда же предлагается сохранять журнал.")
        b_par = ActionButton(r4, "Открыть список паразитов", self._open_parasites,
                             submenu=True, width=210)
        b_par.pack(side="left")
        Tooltip(b_par, "tools/parasites.yaml — свой список слов-паразитов "
                       "для статистики. При первом открытии создаётся шаблон "
                       "из встроенного списка.")
        # 08.11: инструкция — на второй ряд: при 1.25 ряд не влезал в 900px
        r4b = button_row(s4.inner, pady=(4, 0))
        # 24.10: инструкция по окну лежит рядом с программой
        b_guide = ActionButton(r4b, "Открыть инструкцию", self._open_guide,
                               submenu=True, width=180)
        b_guide.pack(side="left", padx=8)
        Tooltip(b_guide, "GUI_GUIDE.md: пошаговое руководство по окну "
                         "для пользователей без опыта программирования.")

    def _log(self, msg, tag=None):
        from gui_ctk import _app
        _app.log_line(msg, tag)

    # 30.11: тост для «молчащих» кнопок. До этого сбой уезжал только
    # в журнал вкладки «Журнал», которую пользователь в этот момент
    # не смотрит, — кнопка выглядела сломанной или молчащей.
    def _toast(self, msg, level="err"):
        """Журнал + тост в углу экрана: сбой видно сразу, без поиска
        по журналу. level — «err», «warn» или «info»."""
        self._log(msg if msg.endswith("\n") else msg + "\n", level)
        try:
            from gui_ctk import _app
            _app.toast(msg.strip(), level)
        except Exception:
            pass

    # --- проверки полей (24.10) ---

    def _check_vault(self, _e=None):
        p = self.f_default_vault.get()
        if p and not Path(p).is_dir():
            self._log(f"Vault по умолчанию не найден: {p}\n", "warn")

    def _check_report_dir(self, _e=None):
        p = self.f_report_dir.get()
        if p and not Path(p).is_dir():
            self._log(f"Папки отчётов пока нет: {p} "
                      "(она будет создана при сохранении).\n", "warn")

    def _check_log_limit(self, _e=None):
        v = self.f_log_limit.get().strip()
        if not v:
            return
        if not v.isdigit() or int(v) < 500:
            self.f_log_limit.set("5000")
            self._log("«Строк в журнале»: нужно целое число 500 или больше. "
                      "Возвращено 5000.\n", "warn")
        elif int(v) > 100000:
            self.f_log_limit.set("100000")
            self._log("«Строк в журнале»: больше 100000 держать в окне "
                      "не стоит. Поставлено 100000.\n", "warn")

    def _check_cjk_ext(self, _e=None):
        raw = self.f_cjk_ext.get().strip()
        if not raw:
            return
        parts = []
        for token in raw.replace(";", ",").split(","):
            token = token.strip().lower()
            if not token:
                continue
            if not token.startswith("."):
                token = "." + token
            if any(ch in token for ch in "\\/:*?\"<>| "):
                self._log(f"«Расширения для иероглифов»: пропущено «{token}» — "
                          "это не расширение.\n", "warn")
                continue
            parts.append(token)
        normalized = ",".join(dict.fromkeys(parts))
        if normalized != raw:
            self.f_cjk_ext.set(normalized)

    def _check_editor(self, _e=None):
        # 04.11: мягкая проверка пути к редактору, как у остальных полей
        p = self.f_editor.get()
        if p and not Path(p).is_file():
            self._log(f"Редактор не найден, файлы будут открыты "
                      f"по умолчанию: {p}\n", "warn")

    def _check_ui_scale(self, _e=None):
        # 04.11: масштаб 0.5–2.0; дробная часть — и с точкой, и с запятой
        raw = self.f_ui_scale.get().strip().replace(",", ".")
        if not raw:
            return
        try:
            v = float(raw)
        except ValueError:
            self.f_ui_scale.set("1.0")
            self._log("«Масштаб интерфейса»: нужно число от 0.5 до 2.0. "
                      "Возвращено 1.0.\n", "warn")
            return
        if v < 0.5 or v > 2.0:
            fixed = min(2.0, max(0.5, v))
            self.f_ui_scale.set(str(fixed))
            self._log(f"«Масштаб интерфейса»: диапазон 0.5–2.0, "
                      f"поставлено {fixed}.\n", "warn")

    def _check_font_family(self, _e=None):
        # 04.11: шрифт проверяем мягко — неверное имя Tk подменит своим
        name = self.f_font_family.get().strip()
        if not name:
            return
        import tkinter.font
        try:
            root = self.winfo_toplevel()
            families = set(tkinter.font.families(root))
            if families and name not in families:
                self._log(f"Шрифта «{name}» нет в системе — Tk подменит "
                          "ближайшим. Проверьте написание.\n", "warn")
        except Exception:
            pass

    def _check_font_size(self, _e=None):
        # 04.11: базовый размер шрифта 8–24
        raw = self.f_font_size.get().strip()
        if not raw:
            return
        if not raw.isdigit() or not (8 <= int(raw) <= 24):
            self.f_font_size.set("12")
            self._log("«Размер шрифта»: целое число от 8 до 24. "
                      "Возвращено 12.\n", "warn")

    def _check_mono_family(self, _e=None):
        # 04.11: моношрифт журнала — та же мягкая проверка
        name = self.f_mono_family.get().strip()
        if not name:
            return
        import tkinter.font
        try:
            root = self.winfo_toplevel()
            families = set(tkinter.font.families(root))
            if families and name not in families:
                self._log(f"Шрифта «{name}» нет в системе — Tk подменит "
                          "ближайшим. Проверьте написание.\n", "warn")
        except Exception:
            pass

    def _check_int_range(self, field, lo, hi, default, label):
        """04.11: общий валидатор целочисленных полей (FocusOut):
        вне диапазона — вернуть значение по умолчанию и предупредить."""
        raw = field.get().strip()
        if not raw:
            return
        if not raw.isdigit() or not (lo <= int(raw) <= hi):
            field.set(str(default))
            self._log(f"«{label}»: целое число от {lo} до {hi}. "
                      f"Возвращено {default}.\n", "warn")

    # --- язык (18.11) ---

    @staticmethod
    def _lang_label(value):
        """'ru'/'en' -> подпись переключателя; незнакомое — русский."""
        for label, code in LANG_LABELS.items():
            if str(value or "").lower() == code:
                return label
        return next(iter(LANG_LABELS))

    def _on_text_lang(self, label):
        """Язык текстов пишется в конфиг сразу; инструменты прочитают
        его при следующем запуске (core.lang читает gui_config.json)."""
        CFG.set("text_lang", LANG_LABELS.get(label, "ru"))
        # 30.11: ответ тостом — переключение выглядело молчащим
        self._toast(f"Язык текстов: {LANG_LABELS.get(label, 'ru')} "
                    "(правила применит следующий запуск инструментов)",
                    "info")

    def _on_ui_lang(self, label):
        """Язык интерфейса пишется в конфиг; подмену строк берёт
        core.i18n (перевод вкладок — по пайплайну docs/LOC_PLAN.md)."""
        CFG.set("ui_lang", LANG_LABELS.get(label, "ru"))
        # 30.11: ответ тостом — перевод виден по мере пайплайна,
        # а до того кнопка выглядела молчащей
        self._toast(f"Язык интерфейса: {LANG_LABELS.get(label, 'ru')} — "
                    "вкладки переводятся по пайплайну (docs/LOC_PLAN.md), "
                    "часть строк пока на русском", "info")

    # --- вид и журнал (06.11) ---

    def _on_theme(self, label):
        """Тема в карточке «Вид и журнал»: тот же обработчик, что и в
        шапке; переключатель в шапке синхронизируется внутри."""
        from gui_ctk import _app
        try:
            _app._on_theme_change("dark" if label == "Тёмная" else "light")
        except Exception as e:
            # 30.11: сбой темы не должен молча тонуть в stderr
            self._toast(f"Тема не переключилась: {e}")

    def _apply_log_wrap(self, *_):
        """Перенос строк журнала включается/выключается на лету."""
        from gui_ctk import _app
        try:
            _app._log_panel.set_wrap(bool(self.c_log_wrap.get()))
        except Exception:
            pass

    def _run_app_check(self):
        # 18.11: полный doctor из GUI — то же, что python textools.py doctor:
        # файлы, словари, зависимости, внешние скрипты, версии (только чтение)
        self._log("Полная проверка программы (doctor)...\n")
        from gui_ctk import run_internal
        run_internal("app_check", [])

    def _run_integrity(self):
        # 21.11: проверка целостности из раздела «Обновление и
        # целостность» — тот же doctor, но по месту, где её ищут
        self._log("Проверка целостности копии (без сети)...\n")
        from gui_ctk import run_internal
        run_internal("app_check", [])

    def _run_update_check(self):
        # 21.11: сверка версии с GitHub; сеть трогается только здесь
        self._log("Проверяю обновления на GitHub...\n")
        from gui_ctk import run_internal
        run_internal("updater", ["--check"])

    def _run_update_apply(self):
        # 21.11: обновление файлов с GitHub поверх (личные данные не
        # трогаются); после успеха программа просит перезапуска
        self._log("Обновление с GitHub (файлы поверх, настройки "
                  "останутся)...\n")
        from gui_ctk import run_internal
        run_internal("updater", ["--apply"])

    def _run_meta_check(self):
        # 21.11: целостность метафайлов — README, GUIDE, карта, TECH_DEBT
        self._log("Проверка документации (метафайлы)...\n")
        from gui_ctk import run_internal
        run_internal("meta_check", [])

    def _run_smoke(self):
        # 21.11: смоук всех CLI-команд на полигоне (пишущие — во
        # временной копии, свои файлы не меняются)
        self._log("Смоук-прогон всех команд на полигоне...\n")
        from gui_ctk import run_internal
        run_internal("cli_smoke", [])

    # --- о программе (24.10) ---

    @staticmethod
    def _version():
        try:
            from textools import __version__
            return __version__
        except Exception:
            return "?"

    @staticmethod
    def _dependency_rows():
        import importlib.metadata as md
        import importlib.util
        rows = [
            ("PyYAML", "yaml", False),
            ("python-docx", "docx", False),
            ("customtkinter", "customtkinter", False),
            ("pymorphy3", "pymorphy3", False),
            ("charset-normalizer", "charset_normalizer", False),
            ("tkinterdnd2", "tkinterdnd2", True),
        ]
        for dist, module, optional in rows:
            found = importlib.util.find_spec(module) is not None
            version = "?"
            if found:
                try:
                    version = md.version(dist)
                except Exception:
                    pass
            yield dist, found, version, optional

    def _check_deps(self):
        missing = 0
        for dist, found, version, optional in self._dependency_rows():
            if found:
                self._log(f"  {dist}: {version}\n", "ok")
            elif optional:
                self._log(f"  {dist}: не установлен (необязательно, "
                          "без него нет drag&drop)\n", "warn")
            else:
                missing += 1
                self._log(f"  {dist}: НЕ УСТАНОВЛЕН\n", "err")
        if missing:
            self._log(f"Не хватает обязательных пакетов: {missing}. "
                      "Установите: pip install -r requirements.txt\n", "err")
        else:
            self._log("Все обязательные зависимости на месте.\n", "ok")
        from gui_ctk import _app
        try:
            _app.status.configure(text="готов")
        except Exception:
            pass

    def _copy_info(self):
        import platform
        lines = [f"TextTools {self._version()}",
                 f"Python {platform.python_version()}",
                 f"ОС: {platform.system()} {platform.release()}"]
        for dist, found, version, optional in self._dependency_rows():
            state = version if found else ("нет (необязательно)" if optional
                                           else "НЕТ")
            lines.append(f"{dist}: {state}")
        text = "\n".join(lines)
        try:
            self.clipboard_clear()
            self.clipboard_append(text)
            self.update()
            self._log("Сведения о системе скопированы в буфер обмена.\n", "ok")
        except Exception as e:
            self._toast(f"Не удалось скопировать сведения: {e}")

    def _open_readme(self):
        readme = DOC_DIR / "README.md"  # 26.10: DOC_DIR (frozen-safe)
        if not readme.exists():
            self._toast(f"README не найден: {readme}", "warn")
            return
        import os
        import subprocess
        try:
            if sys.platform == "win32":
                os.startfile(str(readme))
            else:
                opener = "open" if sys.platform == "darwin" else "xdg-open"
                subprocess.Popen([opener, str(readme)])
        except Exception as e:
            self._toast(f"Не удалось открыть README: {e}")

    def _open_project_dir(self):
        self._open_in_file_manager(APP_DIR)  # 26.10: APP_DIR (frozen-safe)

    def _autofill_silent(self):
        """Заполнить пустые поля найденными скриптами без записи в журнал."""
        found = find_scripts()
        for key, field in self._script_fields.items():
            p = found.get(key)
            if p and not field.get():
                field.set(p)

    def _update_preset_hint(self):
        if script_preset() == "off":
            text = "внешние скрипты отключены"
        else:
            available = 0
            for key in self._script_fields:
                p = script_path(key)
                if p and Path(p).is_file():
                    available += 1
            text = f"найдено {available} из {len(self._script_fields)}"
        try:
            self.preset_hint.configure(text=text)
        except Exception:
            pass

    def _fill_auto(self, force=False, switch=True):
        """Найти скрипты и заполнить пустые пути.

        switch=True — вызвано пресетом «Авто»: переключить режим.
        switch=False — кнопка «Найти скрипты»: в «Вручную» режим не менять.
        """
        if script_preset() == "off":
            self._log("Пресет «Выкл»: сначала включите «Авто» или "
                      "«Вручную».\n", "warn")
            return
        if script_preset() != "auto":
            if switch:
                CFG.set("script_preset", "auto")
                self.preset.set(PRESET_LABELS["auto"])
            else:
                self._log("Ручной режим: ищу только незаполненные пути, "
                          "пресет не меняю.\n", "ok")
        found = find_scripts()
        added = 0
        for key, field in self._script_fields.items():
            p = found.get(key)
            # 04.11: устаревший путь (файла больше нет) обновляется,
            # рабочий ручной путь не трогается
            stale = bool(field.get()) and not Path(field.get()).is_file()
            if p and (force or not field.get() or stale):
                field.set(p)
                added += 1
        available = 0
        for key in self._script_fields:
            p = script_path(key)
            if p and Path(p).is_file():
                available += 1
        self._update_preset_hint()
        if added:
            self._log(f"Найдено и записано скриптов: {added}. "
                      f"Доступно: {available} из "
                      f"{len(self._script_fields)}.\n", "ok")
        elif available:
            self._log(f"Все доступные пути уже заполнены: {available} из "
                      f"{len(self._script_fields)}.\n", "ok")
        else:
            self._log("Скрипты рядом с проектом не найдены. Укажите пути "
                      "вручную или проверьте раскладку папок.\n", "warn")

    def _on_preset(self, label):
        value = PRESET_KEYS.get(label, "auto")
        CFG.set("script_preset", value)
        from gui_ctk import _app
        try:
            _app._script_warned.clear()
        except Exception:
            pass
        if value == "off":
            # 25.10: «Выкл» только запрещает запуск (script_path вернёт ""),
            # введённые вручную пути остаются в полях и конфиге.
            self._log("Внешние скрипты отключены: их кнопки будут "
                      "пропускать запуск. Пути сохранены.\n", "warn")
        elif value == "auto":
            self._fill_auto()
        else:
            self._log("Ручной режим: пути к внешним скриптам не меняются.\n",
                      "ok")
        self._update_preset_hint()

    def _check_scripts(self):
        # 20.10: проверка путей без запуска операций
        if script_preset() == "off":
            self._log("Внешние скрипты отключены пресетом «Выкл».\n", "warn")
            return
        ok = miss = notset = 0
        for key in self._script_fields:
            p = script_path(key)
            source = script_source(key)
            if p and Path(p).is_file():
                suffix = " (авто)" if source == "auto" else ""
                self._log(f"  {key}: найден{suffix} ({p})\n", "ok")
                ok += 1
            elif p:
                self._log(f"  {key}: файл не найден ({p})\n", "err")
                miss += 1
            else:
                self._log(f"  {key}: не настроен — нажмите «Найти скрипты»\n",
                          "warn")
                notset += 1
        if ok + miss == 0:
            self._log("Ни один внешний скрипт не настроен. Нажмите "
                      "«Найти скрипты» или укажите пути вручную.\n", "warn")
        self._log(f"Итого: найдено {ok}, не найдено {miss}, не настроено "
                  f"{notset}. Пресет: {PRESET_LABELS[script_preset()]}.\n",
                  "ok" if miss == 0 and notset == 0 else "warn")
        self._update_preset_hint()
        # 24.10: проверка путей не запускает процесс — возвращаем статус
        # «готов», а не оставляем код прошлой неудачной операции
        from gui_ctk import _app
        try:
            _app.status.configure(text="готов")
        except Exception:
            pass

    def _save_now(self):
        # 04.11: запись атомарная (tmp + replace), как у автосохранения
        from gui_config import save
        try:
            save()
            self._log("Настройки сохранены: ", "ok")
            self._log(f"{CONFIG_FILE}\n")
        except Exception as e:
            self._toast(f"Ошибка сохранения настроек: {e}")

    def _run_backup(self):
        from gui_ctk import run_internal
        if not self.f_bak_dir.get():
            # 30.11: подсказка тостом — раньше её было не видно
            self._toast("Укажите папку хранилища.", "warn")
            return
        args = ["--input", self.f_bak_dir.get()]
        if self.f_bak_file.get():
            args += ["--file", self.f_bak_file.get()]
        if self.c_bak_restore.get():
            args.append("--restore")
        run_internal("backup_restore", args)

    def _run_archive(self):
        from gui_ctk import run_internal
        if not self.f_bak_dir.get():
            self._toast("Укажите папку хранилища.", "warn")
            return
        days = self.f_bak_days.get() or "30"
        if not days.isdigit() or int(days) < 1:
            self._toast("«Старше (дней)»: введите целое число 1 или больше.",
                        "warn")
            return
        args = ["--input", self.f_bak_dir.get(), "--days", days]
        if self.c_bak_move.get():
            args.append("--move")
        run_internal("backup_archive", args)

    # --- открытие файлов и папок (04.11) ---

    def _open_text_file(self, path):
        """Текстовый файл (конфиг, журнал, паразиты): редактор из
        настройки ui.editor, иначе Блокнот на Windows, системный способ
        на других ОС. Раньше notepad.exe был жёстко — на других ОС
        кнопки падали с FileNotFoundError."""
        import subprocess
        editor = str(CFG.get("ui.editor", "") or "").strip()
        try:
            if editor:
                # 04.11: редактор с аргументами («notepad++ -multiInst»)
                # запускается — строка разбирается на команду и флаги
                import shlex
                cmd = shlex.split(editor, posix=False) or [editor]
                subprocess.Popen(cmd + [str(path)])
            elif sys.platform == "win32":
                subprocess.Popen(["notepad.exe", str(path)])
            else:
                opener = "open" if sys.platform == "darwin" else "xdg-open"
                subprocess.Popen([opener, str(path)])
        except Exception as e:
            self._toast(f"Не удалось открыть файл: {e}")

    def _open_in_file_manager(self, path):
        """Папка в проводнике: explorer на Windows, системный способ
        на других ОС (раньше — жёсткий explorer)."""
        import subprocess
        try:
            if sys.platform == "win32":
                subprocess.Popen(["explorer", str(path)])
            else:
                opener = "open" if sys.platform == "darwin" else "xdg-open"
                subprocess.Popen([opener, str(path)])
        except Exception as e:
            self._toast(f"Не удалось открыть папку: {e}")

    def _open_config(self):
        self._open_text_file(CONFIG_FILE)

    def _open_history(self):
        from gui_ctk import HISTORY_FILE
        if not HISTORY_FILE.exists():
            self._toast("Журнал пуст — ещё ни одной операции не было.",
                        "info")
            return
        self._open_text_file(HISTORY_FILE)

    def _open_reports(self):
        # 24.10: учитываем папку отчётов из настроек
        from gui_ctk import _app
        reports = _app._reports_dir()
        self._open_in_file_manager(reports)

    def _reset_geometry(self):
        from gui_ctk import _app
        try:
            _app.reset_geometry()
            self._log("Размер окна сброшен, окно поставлено по центру.\n",
                      "ok")
        except Exception as e:
            self._toast(f"Не удалось сбросить размер окна: {e}")

    def _open_guide(self):
        # 24.10: пошаговая инструкция по окну рядом с программой
        import os
        import subprocess
        guide = DOC_DIR / "GUI_GUIDE.md"  # 26.10: DOC_DIR (frozen-safe)
        if not guide.exists():
            self._toast(f"Инструкция не найдена: {guide}", "warn")
            return
        try:
            if sys.platform == "win32":
                os.startfile(str(guide))
            else:
                opener = "open" if sys.platform == "darwin" else "xdg-open"
                subprocess.Popen([opener, str(guide)])
        except Exception:
            self._open_text_file(guide)

    def _open_parasites(self):
        from tools.text_stats import PARASITE_FILE, PARASITES
        if not PARASITE_FILE.exists():
            # 03.10: первый запуск — шаблон из встроенного списка
            # (файл полностью заменяет встроенный список)
            lines = [
                "# Слова-паразиты для статистики (вкладка «Хранилище»).",
                "# Если этот файл существует, он полностью заменяет встроенный",
                "# список. Формат — элементы YAML-списка, регистр не важен:",
                "#   - слово",
                "#   - составная фраза",
                "",
            ]
            lines += [f"- {p}" for p in PARASITES]
            PARASITE_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
            self._log(f"Создан шаблон списка паразитов: {PARASITE_FILE}\n")
        self._open_text_file(PARASITE_FILE)

    def _reset_all(self):
        # 24.10: сброс удаляет файл настроек — спрашиваем подтверждение,
        # чтобы случайный клик не стёр пути к скриптам
        from tkinter import messagebox
        if not messagebox.askyesno(
                "Сброс настроек",
                "Очистить все сохранённые настройки?\n\n"
                "Пути, галочки и тема будут удалены. Тексты и бэкапы "
                "не затрагиваются.", icon="warning",
                parent=self.winfo_toplevel()):
            return
        import gui_config
        from gui_config import CONFIG_FILE
        if CONFIG_FILE.exists():
            try:
                CONFIG_FILE.unlink()
            except Exception as e:
                self._toast(f"Ошибка сброса настроек: {e}")
                return
        # 20.10: конфиг в памяти тоже сбрасываем — иначе следующий ввод
        # в любом поле молча восстановит старые настройки
        gui_config.reset()
        self._log("Настройки сброшены. Перезапустите программу.\n", "ok")

    def _run_doctor(self):
        # 07.11: поиск старых копий TextTools и ярлыков (только отчёт)
        from gui_ctk import run_internal
        self._log("Ищу старые копии TextTools и ярлыки к ним...\n")
        run_internal("copy_doctor", [])

    def _make_shortcut(self):
        # 07.11: свежий ярлык на рабочем столе — ведёт в актуальную копию;
        # лечит «старые ярлыки запускают старое GUI» без командной строки
        from gui_ctk import run_internal
        self._log("Создаю свежий ярлык на рабочем столе...\n")
        run_internal("copy_doctor", ["--new-shortcut"])
