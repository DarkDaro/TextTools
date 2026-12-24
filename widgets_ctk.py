"""Обёртки CustomTkinter для textools. 18.09: полная переделка UI.

24.10: виджеты приведены к общему UI-стандарту (UI_DESIGN.md):
карточки с рамкой, семантические кнопки, история путей на 10 значений,
панель журнала с поиском, автопрокруткой и масштабом шрифта.
Все виджеты сохраняют прежний API (get/set/pack), чтобы вкладки
менялись минимально."""
import tkinter as tk
import tkinter.font as tkfont
from tkinter import filedialog
from pathlib import Path

import customtkinter as ctk

from core.i18n import tr

# 22.09: gui_theme.py остался только старому GUI (архив) — мёртвый импорт убран

# 02.10: drag&drop путей (tkinterdnd2 — опционально, без него всё работает)
try:
    from tkinterdnd2 import DND_FILES as _DND_FILES
    _DND_LIB = True
except Exception:
    _DND_LIB = False

DND_ENABLED = False


def enable_dnd(root_window):
    """Подключить tkdnd к существующему root (вызвать один раз до
    построения полей). False — если библиотеки нет (мягкая деградация)."""
    global DND_ENABLED
    if not _DND_LIB:
        return False
    try:
        from tkinterdnd2 import TkinterDnD
        TkinterDnD._require(root_window)
        DND_ENABLED = True
    except Exception:
        DND_ENABLED = False
    return DND_ENABLED


def _drop_first_path(event):
    """Первый путь из события: пути с пробелами приходят в {...}."""
    data = event.data.strip()
    if data.startswith("{"):
        return data[1:].split("}")[0]
    return data.split(" ")[0].strip("{}")


def _clean_clip_path(data):
    """21.10: путь из буфера подчищается: Explorer «Копировать как путь»
    обрамляет путь двойными кавычками, переводы строк заменяются пробелом."""
    data = (data or "").strip().strip('"').strip()
    return data.replace("\r\n", " ").replace("\n", " ").strip()


def _edit_base(widget):
    """07.11 (редизайн): внутренний базовый виджет CTk-обёрток.
    CTkEntry прячет tk.Entry в ._entry, CTkTextbox — tk.Text в ._textbox.
    Для обычных Entry/Text возвращает сам виджет."""
    for attr in ("_entry", "_textbox"):
        base = getattr(widget, attr, None)
        if base is not None:
            return base
    return widget


def attach_clip_menu(entry, extra=None, on_change=None, readonly=False):
    """Правая кнопка мыши в поле — полное меню правки:
    Вырезать / Копировать / Вставить / Выделить всё (+Очистить).
    21.10: правый клик появился только с Копировать/Вставить/Очистить;
    07.11 (редизайн): «все поля вывода поддерживают копирование, вставку,
    вырезку» — теперь единое EditMenu с вырезкой и «выделить всё».
    Вставка подчищает кавычки и переводы строк («Копировать как путь»).
    extra — кортеж (подпись, команда): дополнительный пункт, например
    «Вставить и выбрать папку» для полей путей.
    on_change — уведомить поле, что текст изменён не клавиатурой
    (после удаления textvariable у EntryField).
    readonly=True — поле вывода (журнал): Вырезать/Вставить скрываются,
    остаются копирование и выделение."""
    base = _edit_base(entry)
    menu = tk.Menu(entry, tearoff=0, font=FONT_TINY)

    def changed():
        if callable(on_change):
            try:
                on_change()
            except Exception:
                pass

    def _sel():
        # tk.Text умеет get("sel.first", "sel.last"); tk.Entry.get()
        # индексы не принимает (TypeError) — у него своё API:
        # selection_present() + selection_get()
        try:
            return base.get("sel.first", "sel.last")
        except Exception:
            pass
        try:
            if base.selection_present() and base.selection_get():
                return base.selection_get()
        except Exception:
            pass
        return ""

    def cut():
        data = _sel() or base.get()
        if data:
            entry.clipboard_clear()
            entry.clipboard_append(data)
        if _sel():
            base.delete("sel.first", "sel.last")
        else:
            base.delete(0, "end")
        changed()

    def copy_sel():
        data = _sel() or base.get()
        if data:
            entry.clipboard_clear()
            entry.clipboard_append(data)

    def paste():
        try:
            data = _clean_clip_path(entry.clipboard_get())
        except Exception:
            return
        if not data:
            return
        if _sel():
            base.delete("sel.first", "sel.last")
        try:
            base.insert(base.index("insert"), data)
        except Exception:
            base.insert("end", data)
        changed()

    def select_all():
        # Text: tag_add("sel", ...); Entry: selection_range(0, "end")
        try:
            base.tag_add("sel", "1.0", "end-1c")
            base.mark_set("insert", "end-1c")
            return
        except Exception:
            pass
        try:
            base.selection_range(0, "end")
            base.icursor("end")
        except Exception:
            pass

    def clear_field():
        base.delete(0, "end")
        changed()

    menu.add_command(label=tr("w.menu.cut"), command=cut)
    menu.add_command(label=tr("w.menu.copy"), command=copy_sel)
    menu.add_command(label=tr("w.menu.paste"), command=paste)
    if extra:
        menu.add_command(label=extra[0], command=extra[1])
    menu.add_separator()
    menu.add_command(label=tr("w.menu.select_all"), command=select_all)
    if not readonly:
        menu.add_command(label=tr("w.menu.clear_field"), command=clear_field)
        # readonly — поле только для чтения (журнал): правка не имеет смысла
    else:
        # 03.12: по индексам, не по подписям — подпись двуязычна
        menu.entryconfigure(0, state="disabled")
        menu.entryconfigure(2, state="disabled")

    def popup(e):
        try:
            menu.tk_popup(e.x_root, e.y_root)
        finally:
            menu.grab_release()
        return "break"

    entry.bind("<Button-3>", popup)
    try:
        base.bind("<Button-3>", popup)
    except Exception:
        pass
    return menu


def attach_text_clip_menu(text, label_note=None):
    """07.11 (редизайн): правый клик в поле ВЫВОДА (readonly-текст):
    Копировать выделенное / Копировать всё / Выделить всё. Плюс Ctrl+C
    и Ctrl+A работают даже в выключенном состоянии (tk.Text в state=
    'disabled' гасит стандартные bindings — копировать было нельзя
    с клавиатуры)."""
    base = _edit_base(text)
    menu = tk.Menu(text, tearoff=0, font=FONT_TINY)

    def _sel():
        try:
            return base.get("sel.first", "sel.last")
        except Exception:
            return ""

    def copy_sel():
        data = _sel() or base.get("1.0", "end-1c")
        if data:
            text.clipboard_clear()
            text.clipboard_append(data)

    def copy_all():
        data = base.get("1.0", "end-1c")
        if data:
            text.clipboard_clear()
            text.clipboard_append(data)

    def select_all():
        base.tag_add("sel", "1.0", "end")
        base.mark_set("insert", "end-1c")

    menu.add_command(label=tr("w.menu.copy_sel"), command=copy_sel)
    menu.add_command(label=tr("w.menu.copy_all"), command=copy_all)
    if label_note:
        menu.add_command(label=label_note[0], command=label_note[1])
    menu.add_separator()
    menu.add_command(label=tr("w.menu.select_all"), command=select_all)

    def popup(e):
        try:
            menu.tk_popup(e.x_root, e.y_root)
        finally:
            menu.grab_release()
        return "break"

    text.bind("<Button-3>", popup)
    try:
        base.bind("<Button-3>", popup)
    except Exception:
        pass

    # клавиатура в readonly-тексте: tk.Text в disabled гасит Ctrl+C/A
    def _copy_key(_e=None):
        copy_sel()
        return "break"

    def _select_key(_e=None):
        select_all()
        return "break"

    for w in (text, base):
        try:
            w.bind("<Control-c>", _copy_key)
            w.bind("<Control-C>", _copy_key)
            w.bind("<Control-a>", _select_key)
            w.bind("<Control-A>", _select_key)
        except Exception:
            pass
    return menu


def focus_border(widget, color_idle, color_focus):
    """07.11 (редизайн): поле подсвечивается рамкой при фокусе —
    сразу видно, куда пойдёт ввод с клавиатуры.
    Важно: CTkEntry перенаправляет фокус внутреннему tk.Entry, поэтому
    события <FocusIn>/<FocusOut> вешаются на базовый виджет
    (_edit_base), а border_color настраивается на самой обёртке."""

    def on_focus(_e=None):
        try:
            widget.configure(border_color=color_focus)
        except Exception:
            pass

    def off_focus(_e=None):
        try:
            widget.configure(border_color=color_idle)
        except Exception:
            pass

    try:
        # фокус приходит на внутренний tk.Entry (CTk перенаправляет),
        # но у простых Entry базой может быть сам виджет — вешаем на оба
        base = _edit_base(widget)
        for w in {base, widget}:
            try:
                w.bind("<FocusIn>", on_focus)
                w.bind("<FocusOut>", off_focus)
            except Exception:
                pass
    except Exception:
        pass


# 24.10: служебные кнопки (выбор пути, панель журнала) — не акцентные.
# 07.11: палитра сведена к общему «спокойному» виду (см. ACTION_STYLES):
# обычные кнопки не должны спорить с редкими акцентами (красная запись,
# синяя рамка-открыватель, фиолетовый запуск)
SMALL_BUTTON = {
    "fg_color": ("#e8ecf2", "#2e3542"),
    "hover_color": ("#d9dfe8", "#3d4658"),
    "text_color": ("#2b3442", "#d3d9e4"),
}


# масштаб и вид по умолчанию. 04.11: семейство/размер шрифта и масштаб
# интерфейса читаются из конфига («Вид и журнал»), применяются при
# следующем запуске; размер шрифта журнала крутится на лету (А+/А-)
import gui_config as _gcfg


def _cfg_num(key, default, lo, hi):
    try:
        v = float(str(_gcfg.CFG.get(key, default)).replace(",", "."))
    except Exception:
        v = float(default)
    return max(lo, min(hi, v))


ctk.set_widget_scaling(_cfg_num("ui.scale", 1.0, 0.5, 2.0))

UI_FONT_FAMILY = str(_gcfg.CFG.get("ui.font_family", "Segoe UI") or "Segoe UI")
MONO_FAMILY = str(_gcfg.CFG.get("ui.mono_family", "Consolas") or "Consolas")
UI_FONT_SIZE = int(_cfg_num("ui.font_size", 12, 8, 24))

# 07.11 (редизайн): рамка полей ввода — спокойная по умолчанию,
# акцентная при фокусе (см. focus_border); видно, куда пойдёт ввод
ENTRY_BORDER = ("#d5d8e2", "#3a4052")
ACCENT_FOCUS = ("#8b5cf6", "#8b5cf6")
# акцент заголовков справки/сайдбара
ACCENT_HELP = ("#6d28d9", "#c4b5fd")

FONT = (UI_FONT_FAMILY, UI_FONT_SIZE)
FONT_SMALL = (UI_FONT_FAMILY, UI_FONT_SIZE - 1)
FONT_MONO = (MONO_FAMILY, UI_FONT_SIZE - 1)
FONT_BOLD = (UI_FONT_FAMILY, UI_FONT_SIZE, "bold")
FONT_SECTION = (UI_FONT_FAMILY, UI_FONT_SIZE + 1, "bold")
FONT_TITLE = (UI_FONT_FAMILY, 22, "bold")
FONT_PILL = (UI_FONT_FAMILY, UI_FONT_SIZE - 1, "bold")
FONT_TINY = (UI_FONT_FAMILY, UI_FONT_SIZE - 2)
FONT_ICON = (UI_FONT_FAMILY, UI_FONT_SIZE + 2, "bold")

# 24.10: история путей общая для всех полей, привязана к смыслу ключом
HISTORY_KEY = "gui.path_history"
HISTORY_LIMIT = 10          # 04.11: дефолт; настраивается (path_history_limit,
                            # 3–50) — поле на вкладке «Настройки» → «Вид и журнал»

# 04.11: реестр полей путей по ключу конфига. Два поля на одном ключе
# (например md_vault в секциях 1 и 2 вкладки «Замены») синхронизируются
# между собой — иначе спецрежимы запускались со старым путём до
# перезапуска программы.
_KEYED_FIELDS = {}


class Tooltip:
    """Всплывающая подсказка при наведении."""

    def __init__(self, widget, text, wraplength=380):
        self.widget = widget
        self.text = text
        self.wraplength = wraplength
        self.tip = None
        # 05.11: текст подсказки доступен аудиту схемы кнопок
        widget.tooltip_text = text
        widget.bind("<Enter>", self._show)
        widget.bind("<Leave>", self._hide)

    def _show(self, _e=None):
        if self.tip:
            return
        bg = "#2b2438"  # 22.09: тёмно-фиолетовый tooltip в обеих темах
        fg = "#f5f5f5"
        self.tip = tk.Toplevel(self.widget)
        self.tip.wm_overrideredirect(True)
        tk.Label(self.tip, text=self.text, justify="left", bg=bg, fg=fg,
                 wraplength=self.wraplength, padx=10, pady=6,
                 font=FONT_TINY).pack()
        self.tip.update_idletasks()
        # 24.10: подсказка не уезжает за правый/нижний край экрана
        sw = self.widget.winfo_screenwidth()
        sh = self.widget.winfo_screenheight()
        x = self.widget.winfo_rootx() + 20
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 4
        if x + self.tip.winfo_width() > sw - 8:
            x = max(8, sw - self.tip.winfo_width() - 8)
        if y + self.tip.winfo_height() > sh - 8:
            y = max(8, self.widget.winfo_rooty() - self.tip.winfo_height() - 4)
        self.tip.wm_geometry(f"+{x}+{y}")
        self.tip.wm_deiconify()

    def _hide(self, _e=None):
        if self.tip:
            try:
                self.tip.destroy()
            except Exception:
                pass
            self.tip = None


class PathField(ctk.CTkFrame):
    """Поле пути: метка + entry + кнопки выбора. Автосохранение в конфиг."""

    def __init__(self, master, label, key, cfg, file_mode="both",
                 tooltip=None, width_label=160):
        super().__init__(master, fg_color="transparent")
        self.key = key
        self.cfg = cfg
        self.var = tk.StringVar(value=cfg.get(key))
        self.var.trace_add("write", self._autosave)
        self.var.trace_add("write", self._sync_twin)
        _KEYED_FIELDS.setdefault(key, []).append(self)
        # 24.10: старый ключ <key>_recent больше не пишется; он читается
        # только как запасной вариант в _history_list (миграция истории)
        self._label = label
        self._wl = width_label
        self._mode = file_mode
        self._tt = tooltip
        # 22.09: pack сам — как EntryField (иначе нулевая высота, поле невидимо)
        self.pack(fill="x", pady=3)
        self._build()

    def _autosave(self, *_):
        self.cfg.set(self.key, self.var.get().strip().strip('"').strip())

    def _sync_twin(self, *_):
        """04.11: второй виджет на том же ключе не остаётся со старым
        путём. Защита от цикла — не пишем то же значение."""
        value = self.var.get()
        for other in _KEYED_FIELDS.get(self.key, []):
            if other is not self and other.var.get() != value:
                other.var.set(value)

    def _build(self):
        if self._label:
            lbl = ctk.CTkLabel(self, text=self._label, width=self._wl,
                               anchor="w", font=FONT)
            lbl.pack(side="left")
            if self._tt:
                Tooltip(lbl, self._tt)
        self.entry = ctk.CTkEntry(self, textvariable=self.var,
                                  font=FONT_MONO, height=30)
        self.entry.pack(side="left", fill="x", expand=True, padx=6)
        # 07.11 (редизайн): рамка поля подсвечивается при фокусе
        focus_border(self.entry, ENTRY_BORDER, ACCENT_FOCUS)
        # 24.10: путь, набранный руками, тоже попадает в историю
        self.entry.bind("<FocusOut>", self._remember_current)
        # 01.10: подсказка и на поле, не только на метке
        if self._tt:
            Tooltip(self.entry, self._tt)

        def browse_dir():
            cur = self.get()
            start = cur if Path(cur).is_dir() else str(Path(cur).parent) if cur else str(self.cfg.home)
            p = filedialog.askdirectory(initialdir=start)
            if p:
                self._set(p)

        def browse_file():
            cur = self.get()
            start = str(Path(cur).parent) if cur else str(self.cfg.home)
            p = filedialog.askopenfilename(
                initialdir=start,
                filetypes=[(tr("w.path.filetypes_text"),
                            "*.md *.txt *.yaml *.yml *.docx *.log"),
                           (tr("w.path.filetypes_all"), "*.*")])
            if p:
                self._set(p)

        # 24.10: по стандарту одно поле + «…» + «▾» с историей.
        # Для режима both «…» выбирает папку, отдельная кнопка «Файл» —
        # один файл (частая операция, терять её нельзя).
        b_pick = ctk.CTkButton(self, text="…", width=34, height=30,
                               font=FONT_ICON,
                               command=browse_dir if self._mode in ("both", "dir")
                               else browse_file, **SMALL_BUTTON)
        b_pick.pack(side="left", padx=(0, 2))
        Tooltip(b_pick, tr("w.tip.pick_dir")
                if self._mode in ("both", "dir") else tr("w.tip.pick_file"))
        if self._mode == "both":
            b_file = ctk.CTkButton(self, text=tr("w.path.file_btn"),
                                   width=54, height=30,
                                   command=browse_file, **SMALL_BUTTON)
            b_file.pack(side="left", padx=(0, 2))
            Tooltip(b_file, tr("w.tip.pick_single"))
        # 02.10: список недавних путей этого поля. 07.11: кнопка в стиле
        # «open», как крупные кнопки-открыватели: синяя РАМКА вместо
        # заливки — сразу видно, что за ней раскрывается список, а не
        # прямой выбор из диалога
        b_recent = ctk.CTkButton(
            self, text="▾", width=28, height=30,
            command=self._show_recent,
            fg_color=ACTION_STYLES["open"]["fg"],
            hover_color=ACTION_STYLES["open"]["hover"],
            text_color=ACTION_STYLES["open"]["text"],
            border_width=2,
            border_color=ACTION_STYLES["open"]["border"])
        b_recent.pack(side="left", padx=(0, 2))
        Tooltip(b_recent, tr("w.tip.recent").format(
            n=self._history_limit()))
        self._recent_btn = b_recent
        # 02.10: drag&drop папки/файла прямо в поле
        if DND_ENABLED:
            try:
                for w in (self.entry, self):
                    w.drop_target_register(_DND_FILES)
                    w.bind("<<Drop>>", self._on_drop)
            except Exception:
                pass
        # 21.10: правый клик — Копировать/Вставить/Очистить; вставленный
        # путь чистится от кавычек («Копировать как путь» в Explorer).
        # 21.10+: «Вставить и выбрать папку/файл» — вставка из буфера
        # и сразу диалог выбора, стартующий с этого пути.
        def _paste_and_pick():
            try:
                data = _clean_clip_path(self.entry.clipboard_get())
            except Exception:
                return
            if not data:
                return
            home = str(getattr(self.cfg, "home", "."))
            self._set(data)
            if self._mode in ("both", "dir"):
                start = data if Path(data).is_dir() else \
                    (str(Path(data).parent) if Path(data).parent.exists()
                     else home)
                p = filedialog.askdirectory(initialdir=start)
            else:
                start = str(Path(data).parent) if \
                    Path(data).parent.exists() else home
                p = filedialog.askopenfilename(
                    initialdir=start,
                    filetypes=[(tr("w.path.filetypes_text"),
                                "*.md *.txt *.yaml *.yml *.docx *.log"),
                               (tr("w.path.filetypes_all"), "*.*")])
            if p:
                self._set(p)

        label = (tr("w.path.paste_dir") if self._mode in ("both", "dir")
                 else tr("w.path.paste_file"))
        self._clip_menu = attach_clip_menu(self.entry, extra=(label, _paste_and_pick))

    def _set(self, p):
        p = (p or "").strip().strip('"').strip()
        self.var.set(p)
        self.cfg.set(self.key, p)
        self._remember(p)

    def set(self, p):
        """24.10: публичный сеттер, как у EntryField (удобно и вкладкам,
        и автотестам)."""
        self._set(p)

    def _history_limit(self):
        """04.11: лимит истории из настройки path_history_limit (3–50)."""
        try:
            v = int(float(str(self.cfg.get(
                "path_history_limit", HISTORY_LIMIT) or HISTORY_LIMIT)))
        except Exception:
            v = HISTORY_LIMIT
        return max(3, min(50, v))

    def _remember(self, p):
        """24.10: путь в общую историю поля (без дублей, свежие сверху).
        Хранение — CFG gui.path_history по смыслу поля; старый ключ
        <key>_recent читается как запасной вариант."""
        try:
            hist = self.cfg.get(HISTORY_KEY)
            hist = dict(hist) if isinstance(hist, dict) else {}
            rec = self._history_list()
            if p in rec:
                rec.remove(p)
            rec.insert(0, p)
            hist[self.key] = rec[:self._history_limit()]
            self.cfg.set(HISTORY_KEY, hist)
        except Exception:
            pass

    def _remember_current(self, _e=None):
        p = self.get()
        if p:
            self._remember(p)

    def _history_list(self):
        hist = self.cfg.get(HISTORY_KEY)
        rec = hist.get(self.key) if isinstance(hist, dict) else None
        if not isinstance(rec, list):
            legacy = self.cfg.get(f"{self.key}_recent")
            rec = list(legacy) if isinstance(legacy, list) else []
        return [r for r in rec if isinstance(r, str) and r][
            :self._history_limit()]

    def _show_recent(self):
        menu = tk.Menu(self, tearoff=0, font=FONT_TINY)
        rec = self._history_list()
        if not rec:
            menu.add_command(label="(нет недавних путей)", state="disabled")
        for r in rec:
            menu.add_command(label=(r if len(r) <= 70 else "…" + r[-69:]),
                             command=lambda rr=r: self._set(rr))
        x = self._recent_btn.winfo_rootx()
        y = self._recent_btn.winfo_rooty() + self._recent_btn.winfo_height() + 2
        try:
            menu.tk_popup(x, y)
        finally:
            menu.grab_release()

    def _on_drop(self, event):
        p = _drop_first_path(event)
        if p:
            self._set(p)

    def get(self):
        # 24.10: путь из Проводника может прийти в кавычках
        return self.var.get().strip().strip('"').strip()


class EntryField(ctk.CTkFrame):
    """Поле ввода текста с меткой и плейсхолдером. Автосохранение.

    24.10: textvariable больше не передаётся в CTkEntry. Из-за него
    встроенный плейсхолдер не показывался (CTk проверяет textvariable
    на пустоту), и подсказки вроде «5000» или «необязательно» были
    невидимы. Теперь поле синхронизируется с var вручную.
    """

    def __init__(self, master, label, key, cfg, tooltip=None,
                 width_label=160, placeholder=""):
        super().__init__(master, fg_color="transparent")
        self.key = key
        self.cfg = cfg
        self.pack(fill="x", pady=3)
        self._placeholder = placeholder
        value = cfg.get(key)
        self.var = tk.StringVar(value="" if value is None else str(value))
        self.var.trace_add("write", self._autosave)
        self.var.trace_add("write", self._sync_entry)
        if label:
            lbl = ctk.CTkLabel(self, text=label, width=width_label,
                               anchor="w", font=FONT)
            lbl.pack(side="left")
            if tooltip:
                Tooltip(lbl, tooltip)
        elif tooltip:
            self._tt_after = tooltip  # подешевле: tooltip вешается снаружи
        self.entry = ctk.CTkEntry(self, font=FONT_MONO, height=30,
                                  placeholder_text=placeholder or None)
        self.entry.pack(side="left", fill="x", expand=True, padx=4)
        # 07.11 (редизайн): рамка поля подсвечивается при фокусе
        focus_border(self.entry, ENTRY_BORDER, ACCENT_FOCUS)
        if self.var.get():
            self.entry.insert(0, self.var.get())
        self.entry.bind("<KeyRelease>", self._on_edit)
        self.entry.bind("<FocusOut>", self._on_edit)
        for seq in ("<<Paste>>", "<<Cut>>", "<<Clear>>"):
            try:
                self.entry.bind(seq, lambda e: self.after(1, self._on_edit))
            except Exception:
                pass
        # 01.10: подсказка и на поле, не только на метке
        if tooltip:
            Tooltip(self.entry, tooltip)
        # 21.10: правый клик — Копировать/Вставить/Очистить в любом поле
        # 07.11: полное EditMenu (вырезать/копировать/вставить/выделить)
        self._clip_menu = attach_clip_menu(self.entry, on_change=self._on_edit)

    def _autosave(self, *_):
        self.cfg.set(self.key, self.var.get())

    def _on_edit(self, _e=None):
        try:
            v = self.entry.get()
        except Exception:
            return
        if v != self.var.get():
            self.var.set(v)

    def _sync_entry(self, *_):
        v = self.var.get()
        try:
            if self.entry.get() != v:
                self.entry.delete(0, "end")
                if v:
                    self.entry.insert(0, v)
        except Exception:
            pass

    def get(self):
        # 24.10: забираем и то, что ввели мышью/вставкой без KeyRelease
        self._on_edit()
        return self.var.get().strip()

    def set(self, v):
        self.var.set(v)
        self.cfg.set(self.key, v)


class CheckField(ctk.CTkCheckBox):
    """Чекбокс с сохранением состояния."""

    def __init__(self, master, label, key, cfg, default=False, tooltip=None):
        self.key = key
        self.cfg = cfg
        value = cfg.get(key, default)
        # 24.10: в JSON может оказаться строка «false» — bool("false")
        # дал бы True, поэтому разбираем строки явно
        if isinstance(value, str):
            value = value.strip().lower() not in ("", "false", "0", "no")
        self.var = tk.BooleanVar(value=bool(value))
        super().__init__(master, text=label, variable=self.var,
                         command=self._save, font=FONT,
                         checkbox_width=20, checkbox_height=20,
                         # 24.10: галочка в акценте палитры, не в синем CTk
                         fg_color=("#7c3aed", "#8b5cf6"),
                         hover_color=("#6d28d9", "#7c3aed"),
                         border_color=("#c9c3e6", "#4b4566"),
                         checkmark_color="#ffffff")
        if tooltip:
            Tooltip(self, tooltip)

    def _save(self):
        self.cfg.set(self.key, self.var.get())

    def get(self):
        return self.var.get()

    def pack(self, **kw):
        # CTkCheckBox pack: добавляю отступы по умолчанию
        kw.setdefault("pady", 4)
        return super().pack(**kw)


def help_key_for(text):
    """Стабильный (между запусками) ключ состояния HelpBox по тексту."""
    import hashlib
    return "h" + hashlib.sha1(
        (text or "")[:60].encode("utf-8")).hexdigest()[:8]


class HelpBox(ctk.CTkFrame):
    """Блок-пояснение «как это работает».

    07.11 (редизайн): СПРАВКА СВОРАЧИВАЕТСЯ. Раньше это было полотно на
    пол-экрана сверху каждой вкладки — рабочая область уезжала вниз.
    Теперь видна одна строка-заголовок с стрелкой; клик раскрывает и
    сворачивает обратно. Состояние запоминается в конфиге (ui.help.*).
    Перенос текста подстраивается под фактическую ширину блока."""

    def __init__(self, master, text, key=None):
        super().__init__(master, fg_color=("#f7f5fe", "#211e2e"),
                         border_width=1, border_color=("#e6defb", "#332c4d"),
                         corner_radius=10)
        self.pack(fill="x", pady=(0, 12))
        self._text = text
        # состояние блока храним по устойчивому ключу: переданному или
        # короткому хэшу первых строк текста. 24.12: не встроенный hash() —
        # он рандомизируется на каждый запуск (PYTHONHASHSEED), и
        # свёрнутость справок не переживала перезапуск
        self._cfg_key = "ui.help." + (key or help_key_for(text))
        open_now = False
        try:
            open_now = bool(_gcfg.CFG.get(self._cfg_key, False))
        except Exception:
            pass

        head = ctk.CTkFrame(self, fg_color="transparent")
        head.pack(fill="x", padx=10, pady=(6, 0))
        self._arrow = ctk.CTkLabel(head, text="▾" if open_now else "▸",
                                   font=FONT_ICON,
                                   text_color=ACCENT_HELP,
                                   width=22)
        self._arrow.pack(side="left")
        lbl = ctk.CTkLabel(head, text=tr("w.help.title"),
                           font=FONT_BOLD,
                           text_color=ACCENT_HELP,
                           anchor="w", cursor="hand2")
        lbl.pack(side="left")
        hint = ctk.CTkLabel(head,
                            text="— нажмите, чтобы развернуть"
                                 if not open_now else "",
                            font=FONT_TINY,
                            text_color=("#8a84a8", "#7d779c"))
        hint.pack(side="left", padx=(8, 0))
        self._hint = hint
        self._body = ctk.CTkLabel(self, text=text, justify="left", anchor="w",
                                  font=FONT_SMALL, wraplength=900)
        if open_now:
            self._body.pack(fill="x", padx=14, pady=(2, 10))
        self.bind("<Configure>", self._on_resize)
        for w in (head, lbl, self._arrow):
            w.bind("<Button-1>", self._toggle)
            try:
                w.configure(cursor="hand2")
            except Exception:
                pass

    def _toggle(self, _e=None):
        # 24.12: состояние — по менеджеру размещения, а не по ismapped():
        # при прокрутке/обрезке край блока не mapped, и клик «раскрывал»
        # уже раскрытый блок вместо сворачивания
        open_now = bool(str(self._body.cget("text"))
                        and self._body.winfo_manager())
        if open_now:
            self._body.pack_forget()
            self._arrow.configure(text="▸")
            self._hint.configure(text="— нажмите, чтобы развернуть")
        else:
            self._body.pack(fill="x", padx=14, pady=(2, 10))
            self._arrow.configure(text="▾")
            self._hint.configure(text="")
        try:
            _gcfg.CFG.set(self._cfg_key, not open_now)
        except Exception:
            pass
        self._on_resize()  # пересчитать перенос по новой ширине

    def _on_resize(self, event=None):
        # padx=14 с обеих сторон; на узком окне текст больше не обрезается
        wl = max(200, (event.width if event is not None
                       else self.winfo_width()) - 28)
        if self._body.cget("wraplength") != wl:
            self._body.configure(wraplength=wl)


class Section(ctk.CTkFrame):
    """Карточка с заголовком и внутренней рамкой. Использование:
    s = Section(parent, 'Заголовок'); виджеты пакуют в s.inner.
    (совместимость: вкладки правятся на s.inner)

    24.10: карточка по стандарту — светлая/тёмная пара цветов, тонкая
    рамка, скругление 12, заголовок отдельной строкой.
    07.11 (редизайн): подзаголовок с форматами («форматы: .md, .txt…»)
    уехал вправо и стал «пилюлей» — читается как тег карточки, а не
    часть заголовка; сразу видно, какие файлы умеет инструмент."""

    def __init__(self, master, title, padding=14, subtitle=None):
        super().__init__(master, fg_color=("#ffffff", "#1a1d24"),
                         border_width=1, border_color=("#e3e6ec", "#2a2f3a"),
                         corner_radius=12)
        self.pack(fill="x", pady=(0, 12))
        self._pad = padding
        head = ctk.CTkFrame(self, fg_color="transparent")
        head.pack(fill="x", padx=padding, pady=(12, 2))
        # заголовок — ПЕРВЫЙ лейбл шапки (test_gui_buttons.section_title
        # берёт его для схемы docs/BUTTONS.md)
        ctk.CTkLabel(head, text=title, font=FONT_SECTION,
                     anchor="w").pack(side="left")
        if subtitle:
            ctk.CTkLabel(head, text=subtitle, font=FONT_TINY,
                         fg_color=("#f0edfc", "#262238"),
                         text_color=ACCENT_HELP, anchor="e",
                         corner_radius=8).pack(side="right", padx=(10, 0),
                                               pady=2)
        self.inner = ctk.CTkFrame(self, fg_color="transparent")
        self.inner.pack(fill="x", padx=padding, pady=(0, padding))


def button_row(master, pady=(2, 0)):
    """Строка кнопок одного смысла: подготовка, боевые команды и т.п."""
    row = ctk.CTkFrame(master, fg_color="transparent")
    row.pack(fill="x", pady=pady)
    return row


# 24.10: семантика цвета кнопок. Пары (светлая, тёмная) — CTk сам
# выбирает нужную при смене темы, перекрашивать вручную не нужно.
# 07.11: переработка палитры. Жалоба пользователя: «все кнопки зелёные,
# не видно, какие ведут в подменю». Раньше kind="safe" красил в ярко-
# зелёный 41 кнопку из ~55 — зелёный заливал интерфейс, и синие
# открыватели терялись.
# 07.11 (редизайн): «safe» — НЕ серый (серый читался как «выключено»),
# а тонированный фиолетовым: спокойная подложка с фиолетовым текстом.
# Так рабочая кнопка видна сразу, а редкие акценты (красная запись,
# фиолетовое ключевое действие, синяя рамка-открыватель) остаются ярче.
ACTION_STYLES = {
    # обычное действие: запуск инструмента (по умолчанию dry-run)
    "safe": {"fg": ("#ede9fb", "#2e2946"),
             "hover": ("#ddd6f6", "#3a3358"),
             "text": ("#4c3fa3", "#cfc7f2")},
    # ключевое действие, пишет новые файлы (экспорт, сохранение)
    "primary": {"fg": ("#7c3aed", "#8b5cf6"),
                "hover": ("#6d28d9", "#7c3aed"),
                "text": "#ffffff"},
    # реальная запись/удаление/откат — единственный яркий «стоп»-цвет
    "danger": {"fg": ("#dc2626", "#ef4444"),
               "hover": ("#b91c1c", "#dc2626"),
               "text": "#ffffff"},
    # служебные действия — нейтральные, спокойные
    "neutral": {"fg": ("#e8ecf2", "#2e3542"),
                "hover": ("#d9dfe8", "#3d4658"),
                "text": ("#2b3442", "#d3d9e4")},
    # кнопка-открыватель подменю/окна/списка (витрина, журнал, папка
    # отчётов): НЕ заливка, а синяя рамка + синий текст + стрелка «▸».
    # fg "transparent" — кнопка выглядит «просветом с рамкой», на фоне
    # спокойных кнопок заметна формой, а не только цветом
    "open": {"fg": "transparent",
             "hover": ("#dbeafe", "#2a3a5e"),
             "text": ("#1d4ed8", "#82b1fc"),
             "border": ("#2563eb", "#3b82f6")},
}


class ActionButton(ctk.CTkButton):
    """Кнопка действия с семантическим видом и фиксированным размером.

    kind: safe (спокойная обычная), primary (фиолетовое ключевое
    действие), danger (красная запись), neutral (спокойная служебная),
    open (синяя РАМКА со «▸» — «ведёт куда-то ещё»). Для кнопок,
    которые пишут файлы, вызывайте link_danger(var_чекбокса
    «Применить»): пока галочка снята кнопка спокойная/фиолетовая,
    при включении становится красной.

    submenu=True — кнопка открывает подменю/окно/список (витрина,
    журнал, папка отчётов): текст получает стрелку «▸», вид по
    умолчанию — «open»: синяя рамка вместо заливки. Отличается не
    только цветом, но и формой — сразу видно, что за кнопкой не
    прямой запуск инструмента, а ещё какой-то список или окно."""

    # 07.11: маркер «открывает что-то ещё» — из текста и вида сразу видно
    SUBMENU_MARK = " \u25b8"  # ▸

    def __init__(self, master, text, command, tooltip=None, kind=None,
                 width=235, height=34, submenu=False):
        if submenu:
            text = text + self.SUBMENU_MARK
            if kind is None:
                kind = "open"
        if kind is None:
            kind = "primary"
        style = ACTION_STYLES.get(kind, ACTION_STYLES["primary"])
        # 07.11 (редизайн): кнопка гарантированно вмещает подпись при
        # любом шрифте и любом ui.font_size: width из карточки — минимум,
        # а не жёсткое значение (раньше при крупном шрифте подписи
        # обрезались молча — их ловил только геометрический аудит)
        try:
            need = int(tkfont.Font(font=FONT_BOLD).measure(text)) + 30
            width = max(width, need)
        except Exception:
            pass
        super().__init__(master, text=text, command=command,
                         width=width, height=height,
                         font=FONT_BOLD,
                         fg_color=style["fg"], hover_color=style["hover"],
                         text_color=style["text"],
                         border_width=2 if "border" in style else 0,
                         border_color=style.get("border"),
                         corner_radius=8,
                         cursor="hand2")
        self._base_kind = kind
        self._danger_var = None
        # 05.11: текст подсказки доступен аудиту схемы кнопок
        # (test_gui_buttons.py собирает docs/BUTTONS.md из него)
        self.tooltip_text = tooltip or ""
        self.pack(anchor="w", pady=(8, 0))
        if tooltip:
            Tooltip(self, tooltip)

    # 24.10: цвет кнопки следует за чекбоксом реальной записи.
    # invert=True — опасность при СНЯТОЙ галочке (например «Только отчёт»
    # включён = безопасно, выключен = реальная запись).
    def link_danger(self, var, invert=False):
        self._danger_var = var
        self._danger_invert = invert
        try:
            var.trace_add("write", lambda *_: self._sync_danger())
        except Exception:
            pass
        self._sync_danger()
        return self

    def _sync_danger(self):
        if self._danger_var is None:
            return
        on = bool(self._danger_var.get())
        risky = (not on) if getattr(self, "_danger_invert", False) else on
        self.set_kind("danger" if risky else self._base_kind)

    def set_kind(self, kind):
        """Явная смена семантики (когда опасность зависит от двух галочек)."""
        style = ACTION_STYLES.get(kind, ACTION_STYLES["primary"])
        try:
            self.configure(fg_color=style["fg"], hover_color=style["hover"],
                           text_color=style["text"],
                           border_width=2 if "border" in style else 0,
                           border_color=style.get("border"))
        except Exception:
            pass


# 24.10: прежнее имя оставлено — вкладки и обход кнопок используют его
BigButton = ActionButton

class LogPanel(ctk.CTkFrame):
    """Журнал вывода: поиск с подсветкой, умный автоскролл, масштаб.

    24.10: по стандарту окно вывода стало отдельной вкладкой с
    инструментами. Текст только для чтения, вставка идёт через append().
    Автоскролл следует за выводом, пока пользователь стоит у низа;
    прокрутка вверх останавливает слежение, возврат вниз включает снова.
    """

    TAGS = ("ok", "warn", "err", "cmd", "dim", "found")

    def __init__(self, master, cfg, on_save_report=None):
        super().__init__(master, fg_color=("gray92", "gray14"),
                         corner_radius=12)
        self.cfg = cfg
        self.on_save_report = on_save_report
        self._follow = True
        self._follow_job = None
        self._query = ""
        try:
            size = int(cfg.get("ui.log_font", 11))
        except Exception:
            size = 11
        self._font_size = max(8, min(24, size))
        # 24.10: ограничение журнала, чтобы долгие сканы не съедали память
        try:
            limit = int(cfg.get("ui.log_limit", 5000))
        except Exception:
            limit = 5000
        self._max_lines = max(500, min(100000, limit)) if limit else 5000
        # 06.11: перенос длинных строк журнала — настройка ui.log_wrap
        # (в JSON может лежать строка «false» — сниваем её явно)
        _w = cfg.get("ui.log_wrap", True)
        if isinstance(_w, str):
            _w = _w.strip().lower() not in ("", "false", "0", "no")
        self._wrap_word = bool(_w)
        self._font = ctk.CTkFont(family=MONO_FAMILY, size=self._font_size)
        self._build()

    # --- сборка ---

    def _build(self):
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", padx=12, pady=(10, 2))

        self.search_var = tk.StringVar()
        self.search = ctk.CTkEntry(top, textvariable=self.search_var,
                                   placeholder_text=tr("w.log.search_ph"),
                                   height=30, width=280, font=FONT)
        self.search.pack(side="left")
        self.search.bind("<Return>", lambda e: self.run_search())
        self.search.bind("<Escape>", lambda e: self.clear_search())
        Tooltip(self.search, tr("w.tip.search"))

        b_find = ctk.CTkButton(top, text=tr("w.log.find"), width=76, height=30,
                               font=FONT, command=self.run_search,
                               **SMALL_BUTTON)
        b_find.pack(side="left", padx=(6, 0))
        b_reset = ctk.CTkButton(top, text=tr("w.log.reset"), width=70, height=30,
                                font=FONT, command=self.clear_search,
                                **SMALL_BUTTON)
        b_reset.pack(side="left", padx=(4, 0))
        Tooltip(b_reset, tr("w.tip.reset"))

        self.search_label = ctk.CTkLabel(top, text="", font=FONT_SMALL,
                                         text_color=("gray40", "gray55"))
        self.search_label.pack(side="left", padx=(10, 0))

        b_plus = ctk.CTkButton(top, text="А+", width=38, height=30, font=FONT,
                               command=lambda: self.zoom(1), **SMALL_BUTTON)
        b_plus.pack(side="right")
        Tooltip(b_plus, tr("w.tip.bigger"))
        self.zoom_label = ctk.CTkLabel(top, text=str(self._font_size),
                                       font=FONT_SMALL, width=26)
        self.zoom_label.pack(side="right", padx=2)
        b_minus = ctk.CTkButton(top, text="А-", width=38, height=30, font=FONT,
                                command=lambda: self.zoom(-1), **SMALL_BUTTON)
        b_minus.pack(side="right")
        Tooltip(b_minus, tr("w.tip.smaller"))

        tools = ctk.CTkFrame(self, fg_color="transparent")
        tools.pack(fill="x", padx=12, pady=(2, 4))
        b_clear = ctk.CTkButton(tools, text=tr("w.log.clear"), width=90, height=28,
                                font=FONT_SMALL, command=self.clear,
                                **SMALL_BUTTON)
        b_clear.pack(side="left")
        Tooltip(b_clear, tr("w.tip.clear"))
        b_copy = ctk.CTkButton(tools, text=tr("w.menu.copy_all"), width=120,
                               height=28, font=FONT_SMALL,
                               command=self.copy_all, **SMALL_BUTTON)
        b_copy.pack(side="left", padx=6)
        Tooltip(b_copy, tr("w.tip.copy_all"))
        b_rep = ctk.CTkButton(tools, text=tr("w.log.report"), width=80, height=28,
                              font=FONT_SMALL, command=self.save_report,
                              **SMALL_BUTTON)
        b_rep.pack(side="left")
        Tooltip(b_rep, tr("w.tip.report"))
        ctk.CTkLabel(tools, text=tr("w.log.hints"),
                     font=FONT_SMALL, text_color=("gray45", "gray55"),
                     anchor="e").pack(side="right")

        self.text = ctk.CTkTextbox(self,
                                   wrap="word" if self._wrap_word else "none",
                                   font=self._font,
                                   corner_radius=10, border_width=1,
                                   border_color=("#e3e6ec", "#2a2f3a"),
                                   activate_scrollbars=True)
        self.text.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        self.text.configure(state="disabled")
        for seq in ("<Configure>", "<MouseWheel>", "<ButtonRelease-1>",
                    "<KeyRelease>"):
            try:
                self.text.bind(seq, lambda e: self._schedule_follow())
            except Exception:
                pass
        # 07.11 (редизайн): журнал — поле вывода: правый клик копирует
        # (выделенное/всё), Ctrl+C и Ctrl+A работают в выключенном состоянии
        attach_text_clip_menu(self.text)
        self._init_tags()

    def _init_tags(self):
        try:
            self.text.tag_config("found", background="#fde68a",
                                 foreground="#111827")
        except Exception:
            pass

    # --- вид ---

    def set_wrap(self, on):
        """06.11: перенос строк включается/выключается на лету —
        настройка «Переносить длинные строки в журнале» без перезапуска."""
        self._wrap_word = bool(on)
        try:
            self.text.configure(wrap="word" if on else "none")
        except Exception:
            pass

    def apply_theme(self, p):
        """Перекраска нестандартных частей: полотно, курсор, выделение, теги."""
        try:
            self.text.configure(
                fg_color=p["log_bg"], text_color=p["log_fg"],
                border_color=("#e3e6ec", "#2a2f3a"),
                scrollbar_button_color=p["seg_fg"],
                scrollbar_button_hover_color=p["accent"])
            inner = getattr(self.text, "_textbox", None)
            if inner is not None:
                inner.configure(selectbackground=p["sel"],
                                selectforeground=p["log_fg"],
                                insertbackground=p["insert"])
            self.text.tag_config("ok", foreground=p["ok"])
            self.text.tag_config("warn", foreground=p["warn"])
            self.text.tag_config("err", foreground=p["err"])
            self.text.tag_config("cmd", foreground=p["accent"])
            self.text.tag_config("dim", foreground=p["dim"])
            # 05.12: нейтральный уровень «info» из _toast настроек —
            # раньше рисовался без цвета (нашёл tools/log_audit.py)
            self.text.tag_config("info", foreground=p["accent"])
        except Exception:
            pass

    # --- вывод ---

    def _schedule_follow(self):
        try:
            if self._follow_job:
                self.after_cancel(self._follow_job)
            self._follow_job = self.after(10, self._sync_follow)
        except Exception:
            pass

    def _sync_follow(self):
        self._follow_job = None
        try:
            self._follow = self.text.yview()[1] > 0.998
        except Exception:
            pass

    def _limit(self):
        """24.10: лимит читается на каждой вставке, чтобы настройка
        «Строк в журнале» применялась без перезапуска."""
        try:
            limit = int(self.cfg.get("ui.log_limit", 5000) or 5000)
        except Exception:
            limit = 5000
        return max(500, min(100000, limit))

    def append(self, text, tag=None):
        if not text:
            return
        try:
            # 24.10: если пользователь вернулся вниз перетаскиванием
            # полосы прокрутки, событий мыши у текста может не быть —
            # проверяем фактическое положение перед вставкой
            if not self._follow:
                try:
                    self._follow = self.text.yview()[1] > 0.998
                except Exception:
                    pass
            state = self.text.cget("state")
            if state == "disabled":
                self.text.configure(state="normal")
            if tag:
                self.text.insert("end", text, tag)
            else:
                self.text.insert("end", text)
            # 24.10: старые строки сверх лимита убираем из окна
            try:
                max_lines = self._limit()
                total = int(self.text.index("end-1c").split(".")[0])
                if total > max_lines + 300:
                    self.text.delete("1.0", f"{total - max_lines + 1}.0")
            except Exception:
                pass
            if state == "disabled":
                self.text.configure(state="disabled")
            if self._follow:
                self.text.see("end")
        except Exception:
            pass

    def get_text(self):
        try:
            return self.text.get("1.0", "end").rstrip()
        except Exception:
            return ""

    def clear(self):
        try:
            state = self.text.cget("state")
            if state == "disabled":
                self.text.configure(state="normal")
            self.text.delete("1.0", "end")
            if state == "disabled":
                self.text.configure(state="disabled")
            self.clear_search()
            self.search_label.configure(text=tr("w.log.cleared"))
        except Exception:
            pass

    def copy_all(self):
        data = self.get_text()
        if not data:
            self.search_label.configure(text=tr("w.log.empty"))
            return
        try:
            self.clipboard_clear()
            self.clipboard_append(data)
            self.search_label.configure(text=tr("w.log.copied"))
        except Exception:
            pass

    def save_report(self):
        if self.on_save_report:
            self.on_save_report(self.get_text())

    # --- поиск ---

    def run_search(self):
        q = self.search_var.get().strip()
        self._query = q
        try:
            self.text.tag_remove("found", "1.0", "end")
        except Exception:
            return
        if not q:
            self.search_label.configure(text="")
            return
        count = 0
        start = "1.0"
        first = None
        try:
            while True:
                pos = self.text.search(q, start, stopindex="end", nocase=True)
                if not pos:
                    break
                end = f"{pos}+{len(q)}c"
                self.text.tag_add("found", pos, end)
                if first is None:
                    first = pos
                start = end
                count += 1
            self.text.tag_raise("found")
            if first:
                self.text.see(first)
        except Exception:
            pass
        self.search_label.configure(
            text=tr("w.log.found").format(n=count) if count
            else tr("w.log.not_found"))

    def clear_search(self):
        self._query = ""
        try:
            self.text.tag_remove("found", "1.0", "end")
        except Exception:
            pass
        try:
            self.search_var.set("")
        except Exception:
            pass
        self.search_label.configure(text="")

    def focus_search(self):
        try:
            self.search.focus_set()
            self.search.select_range(0, "end")
        except Exception:
            pass

    # --- масштаб ---

    def zoom(self, delta):
        self._font_size = max(8, min(24, self._font_size + delta))
        try:
            self._font.configure(size=self._font_size)
            self.zoom_label.configure(text=str(self._font_size))
            self.cfg.set("ui.log_font", self._font_size)
        except Exception:
            pass
