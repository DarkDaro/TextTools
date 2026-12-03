"""Вкладка «Хранилище»: orphan-finder, broken-links, merge-finder, integrity,
obsidian-check и поиск иероглифов (find_cjk).
18.09: переделана на CustomTkinter (widgets_ctk).
05.11: штампы, статистика и стилистика переехали во вкладку «Писателям»
(tabs_writers) — вкладка стала чисто «хранилищной»."""
from pathlib import Path

import customtkinter as ctk

from gui_config import CFG
from core.i18n import tr
from widgets_ctk import (PathField, CheckField, HelpBox, Section,
                         ActionButton, button_row)

HERE = Path(__file__).resolve().parent


class VaultTab(ctk.CTkFrame):
    LABEL = "Хранилище"

    def _build(self, parent):
        HelpBox(parent, text=tr("vault.help"))

        s = Section(parent, tr("vault.section.vault"),
                    subtitle=tr("vault.fmt.md"))
        self.f_vault = PathField(s.inner, tr("vault.path.folder"),
                                 "vault_input", CFG,
                                 file_mode="both",
                                 tooltip=tr("vault.tip.vault"))

        btns = button_row(s.inner, pady=(6, 0))
        ActionButton(btns, "Orphans", self._run_orphans,
                     kind="safe", width=130,
                     tooltip=tr("vault.tip.orphans")
                     ).pack(side="left", padx=(0, 8))
        ActionButton(btns, tr("vault.b.broken"), self._run_broken,
                     kind="safe", width=145,
                     tooltip=tr("vault.tip.broken")
                     ).pack(side="left", padx=(0, 8))
        ActionButton(btns, tr("vault.b.merge"), self._run_merge,
                     kind="safe", width=140,
                     tooltip=tr("vault.tip.merge")
                     ).pack(side="left", padx=(0, 8))
        ActionButton(btns, tr("vault.b.integrity"), self._run_integrity,
                     kind="safe", width=145,
                     tooltip=tr("vault.tip.integrity")
                     ).pack(side="left")

        # 04.11: профиль «проверить всё»; 05.11 — уже шесть проверок:
        # добавлены штампы ИИ и АНТИРЕШИМОСТЬ в скан-режиме
        row_all = button_row(s.inner)
        ActionButton(row_all, tr("vault.b.all"), self._run_fullcheck,
                     kind="safe", width=235,
                     tooltip=tr("vault.tip.all")).pack(side="left")

        self.c_report = CheckField(s.inner, tr("vault.c.save_report"),
                                   "vault_save_report", CFG,
                                   tooltip=tr("vault.tip.save_report"))
        self.c_report.pack(anchor="w", pady=(0, 4))

        # --- 24.10: валидатор метафайлов Obsidian ---
        s_obs = Section(parent, tr("vault.section.obs"),
                        subtitle=tr("vault.fmt.obs"))
        self.f_obs = PathField(s_obs.inner, tr("vault.path.folder"), "obs_input", CFG,
                               file_mode="both",
                               tooltip=tr("vault.tip.obs_path"))
        r_obs = ctk.CTkFrame(s_obs.inner, fg_color="transparent")
        r_obs.pack(fill="x", pady=4)
        self.c_obs_fix = CheckField(r_obs, tr("vault.c.obs_fix"),
                                    "obs_fix", CFG, default=False,
                                    tooltip=tr("vault.tip.obs_fix"))
        self.c_obs_fix.pack(side="left", padx=(0, 16))
        self.c_obs_report = CheckField(r_obs, tr("vault.c.save_report"),
                                       "obs_report", CFG, default=False,
                                       tooltip=tr("vault.tip.obs_report"))
        self.c_obs_report.pack(side="left", padx=16)
        row_obs = button_row(s_obs.inner)
        b_obs = ActionButton(row_obs, tr("vault.b.obs"), self._run_obsidian,
                             kind="safe", width=185,
                             tooltip=tr("vault.tip.obs"))
        b_obs.pack(side="left")
        b_obs.link_danger(self.c_obs_fix.var)

        # --- 24.10: поиск иероглифов и порчи кодировки (find_cjk) ---
        s_cjk = Section(parent, tr("vault.section.cjk"),
                        subtitle=tr("vault.fmt.word"))
        self.f_cjk = PathField(s_cjk.inner, tr("vault.path.both"), "cjk_input", CFG,
                               file_mode="both",
                               tooltip=tr("vault.tip.cjk_path"))
        self.c_cjk_json = CheckField(s_cjk.inner,
                                     tr("vault.c.json"),
                                     "cjk_json", CFG, default=False,
                                     tooltip=tr("vault.tip.json"))
        self.c_cjk_json.pack(anchor="w")
        row_cjk = button_row(s_cjk.inner)
        ActionButton(row_cjk, tr("vault.b.cjk"), self._run_cjk,
                     kind="safe", width=185,
                     tooltip=tr("vault.tip.cjk")
                     ).pack(side="left")

        # 05.11: штампы, статистика и стилистика переехали во вкладку
        # «Писателям» (tabs_writers)

    def _run(self, modname):
        from gui_ctk import run_internal, _app
        path = self.f_vault.get()
        if not path:
            _app.log_line(tr("vault.log.vault"))
            return
        args = ["--input", path]
        # 18.09: vault_save_report теперь реально пишет отчёт в reports/
        if self.c_report.get():
            # 24.10: учитываем папку отчётов из настроек
            from gui_ctk import _app
            reports = _app._reports_dir()
            args += ["--out", str(reports / f"{modname}.md")]
        run_internal(modname, args)

    def _run_fullcheck(self):
        # 04.11: профиль «проверить всё» — full_check по пути f_vault
        from gui_ctk import run_internal, _app
        path = self.f_vault.get()
        if not path:
            _app.log_line(tr("vault.log.vault"))
            return
        run_internal("full_check", ["--input", path])

    def _run_orphans(self):
        self._run("orphan_finder")

    def _run_broken(self):
        self._run("broken_links")

    def _run_merge(self):
        self._run("merge_finder")

    def _run_integrity(self):
        self._run("integrity_check")

    def _run_obsidian(self):
        # 24.10: валидатор метафайлов Obsidian; --fix только по галочке
        from gui_ctk import run_internal, _app
        p = self.f_obs.get()
        if not p:
            _app.log_line(tr("vault.log.obs"))
            return
        args = ["--input", p]
        # 04.11: без --exit-zero — код 1 при ERROR теперь показывается
        # как «есть замечания», а не «Готово» (раньше статус противоречил
        # содержимому журнала)
        if self.c_obs_fix.get():
            args.append("--fix")
            # 24.10: настройка «не создавать .bak» (папки под git).
            # 04.11: значение могло прийти строкой («true» из правки
            # руками) — строгий `is True` молча игнорировал его
            from gui_ctk import _cfg_flag
            if _cfg_flag("obs_no_bak", False):
                args.append("--no-bak")
        if self.c_obs_report.get():
            reports = _app._reports_dir()
            args += ["--out", str(reports / "obsidian-check.md")]
        run_internal("obsidian_check", args)

    def _run_cjk(self):
        # 21.11: find_cjk живёт в core/, запуск отдельным процессом
        from gui_ctk import run_cmd, _app
        p = self.f_cjk.get()
        if not p:
            _app.log_line(tr("vault.log.cjk"))
            return
        # 25.10: код 1 у find_cjk — находки. GUI показывает статус
        # «есть замечания», поэтому --exit-zero здесь не нужен.
        # 26.10: tool_cmd покрывает exe (self-run) и обычный запуск
        from gui_ctk import tool_cmd
        cmd = tool_cmd("find_cjk", p)
        ext = str(CFG.get("cjk_ext", "") or "").strip()
        if ext:
            cmd += ["--ext", ext]
        if self.c_cjk_json.get():
            reports = _app._reports_dir()
            cmd += ["--json", str(reports / "cjk_report.json")]
        run_cmd(cmd)
