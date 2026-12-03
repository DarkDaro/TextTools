"""Вкладка «Чистка»: emoji-cleaner + clean_text_files + whitespace_clean.
18.09: переделана на CustomTkinter (widgets_ctk).
05.11: АНТИРЕШИМОСТЬ переехала во вкладку «Писателям» (tabs_writers)."""
import customtkinter as ctk

from gui_config import CFG
from core.i18n import tr
from widgets_ctk import (PathField, CheckField, HelpBox, Section,
                         ActionButton, button_row, EntryField, FONT_SMALL)
from wrappers import cmd_emoji_clean, cmd_clean_text


class CleanTab(ctk.CTkFrame):
    LABEL = "Чистка"

    def _build(self, parent):
        HelpBox(parent, text=tr("clean.help"))

        # --- emoji ---
        s1 = Section(parent, tr("clean.section.emoji"),
                     subtitle=tr("clean.fmt.word"))
        self.f_emoji = PathField(s1.inner, tr("clean.path.both"),
                                 "clean_emoji_input", CFG,
                                 file_mode="both",
                                 tooltip=tr("clean.tip.path_any"))
        r1 = ctk.CTkFrame(s1.inner, fg_color="transparent")
        r1.pack(fill="x", pady=4)
        self.c_dry = CheckField(r1, tr("clean.c.dry"), "emoji_dry_run", CFG,
                                default=True,
                                tooltip=tr("clean.tip.dry"))
        self.c_dry.pack(side="left", padx=(0, 12))
        self.c_bak = CheckField(r1, tr("clean.c.bak"), "emoji_backup", CFG,
                                default=False,
                                tooltip=tr("clean.tip.bak"))
        self.c_bak.pack(side="left", padx=12)
        self.c_res = CheckField(r1, tr("clean.c.res"), "emoji_restore", CFG,
                                default=False,
                                tooltip=tr("clean.tip.res"))
        self.c_res.pack(side="left", padx=12)

        # 24.10: при восстановлении из .bak режим dry-run и бэкап
        # бессмысленны — гасим их, чтобы не путать
        def _sync_restore(*_):
            state = "disabled" if self.c_res.get() else "normal"
            try:
                self.c_dry.configure(state=state)
                self.c_bak.configure(state=state)
            except Exception:
                pass

        try:
            self.c_res.var.trace_add("write", _sync_restore)
        except Exception:
            pass
        _sync_restore()

        row1 = button_row(s1.inner)
        self.b_emoji = ActionButton(
            row1, tr("clean.b.emoji"), self._run_emoji,
            kind="safe", width=235,
            tooltip=tr("clean.tip.emoji"))
        self.b_emoji.pack(side="left")

        # 24.10: кнопка краснеет, если возможна реальная запись —
        # снят dry-run или включено восстановление из .bak
        def _sync_emoji(*_):
            risky = bool(self.c_res.get()) or not bool(self.c_dry.get())
            self.b_emoji.set_kind("danger" if risky else "safe")
        for _v in (self.c_dry.var, self.c_res.var):
            try:
                _v.trace_add("write", _sync_emoji)
            except Exception:
                pass
        _sync_emoji()

        # 21.11: следы ИИ — невидимые символы, табы/пробелы, отчёт
        r2 = ctk.CTkFrame(s1.inner, fg_color="transparent")
        r2.pack(fill="x", pady=(0, 4))
        self.c_invisible = CheckField(
            r2, tr("clean.c.invisible"), "emoji_invisible", CFG, default=False,
            tooltip=tr("clean.tip.invisible"))
        self.c_invisible.pack(side="left", padx=(0, 12))
        self.c_ws = CheckField(
            r2, tr("clean.c.ws"), "emoji_ws", CFG, default=False,
            tooltip=tr("clean.tip.ws"))
        self.c_ws.pack(side="left", padx=12)

        self.b_ai = ActionButton(
            row1, tr("clean.b.ai"), self._run_ai_scan,
            kind="safe", width=190,
            tooltip=tr("clean.tip.ai"))
        self.b_ai.pack(side="left", padx=(8, 0))

        # --- clean_text_files ---
        s2 = Section(parent, tr("clean.section.garbage"),
                     subtitle=tr("clean.fmt.md"))
        self.f_text = PathField(s2.inner, tr("clean.path.folder"),
                                "clean_text_input", CFG,
                                file_mode="both",
                                tooltip=tr("clean.tip.path_folder"))
        self.c_fix = CheckField(s2.inner, tr("clean.c.fix"), "clean_text_fix",
                                CFG, default=False,
                                tooltip=tr("clean.tip.fix"))
        self.c_fix.pack(anchor="w")
        ctk.CTkLabel(s2.inner, justify="left", anchor="w", font=FONT_SMALL,
                     text=tr("clean.hint.report_only")
                     ).pack(anchor="w")
        row2 = button_row(s2.inner)
        b_text = ActionButton(
            row2, tr("clean.b.garbage"), self._run_clean_text,
            kind="safe", width=235,
            tooltip=tr("clean.tip.garbage"))
        b_text.pack(side="left")
        b_text.link_danger(self.c_fix.var)

        # --- whitespace_clean (18.09) ---
        s3 = Section(parent, tr("clean.section.ws"),
                     subtitle=tr("clean.fmt.word"))
        self.f_ws = PathField(s3.inner, tr("clean.path.both"), "ws_input", CFG,
                              file_mode="both",
                              tooltip=tr("clean.tip.file_or_folder"))
        r3 = ctk.CTkFrame(s3.inner, fg_color="transparent")
        r3.pack(fill="x", pady=4)
        self.c_ws_fix = CheckField(r3, tr("clean.c.apply"), "ws_fix", CFG,
                                   default=False,
                                   tooltip=tr("clean.tip.apply_plain"))
        self.c_ws_fix.pack(side="left", padx=(0, 16))
        self.c_ws_breaks = CheckField(r3, tr("clean.c.keep_breaks"),
                                      "ws_keep_breaks", CFG, default=False,
                                      tooltip=tr("clean.tip.keep_breaks"))
        self.c_ws_breaks.pack(side="left", padx=16)
        ctk.CTkLabel(s3.inner, justify="left", anchor="w", font=FONT_SMALL,
                     wraplength=500, text=tr("clean.hint.ws")
        ).pack(anchor="w", pady=(0, 2))
        row3 = button_row(s3.inner)
        b_ws = ActionButton(
            row3, tr("clean.b.ws"), self._run_whitespace,
            kind="safe", width=235,
            tooltip=tr("clean.tip.ws_run"))
        b_ws.pack(side="left")
        b_ws.link_danger(self.c_ws_fix.var)

        # --- 4. кодировки (01.10) ---
        s4 = Section(parent, tr("clean.section.utf8"),
                     subtitle=tr("clean.fmt.md"))
        self.f_utf8 = PathField(s4.inner, tr("clean.path.both"), "utf8_input", CFG,
                                file_mode="both",
                                tooltip=tr("clean.tip.path_utf8"))
        self.c_utf8_fix = CheckField(s4.inner, tr("clean.c.apply"),
                                     "utf8_fix", CFG, default=False,
                                     tooltip=tr("clean.tip.utf8_fix"))
        self.c_utf8_fix.pack(anchor="w")
        row4 = button_row(s4.inner)
        b_utf8 = ActionButton(
            row4, tr("clean.b.utf8"), self._run_utf8,
            kind="safe", width=235,
            tooltip=tr("clean.tip.utf8"))
        b_utf8.pack(side="left")
        b_utf8.link_danger(self.c_utf8_fix.var)

        # --- 5. эмодзи → SVG-иконки в html (04.11; 07.11: секция 5 после
        # переезда типографики в «Писателям») ---
        s5 = Section(parent, tr("clean.section.icons"),
                     subtitle=tr("clean.fmt.html"))
        self.f_icons = PathField(s5.inner, tr("clean.path.both"), "icons_input", CFG,
                                 file_mode="both",
                                 tooltip=tr("clean.tip.path_icons"))
        r5 = ctk.CTkFrame(s5.inner, fg_color="transparent")
        r5.pack(fill="x", pady=4)
        self.c_icons_fix = CheckField(r5, tr("clean.c.apply"), "icons_fix", CFG,
                                      default=False,
                                      tooltip=tr("clean.tip.icons_fix"))
        self.c_icons_fix.pack(side="left", padx=(0, 16))
        self.c_icons_nobak = CheckField(r5, tr("clean.c.no_bak"), "icons_no_bak", CFG,
                                        default=False,
                                        tooltip=tr("clean.tip.no_bak"))
        self.c_icons_nobak.pack(side="left", padx=16)
        ctk.CTkLabel(s5.inner, justify="left", anchor="w", font=FONT_SMALL,
                     wraplength=500, text=tr("clean.hint.icons")
        ).pack(anchor="w", pady=(0, 2))
        row5 = button_row(s5.inner)
        b_icons = ActionButton(
            row5, tr("clean.b.icons"), self._run_icons,
            kind="safe", width=235,
            tooltip=tr("clean.tip.icons"))
        b_icons.pack(side="left")
        b_icons.link_danger(self.c_icons_fix.var)

        # --- 6. мусорные разделители (04.11) ---
        s6 = Section(parent, tr("clean.section.sep"),
                     subtitle=tr("clean.fmt.word"))
        self.f_sep = PathField(s6.inner, tr("clean.path.both"), "sep_input", CFG,
                               file_mode="both",
                               tooltip=tr("clean.tip.file_or_folder"))
        self.c_sep_fix = CheckField(s6.inner, tr("clean.c.apply"), "sep_fix",
                                    CFG, default=False,
                                    tooltip=tr("clean.tip.sep_fix"))
        self.c_sep_fix.pack(anchor="w")
        self.e_sep_min = EntryField(s6.inner, tr("clean.e.min"),
                                    "sep_min_run", CFG,
                                    width_label=160, placeholder="3",
                                    tooltip=tr("clean.tip.min"))
        self.e_sep_syms = EntryField(s6.inner, tr("clean.e.syms"),
                                     "sep_symbols", CFG,
                                     width_label=160,
                                     placeholder="*/=~-_+%&@•·—–§",
                                     tooltip=tr("clean.tip.syms"))
        ctk.CTkLabel(s6.inner, justify="left", anchor="w", font=FONT_SMALL,
                     wraplength=500, text=tr("clean.hint.sep")
        ).pack(anchor="w", pady=(0, 2))
        row6 = button_row(s6.inner)
        b_sep = ActionButton(
            row6, tr("clean.b.sep"), self._run_sep,
            kind="safe", width=235,
            tooltip=tr("clean.tip.sep"))
        b_sep.pack(side="left")
        b_sep.link_danger(self.c_sep_fix.var)

    def _log(self, msg):
        from gui_ctk import _app
        _app.log_line(msg)

    def _run_whitespace(self):
        from gui_ctk import run_internal
        p = self.f_ws.get()
        if not p:
            self._log(tr("clean.log.no_input"))
            return
        args = ["--input", p]
        if self.c_ws_fix.get():
            args.append("--fix")
        if self.c_ws_breaks.get():
            args.append("--keep-breaks")
        run_internal("whitespace_clean", args)

    def _run_utf8(self):
        from gui_ctk import run_internal
        p = self.f_utf8.get()
        if not p:
            self._log(tr("clean.log.no_input"))
            return
        args = ["--input", p]
        if self.c_utf8_fix.get():
            args.append("--fix")
        run_internal("utf8_convert", args)

    def _run_icons(self):
        from gui_ctk import run_internal
        p = self.f_icons.get()
        if not p:
            self._log(tr("clean.log.no_input"))
            return
        args = ["--input", p]
        if self.c_icons_fix.get():
            args.append("--fix")
        if self.c_icons_nobak.get():
            args.append("--no-bak")
        run_internal("icon_replace", args)

    def _run_sep(self):
        from gui_ctk import run_internal
        p = self.f_sep.get()
        if not p:
            self._log(tr("clean.log.no_input"))
            return
        args = ["--input", p]
        if self.c_sep_fix.get():
            args.append("--fix")
        min_run = self.e_sep_min.get()
        if min_run and not min_run.isdigit():
            self._log(tr("clean.log.min_int"))
            return
        if min_run:
            args += ["--min-run", min_run]
        syms = self.e_sep_syms.get()
        if syms:
            args += ["--symbols", syms]
        run_internal("separator_clean", args)

    def _run_emoji(self):
        p = self.f_emoji.get()
        if not p:
            self._log(tr("clean.log.no_input"))
            return
        from gui_ctk import run_cmd
        run_cmd(cmd_emoji_clean([p],
                                dry_run=self.c_dry.get(),
                                backup=self.c_bak.get(),
                                restore=self.c_res.get(),
                                invisible=self.c_invisible.get(),
                                ws=self.c_ws.get()))

    def _run_ai_scan(self):
        # 21.11: отчёт о следах ИИ — только чтение, код 1 = «есть следы»
        # (метка ai_scan в списке допуска, см. gui_ctk)
        p = self.f_emoji.get()
        if not p:
            self._log(tr("clean.log.no_input"))
            return
        from gui_ctk import run_cmd
        run_cmd(cmd_emoji_clean([p], ai_scan=True), label="ai_scan")

    def _run_clean_text(self):
        p = self.f_text.get()
        if not p:
            self._log(tr("clean.log.no_folder"))
            return
        from gui_ctk import run_cmd
        run_cmd(cmd_clean_text(p, apply=self.c_fix.get()))