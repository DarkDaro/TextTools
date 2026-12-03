"""Вкладка «Замены»: md_replace (4 режима), char_search, refile.
18.09: переделана на CustomTkinter (widgets_ctk)."""
import customtkinter as ctk

from gui_config import CFG
from core.i18n import tr
from widgets_ctk import (PathField, EntryField, CheckField, HelpBox,
                         Section, Tooltip, ActionButton, button_row)
from wrappers import (cmd_md_replace, cmd_md_find_bad, cmd_md_fix_encoding,
                      cmd_md_strip_bad, cmd_char_search, cmd_refile)


class ReplaceTab(ctk.CTkFrame):
    LABEL = "Замены"

    def _build(self, parent):
        HelpBox(parent, text=tr("replace.help"))

        # --- 1. замена текста ---
        s1 = Section(parent, tr("replace.section.md"),
                     subtitle=tr("replace.fmt.word"))
        self.f_vault = PathField(s1.inner, tr("replace.path.vault"), "md_vault", CFG,
                                 file_mode="both",
                                 tooltip=tr("replace.tip.vault"))
        self.f_old = EntryField(s1.inner, tr("replace.e.find"), "md_old", CFG,
                                tooltip=tr("replace.tip.find"))
        self.f_new = EntryField(s1.inner, tr("replace.e.repl"), "md_new", CFG,
                                tooltip=tr("replace.tip.repl"))
        r1 = ctk.CTkFrame(s1.inner, fg_color="transparent")
        r1.pack(fill="x", pady=4)
        self.c_regex = CheckField(r1, tr("replace.c.regex"), "md_regex", CFG,
                                  tooltip=tr("replace.tip.regex"))
        self.c_regex.pack(side="left", padx=(0, 12))
        self.c_apply = CheckField(r1, tr("replace.c.apply"), "md_apply", CFG,
                                  default=False,
                                  tooltip=tr("replace.tip.apply"))
        self.c_apply.pack(side="left", padx=12)
        self.c_nobak = CheckField(r1, tr("replace.c.nobak"), "md_no_backup", CFG,
                                  default=False,
                                  tooltip=tr("replace.tip.nobak"))
        self.c_nobak.pack(side="left", padx=12)
        row1 = button_row(s1.inner)
        b_md = ActionButton(
            row1, tr("replace.b.md"), self._run_md_replace,
            kind="safe", width=235,
            tooltip=tr("replace.tip.md"))
        b_md.pack(side="left")
        b_md.link_danger(self.c_apply.var)

        # --- 2. спецрежимы ---
        s2 = Section(parent, tr("replace.section.spec"),
                     subtitle=tr("replace.fmt.word"))
        self.f_vault2 = PathField(s2.inner, tr("replace.path.vault"), "md_vault", CFG,
                                  file_mode="both",
                                  tooltip=tr("replace.tip.vault_shared"))
        r2 = button_row(s2.inner, pady=(4, 0))
        b1 = ActionButton(r2, tr("replace.b.find_bad"), self._run_find_bad,
                          kind="safe", width=190, tooltip=None)
        b1.pack(side="left", padx=(0, 8))
        Tooltip(b1, tr("replace.tip.find_bad"))
        b2 = ActionButton(r2, tr("replace.b.fix_utf8"), self._run_fix_encoding,
                          kind="safe", width=150)
        b2.pack(side="left", padx=(0, 8))
        Tooltip(b2, tr("replace.tip.fix_utf8"))
        # 08.11: ряд делился надвое — при масштабе 1.25 не влезал в 900px
        r2b = button_row(s2.inner, pady=(4, 0))
        b3 = ActionButton(r2b, tr("replace.b.strip"), self._run_strip_bad,
                          kind="safe", width=150)
        b3.pack(side="left", padx=(0, 8))
        Tooltip(b3, tr("replace.tip.strip"))
        self.c_spec = CheckField(r2b, tr("replace.c.spec"), "mdspec_apply", CFG,
                                 default=False,
                                 tooltip=tr("replace.tip.spec"))
        self.c_spec.pack(side="left", padx=16)
        b2.link_danger(self.c_spec.var)
        b3.link_danger(self.c_spec.var)

        # --- 3. char_search ---
        s3 = Section(parent, tr("replace.section.cs"),
                     subtitle=tr("replace.fmt.word"))
        self.f_cs_vault = PathField(s3.inner, tr("replace.path.vault"), "cs_vault", CFG,
                                    file_mode="both",
                                    tooltip=tr("replace.tip.cs_vault"))
        self.f_cs_char = EntryField(s3.inner, tr("replace.e.cs_char"), "cs_char",
                                    CFG, placeholder=tr("replace.ph.all"),
                                    tooltip=tr("replace.tip.cs_char"))
        self.c_fix = CheckField(s3.inner, tr("replace.c.cs_fix"), "cs_fix",
                                CFG, default=False,
                                tooltip=tr("replace.tip.cs_fix"))
        self.c_fix.pack(anchor="w")
        # 22.09: точечный фикс одного слова (--fix-word) — опечатки без реестра
        self.f_csw_bad = EntryField(s3.inner, tr("replace.e.word_bad"), "cs_word_bad", CFG,
                                    placeholder="Кайзо",
                                    tooltip=tr("replace.tip.word_bad"))
        self.f_csw_good = EntryField(s3.inner, tr("replace.e.repl"), "cs_word_good", CFG,
                                     placeholder="Кайдзо",
                                     tooltip=tr("replace.tip.word_good"))
        self.c_fw_dry = CheckField(s3.inner, tr("replace.c.dry"), "cs_fw_dry",
                                   CFG, default=True,
                                   tooltip=tr("replace.tip.fw_dry"))
        self.c_fw_dry.pack(anchor="w")
        row3 = button_row(s3.inner)
        b_cs = ActionButton(
            row3, tr("replace.b.cs"), self._run_char_search,
            kind="safe", width=180,
            tooltip=tr("replace.tip.cs"))
        b_cs.pack(side="left", padx=(0, 8))
        b_cs.link_danger(self.c_fix.var)
        self.b_fix_word = ActionButton(
            row3, tr("replace.b.fix_word"), self._run_char_fix_word,
            kind="safe", width=200,
            tooltip=tr("replace.tip.fix_word"))
        self.b_fix_word.pack(side="left")
        self.b_fix_word.link_danger(self.c_fw_dry.var, invert=True)

        # --- 4. refile ---
        s4 = Section(parent, tr("replace.section.rf"),
                     subtitle=tr("replace.fmt.custom"))
        self.f_rf = PathField(s4.inner, tr("replace.path.both"), "rf_dir", CFG, file_mode="both",
                              tooltip=tr("replace.tip.rf_path"))
        self.f_pat = EntryField(s4.inner, tr("replace.e.pattern"), "rf_pattern", CFG,
                                tooltip=tr("replace.tip.pattern"))
        self.f_repl = EntryField(s4.inner, tr("replace.e.replacement"), "rf_repl", CFG,
                                 tooltip=tr("replace.tip.replacement"))
        self.f_exts = EntryField(s4.inner, tr("replace.e.exts"), "rf_exts", CFG,
                                 placeholder="md txt",
                                 tooltip=tr("replace.tip.exts"))
        self.c_rf = CheckField(s4.inner, tr("replace.c.apply"), "rf_apply", CFG,
                               default=False,
                               tooltip=tr("replace.tip.rf_apply"))
        self.c_rf.pack(anchor="w")
        row4 = button_row(s4.inner)
        b_rf = ActionButton(
            row4, tr("replace.b.run"), self._run_refile,
            kind="safe", width=235,
            tooltip=tr("replace.tip.run"))
        b_rf.pack(side="left")
        b_rf.link_danger(self.c_rf.var)

    def _log(self, msg):
        from gui_ctk import _app
        _app.log_line(msg)

    def _run_md_replace(self):
        from gui_ctk import run_cmd
        vault = self.f_vault.get()
        old = self.f_old.get()
        if not vault or not old:
            self._log(tr("replace.log.vault_old"))
            return
        run_cmd(cmd_md_replace(vault, old, self.f_new.get(),
                               is_regex=self.c_regex.get(),
                               dry_run=not self.c_apply.get(),
                               no_backup=self.c_nobak.get()))

    def _run_find_bad(self):
        from gui_ctk import run_cmd
        v = self.f_vault2.get()
        if not v:
            self._log(tr("replace.log.vault"))
            return
        run_cmd(cmd_md_find_bad(v))

    def _run_fix_encoding(self):
        from gui_ctk import run_cmd
        v = self.f_vault2.get()
        if not v:
            self._log(tr("replace.log.vault"))
            return
        run_cmd(cmd_md_fix_encoding(v, dry_run=not self.c_spec.get()))

    def _run_strip_bad(self):
        from gui_ctk import run_cmd
        v = self.f_vault2.get()
        if not v:
            self._log(tr("replace.log.vault"))
            return
        run_cmd(cmd_md_strip_bad(v, dry_run=not self.c_spec.get()))

    def _run_char_search(self):
        from gui_ctk import run_cmd
        v = self.f_cs_vault.get()
        if not v:
            self._log(tr("replace.log.vault"))
            return
        fix = self.c_fix.get()
        char = self.f_cs_char.get()
        # 24.10: «все» в поле — это не имя персонажа, а просьба проверить
        # всех; раньше внешний скрипт падал с «персонаж не найден»
        if char.strip().lower() in ("все", "all", "*"):
            char = ""
        cmd = cmd_char_search(v, char=char or None, fix=fix, dry_run=not fix)
        if not fix:
            cmd = [c for c in cmd if c != "--dry-run"]
        run_cmd(cmd)

    def _run_char_fix_word(self):
        # 22.09: точечная замена слова через --fix-word
        from gui_ctk import run_cmd
        from wrappers import cmd_char_fix_word
        v = self.f_cs_vault.get()
        bad = self.f_csw_bad.get()
        good = self.f_csw_good.get()
        if not v:
            self._log(tr("replace.log.vault"))
            return
        if not bad or not good:
            self._log(tr("replace.log.words"))
            return
        run_cmd(cmd_char_fix_word(v, bad, good, dry_run=self.c_fw_dry.get()))

    def _run_refile(self):
        from gui_ctk import run_cmd
        d = self.f_rf.get()
        pat = self.f_pat.get()
        if not d or not pat:
            self._log(tr("replace.log.folder_pattern"))
            return
        exts = [e.strip() for e in self.f_exts.get().split() if e.strip()]
        run_cmd(cmd_refile(d, pat, replacement=self.f_repl.get(),
                           exts=exts or None, dry_run=not self.c_rf.get()))