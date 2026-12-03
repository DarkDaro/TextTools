"""Вкладка «Имена»: registry-builder + consistency + объяснение реестра.
18.09: переделана на CustomTkinter (widgets_ctk).
05.11: Ё/Е-аудит переехал во вкладку «Писателям» (tabs_writers)."""
import customtkinter as ctk

from gui_config import CFG
from core.i18n import tr
from widgets_ctk import (PathField, EntryField, CheckField, HelpBox,
                         Section, Tooltip, FONT_SMALL, FONT_MONO,
                         ActionButton, button_row)


class NamesTab(ctk.CTkFrame):
    LABEL = "Имена персонажей"

    def _build(self, parent):
        self.parent = parent
        HelpBox(parent, text=tr("names.help"))

        # --- Что такое реестр ---
        s0 = Section(parent, tr("names.section.registry"),
                     subtitle=tr("names.fmt.yaml"))
        Tooltip(s0, tr("names.tip.registry0"))
        ctk.CTkLabel(s0.inner, justify="left", font=FONT_MONO,
                     anchor="w", text=(
            '- имя: Лина\n'
            '  формы: [Лина, Лины, Лине, Лину, Линой]   # все варианты имени\n'
            '  старое: [Линна]               # как звали раньше\n'
            '  старое_опасное: [Лине]        # совпадает с формой другого имени\n'
            '  опечатки: [Лима]\n'
            '- имя: Эрика\n'
            '  формы: [Эрика, Эрике]\n'
            '  старое: []\n'
            "\n"
            + tr("names.registry.note")
        )).pack(anchor="w")

        # --- Шаг 1: registry-builder ---
        s1 = Section(parent, tr("names.section.step1"),
                     subtitle=tr("names.fmt.word"))
        self.f_input = PathField(s1.inner, tr("names.path.texts"), "names_input", CFG,
                                 file_mode="both",
                                 tooltip=tr("names.tip.texts"))
        self.f_registry = PathField(s1.inner, tr("names.path.registry"), "names_registry", CFG,
                                    file_mode="file",
                                    tooltip=tr("names.tip.registry_skip"))
        self.f_out = PathField(s1.inner, tr("names.path.out"), "names_out", CFG,
                               file_mode="file",
                               tooltip=tr("names.tip.out"))
        r = ctk.CTkFrame(s1.inner, fg_color="transparent")
        r.pack(fill="x", pady=4)
        ctk.CTkLabel(r, text=tr("names.e.min"), font=FONT_SMALL).pack(side="left")
        self.min_count = EntryField(r, "", "names_min_count", CFG, width_label=0)
        self.min_count.pack(side="left", padx=4)
        self.min_count.entry.configure(width=70)
        Tooltip(self.min_count.entry, tr("names.tip.min"))
        ctk.CTkLabel(r, text=tr("names.hint.min"),
                     font=FONT_SMALL).pack(side="left", padx=8)

        row1 = button_row(s1.inner)
        ActionButton(row1, tr("names.b.builder"), self._run_builder,
                     kind="safe", width=235,
                     tooltip=tr("names.tip.builder")).pack(side="left")

        # --- Шаг 2: consistency ---
        s2 = Section(parent, tr("names.section.step2"),
                     subtitle=tr("names.fmt.word"))
        self.f_cons_input = PathField(s2.inner, tr("names.path.texts"), "cons_input", CFG,
                                      file_mode="both",
                                      tooltip=tr("names.tip.cons_input"))
        self.f_cons_reg = PathField(s2.inner, tr("names.path.registry"), "cons_registry", CFG,
                                    file_mode="file",
                                    tooltip=tr("names.tip.registry_ex"))
        row2 = button_row(s2.inner)
        ActionButton(row2, tr("names.b.consistency"), self._run_consistency,
                     kind="safe", width=235,
                     tooltip=tr("names.tip.consistency")
                     ).pack(side="left")

        # --- Шаг 3: матрица упоминаний (01.10) ---
        s3 = Section(parent, tr("names.section.step3"),
                     subtitle=tr("names.fmt.word"))
        self.f_mat_input = PathField(s3.inner, tr("names.path.texts"), "mat_input", CFG,
                                     file_mode="both",
                                     tooltip=tr("names.tip.mat_input"))
        self.f_mat_reg = PathField(s3.inner, tr("names.path.registry"), "mat_registry", CFG,
                                   file_mode="file",
                                   tooltip=tr("names.tip.registry_same"))
        row3 = button_row(s3.inner)
        ActionButton(row3, tr("names.b.matrix"), self._run_matrix,
                     kind="safe", width=235,
                     tooltip=tr("names.tip.matrix")
                     ).pack(side="left")

        # --- Падежные формы реестра (01.10) ---
        s4 = Section(parent, tr("names.section.forms"),
                     subtitle=tr("names.fmt.yaml"))
        ctk.CTkLabel(s4.inner, justify="left", anchor="w", font=FONT_SMALL,
                     text=tr("names.hint.forms")
                     ).pack(anchor="w")
        self.f_forms_fill = CheckField(s4.inner, tr("names.c.fill"),
                                       "forms_fill", CFG, default=False,
                                       tooltip=tr("names.tip.fill"))
        self.f_forms_fill.pack(anchor="w")
        row4 = button_row(s4.inner)
        b_forms = ActionButton(
            row4, tr("names.b.forms"), self._run_forms,
            kind="safe", width=260,
            tooltip=tr("names.tip.forms"))
        b_forms.pack(side="left")
        b_forms.link_danger(self.f_forms_fill.var)

        # --- Кандидаты -> реестр (01.10) ---
        s5 = Section(parent, tr("names.section.merge"),
                     subtitle=tr("names.fmt.yaml"))
        self.f_merge_cand = PathField(s5.inner, tr("names.path.cands"), "merge_candidates",
                                      CFG, file_mode="file",
                                      tooltip=tr("names.tip.cands"))
        self.f_merge_reg = PathField(s5.inner, tr("names.path.registry"), "merge_registry", CFG,
                                     file_mode="file",
                                     tooltip=tr("names.tip.registry_main"))
        self.f_merge_names = EntryField(s5.inner, tr("names.e.names"),
                                        "merge_names", CFG,
                                        placeholder=tr("names.ph.all"),
                                        tooltip=tr("names.tip.names"))
        self.c_merge_add = CheckField(s5.inner, tr("names.c.merge_apply"),
                                      "merge_add", CFG, default=False,
                                      tooltip=tr("names.tip.merge_apply"))
        self.c_merge_add.pack(anchor="w")
        row5 = button_row(s5.inner)
        b_merge = ActionButton(
            row5, tr("names.b.merge"), self._run_merge_registry,
            kind="safe", width=260,
            tooltip=tr("names.tip.merge"))
        b_merge.pack(side="left")
        b_merge.link_danger(self.c_merge_add.var)

        # --- MOC-заметки персонажей (01.10) ---
        s6 = Section(parent, tr("names.section.moc"),
                     subtitle=tr("names.fmt.obs"))
        self.f_moc_input = PathField(s6.inner, "Vault:", "moc_input", CFG,
                                     file_mode="both",
                                     tooltip=tr("names.tip.moc_input"))
        self.f_moc_reg = PathField(s6.inner, tr("names.path.registry"), "moc_registry", CFG,
                                   file_mode="file",
                                   tooltip=tr("names.tip.registry_plain"))
        self.f_moc_dir = PathField(s6.inner, tr("names.path.moc_dir"), "moc_dir", CFG,
                                   file_mode="dir",
                                   tooltip=tr("names.tip.moc_dir"))
        self.c_moc_apply = CheckField(s6.inner, tr("names.c.moc_apply"), "moc_apply",
                                      CFG, default=False,
                                      tooltip=tr("names.tip.moc_apply"))
        self.c_moc_apply.pack(anchor="w")
        self.c_moc_update = CheckField(s6.inner, tr("names.c.moc_update"),
                                       "moc_update", CFG, default=False,
                                       tooltip=tr("names.tip.moc_update"))
        self.c_moc_update.pack(anchor="w")
        row6 = button_row(s6.inner)
        b_moc = ActionButton(
            row6, tr("names.b.moc"), self._run_moc,
            kind="safe", width=235,
            tooltip=tr("names.tip.moc"))
        b_moc.pack(side="left")
        b_moc.link_danger(self.c_moc_apply.var)

        # --- список персонажей и проверка имени (07.11) ---
        s7 = Section(parent, tr("names.section.cast"),
                     subtitle=tr("names.fmt.all"))
        self.f_cast = PathField(s7.inner, tr("names.path.cast"), "cast_input",
                                CFG, file_mode="both",
                                tooltip=tr("names.tip.cast"))
        row7 = button_row(s7.inner)
        ActionButton(row7, tr("names.b.cast"), self._run_cast,
                     kind="safe", width=235,
                     tooltip=tr("names.tip.cast_btn")
                     ).pack(side="left")
        self.e_name = EntryField(s7.inner, tr("names.e.name"), "name_check_input",
                                 CFG, placeholder=tr("names.ph.name"),
                                 tooltip=tr("names.tip.name"))
        row7b = button_row(s7.inner)
        ActionButton(row7b, tr("names.b.name_check"), self._run_name_check,
                     kind="safe", width=235,
                     tooltip=tr("names.tip.name_check")
                     ).pack(side="left")

        # 05.11: Ё/Е-аудит переехал во вкладку «Писателям» (tabs_writers)

    def _log(self, msg, tag=None):
        from gui_ctk import _app
        _app.log_line(msg, tag)

    def _run_builder(self):
        from gui_ctk import run_internal
        # 22.09: валидация пустого пути
        if not self.f_input.get():
            self._log(tr("names.log.texts"))
            return
        # 24.10: порог должен быть целым числом, иначе движок падает
        min_count = self.min_count.get() or "2"
        if not min_count.isdigit() or int(min_count) < 1:
            self._log(tr("names.log.min_int"),
                      "warn")
            return
        args = ["--input", self.f_input.get(),
                "--min-count", min_count]
        if self.f_out.get():
            args += ["--out", self.f_out.get()]
        if self.f_registry.get():
            args += ["--registry", self.f_registry.get()]
        run_internal("registry_builder", args)

    def _run_consistency(self):
        from gui_ctk import run_internal
        # 22.09: валидация пустых полей до запуска
        if not self.f_cons_input.get():
            self._log(tr("names.log.texts"))
            return
        if not self.f_cons_reg.get():
            self._log(tr("names.log.registry"))
            return
        args = ["--input", self.f_cons_input.get(),
                "--registry", self.f_cons_reg.get()]
        run_internal("consistency", args)

    def _run_matrix(self):
        from gui_ctk import run_internal
        if not self.f_mat_input.get():
            self._log(tr("names.log.texts"))
            return
        if not self.f_mat_reg.get():
            self._log(tr("names.log.registry"))
            return
        run_internal("character_matrix",
                     ["--input", self.f_mat_input.get(),
                      "--registry", self.f_mat_reg.get()])

    def _run_forms(self):
        from gui_ctk import run_internal
        if not self.f_cons_reg.get():
            self._log(tr("names.log.registry"))
            return
        args = ["--registry", self.f_cons_reg.get()]
        if self.f_forms_fill.get():
            args.append("--fill")
        run_internal("morph_forms", args)

    def _run_merge_registry(self):
        from gui_ctk import run_internal
        if not self.f_merge_cand.get():
            self._log(tr("names.log.cands"))
            return
        if not self.f_merge_reg.get():
            self._log(tr("names.log.registry"))
            return
        args = ["--candidates", self.f_merge_cand.get(),
                "--registry", self.f_merge_reg.get()]
        if self.f_merge_names.get():
            args += ["--names", self.f_merge_names.get()]
        if self.c_merge_add.get():
            args.append("--add")
        run_internal("registry_merge", args)

    def _run_moc(self):
        from gui_ctk import run_internal
        if not self.f_moc_input.get():
            self._log(tr("names.log.vault"))
            return
        if not self.f_moc_reg.get():
            self._log(tr("names.log.registry"))
            return
        if not self.f_moc_dir.get():
            self._log(tr("names.log.moc_dir"))
            return
        args = ["--input", self.f_moc_input.get(),
                "--registry", self.f_moc_reg.get(),
                "--out-dir", self.f_moc_dir.get()]
        if self.c_moc_apply.get():
            args.append("--apply")
        if self.c_moc_update.get():
            args.append("--update")
        run_internal("moc_builder", args)
    def _run_cast(self):
        # 07.11: список персонажей без повторов — лог reports/cast_list.txt
        from gui_ctk import run_internal
        if not self.f_cast.get():
            self._log(tr("names.log.cast_path"))
            return
        self._log(tr("names.log.collecting"))
        run_internal("cast_list", ["--input", self.f_cast.get()])

    def _run_name_check(self):
        # 07.11: проверка придуманного названия на занятость (оффлайн)
        from gui_ctk import run_internal
        name = self.e_name.get().strip()
        if not name:
            self._log(tr("names.log.name_empty"))
            return
        self._log(tr("names.log.checking").format(name=name))
        run_internal("name_check", ["--name", name])
