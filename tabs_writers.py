"""Вкладка «Писателям»: инструменты для работы с большим текстом.
05.11: выделена из «Чистки» (АНТИРЕШИМОСТЬ), «Хранилища» (штампы,
статистика, стилистика) и «Имён» (Ё/Е-аудит), чтобы разгрузить основные
вкладки и собрать писательский цикл в одном месте.

Здесь живёт редакторский цикл рукописи: стиль (АНТИРЕШИМОСТЬ) →
штампы и канцелярит → повторы и длинные предложения → объём и паразиты →
вычитка ё/е. Ключи конфига полей не менялись (ar_input, pc_input,
style_input, stats_input, yo_input) — история путей и галочки
переносятся вместе с инструментами."""
import customtkinter as ctk

from gui_config import CFG
from core.i18n import tr
from widgets_ctk import (PathField, CheckField, HelpBox, Section,
                         ActionButton, button_row, EntryField, FONT_SMALL)


class WritersTab(ctk.CTkFrame):
    LABEL = "Писателям"

    def _build(self, parent):
        HelpBox(parent, text=tr("writers.help"))

        # --- 1. АНТИРЕШИМОСТЬ (05.11: переехала из «Чистки») ---
        s1 = Section(parent,
                     tr("writers.section.ar"),
                     subtitle=tr("writers.fmt.txt_first"))
        self.f_ar = PathField(s1.inner, tr("writers.path.both"), "ar_input", CFG,
                              file_mode="both",
                              tooltip=tr("writers.tip.file_or_folder"))
        self.c_ar_fix = CheckField(s1.inner, tr("writers.c.ar_clean"),
                                   "ar_clean", CFG, default=False,
                                   tooltip=tr("writers.tip.ar_clean"))
        self.c_ar_fix.pack(anchor="w")
        ctk.CTkLabel(s1.inner, justify="left", anchor="w", font=FONT_SMALL,
                     wraplength=500, text=tr("writers.hint.ar")
        ).pack(anchor="w", pady=(0, 2))
        row1 = button_row(s1.inner)
        b_ar = ActionButton(
            row1, tr("writers.b.ar"), self._run_ar,
            kind="safe", width=235,
            tooltip=tr("writers.tip.ar"))
        b_ar.pack(side="left")
        b_ar.link_danger(self.c_ar_fix.var)

        # --- 2. штампы ИИ-текста и канцелярит (переехали из «Хранилища») ---
        s2 = Section(parent, tr("writers.section.pc"),
                     subtitle=tr("writers.fmt.word"))
        self.f_pc = PathField(s2.inner, tr("writers.path.both"), "pc_input", CFG,
                              file_mode="both",
                              tooltip=tr("writers.tip.pc_input"))
        self.f_pc_custom = EntryField(s2.inner, tr("writers.e.custom"), "pc_custom", CFG,
                                      placeholder=tr("writers.ph.optional"),
                                      tooltip=tr("writers.tip.custom"))
        self.f_pc_phrase = EntryField(s2.inner, tr("writers.e.phrase"), "pc_phrase", CFG,
                                      placeholder=tr("writers.ph.optional"),
                                      tooltip=tr("writers.tip.phrase"))
        self.c_pc_add = CheckField(s2.inner, tr("writers.c.pc_add"), "pc_add", CFG,
                                   default=False,
                                   tooltip=tr("writers.tip.pc_add"))
        self.c_pc_add.pack(anchor="w")
        btns_pc = button_row(s2.inner, pady=(6, 0))
        ActionButton(btns_pc, tr("writers.b.pc_find"), self._run_phrase_check,
                     kind="safe", width=160,
                     tooltip=tr("writers.tip.pc_find")
                     ).pack(side="left", padx=(0, 8))
        self.c_pc_dry = CheckField(btns_pc, tr("writers.c.dry"), "pc_dry", CFG,
                                   default=True,
                                   tooltip=tr("writers.tip.pc_dry"))
        self.c_pc_dry.pack(side="left", padx=(0, 12))
        b_pc_clean = ActionButton(
            btns_pc, tr("writers.b.pc_clean"), self._run_phrase_clean,
            kind="primary", width=190,
            tooltip=tr("writers.tip.pc_clean"))
        b_pc_clean.pack(side="left", padx=(0, 8))
        b_pc_clean.link_danger(self.c_pc_dry.var, invert=True)
        # 08.11: ряд делился надвое — при масштабе 1.25 не влезал в 900px
        btns_pc2 = button_row(s2.inner, pady=(4, 0))
        self.c_pc_review = CheckField(btns_pc2, tr("writers.c.review"),
                                      "pc_review", CFG, default=False,
                                      tooltip=tr("writers.tip.review"))
        self.c_pc_review.pack(side="left")

        # --- 3. стилистика (переехала из «Хранилища») ---
        s3 = Section(parent, tr("writers.section.style"),
                     subtitle=tr("writers.fmt.word"))
        self.f_style = PathField(s3.inner, tr("writers.path.both"), "style_input", CFG,
                                 file_mode="both",
                                 tooltip=tr("writers.tip.style_input"))
        self.f_style_reg = EntryField(s3.inner, tr("writers.e.registry"),
                                      "style_registry", CFG,
                                      placeholder=tr("writers.ph.optional"),
                                      tooltip=tr("writers.tip.registry"))
        r3 = ctk.CTkFrame(s3.inner, fg_color="transparent")
        r3.pack(fill="x", pady=2)
        self.e_style_window = EntryField(r3, tr("writers.e.window"),
                                         "style_window", CFG, placeholder="5",
                                         width_label=150,
                                         tooltip=tr("writers.tip.window"))
        self.e_style_window.pack(side="left", padx=(0, 12))
        self.e_style_long = EntryField(r3, tr("writers.e.long"),
                                       "style_long", CFG, placeholder="25",
                                       width_label=190,
                                       tooltip=tr("writers.tip.long"))
        self.e_style_long.pack(side="left", padx=0)
        row3 = button_row(s3.inner)
        ActionButton(row3, tr("writers.b.style"), self._run_style,
                     kind="safe", width=260,
                     tooltip=tr("writers.tip.style")
                     ).pack(side="left")

        # --- 4. статистика текста (переехала из «Хранилища») ---
        s4 = Section(parent, tr("writers.section.stats"),
                     subtitle=tr("writers.fmt.word"))
        self.f_stats = PathField(s4.inner, tr("writers.path.both"), "stats_input", CFG,
                                 file_mode="both",
                                 tooltip=tr("writers.tip.stats_input"))
        self.c_stats_csv = CheckField(s4.inner, tr("writers.c.csv"),
                                      "stats_csv", CFG, default=False,
                                      tooltip=tr("writers.tip.csv"))
        self.c_stats_csv.pack(anchor="w")
        self.c_stats_history = CheckField(
            s4.inner, tr("writers.c.history"),
            "stats_history", CFG, default=False,
            tooltip=tr("writers.tip.history"))
        self.c_stats_history.pack(anchor="w")
        row4 = button_row(s4.inner)
        ActionButton(row4, tr("writers.b.stats"), self._run_stats,
                     kind="safe", width=235,
                     tooltip=tr("writers.tip.stats")
                     ).pack(side="left")
        # 30.11: чистка слов-паразитов (parasite_clean) — словарь
        # tools/parasites.yaml, движок замен штампов, отчёт по умолчанию
        row4b = button_row(s4.inner, pady=(4, 0))
        self.c_par_dry = CheckField(row4b, tr("writers.c.dry"),
                                    "par_dry", CFG, default=True,
                                    tooltip=tr("writers.tip.par_dry"))
        self.c_par_dry.pack(side="left", padx=(0, 12))
        ActionButton(row4b, tr("writers.b.par"), self._run_parasites,
                     kind="primary", width=200,
                     tooltip=tr("writers.tip.par")
                     ).pack(side="left")

        # --- 5. ё/е-аудит (переехал из «Имён персонажей») ---
        s5 = Section(parent, tr("writers.section.yo"),
                     subtitle=tr("writers.fmt.txt_first"))
        self.f_yo_input = PathField(s5.inner, tr("writers.path.texts"), "yo_input",
                                    CFG, file_mode="both",
                                    tooltip=tr("writers.tip.yo_input"))
        self.f_yo_reg = PathField(s5.inner, tr("writers.path.registry"), "yo_registry", CFG,
                                  file_mode="file",
                                  tooltip=tr("writers.tip.yo_reg"))
        row5 = button_row(s5.inner)
        # 07.11: submenu=True — синяя кнопка со стрелкой «▸»: открывает
        # витрину со списком вхождений, а не запускает операцию в журнал
        ActionButton(row5, tr("writers.b.yo"), self._run_yo,
                     submenu=True, width=235,
                     tooltip=tr("writers.tip.yo")
                     ).pack(side="left")

        # --- 6. типографика (07.11: переехала из «Чистки», добавлена вычитка) ---
        s_typo = Section(parent, tr("writers.section.typo"),
                         subtitle=tr("writers.fmt.word"))
        self.f_typo = PathField(s_typo.inner, tr("writers.path.both"), "typo_input", CFG,
                                file_mode="both",
                                tooltip=tr("writers.tip.file_or_folder"))
        r_typo = ctk.CTkFrame(s_typo.inner, fg_color="transparent")
        r_typo.pack(fill="x", pady=4)
        self.c_typo_fix = CheckField(r_typo, tr("writers.c.apply"), "typo_fix", CFG,
                                     default=False,
                                     tooltip=tr("writers.tip.apply"))
        self.c_typo_fix.pack(side="left", padx=(0, 16))
        self.c_typo_nbsp = CheckField(r_typo, tr("writers.c.nbsp"), "typo_nbsp", CFG,
                                      default=False,
                                      tooltip=tr("writers.tip.nbsp"))
        self.c_typo_nbsp.pack(side="left", padx=16)
        ctk.CTkLabel(s_typo.inner, justify="left", anchor="w", font=FONT_SMALL,
                        wraplength=500, text=tr("writers.hint.typo")
        ).pack(anchor="w", pady=(0, 2))
        row_typo = button_row(s_typo.inner)
        b_typo_check = ActionButton(
            row_typo, tr("writers.b.typo_check"), self._run_typo_check,
            kind="safe", width=225,
            tooltip=tr("writers.tip.typo_check"))
        b_typo_check.pack(side="left", padx=(0, 8))
        b_typo = ActionButton(
            row_typo, tr("writers.b.typo"), self._run_typo,
            kind="safe", width=235,
            tooltip=tr("writers.tip.typo"))
        b_typo.pack(side="left")
        b_typo.link_danger(self.c_typo_fix.var)

        # --- 7. экспорт в Word (06.11: BACKLOG №4 добрался до GUI) ---
        s6 = Section(parent, tr("writers.section.export"),
                     subtitle=tr("writers.fmt.md2docx"))
        self.f_export_in = PathField(s6.inner, tr("writers.path.from"), "export_input", CFG,
                                     file_mode="both",
                                     tooltip=tr("writers.tip.export_in"))
        self.f_export_out = PathField(s6.inner, tr("writers.path.to"), "export_output", CFG,
                                      file_mode="both",
                                      tooltip=tr("writers.tip.export_out"))
        self.c_export_force = CheckField(
            s6.inner, tr("writers.c.force"), "export_force",
            CFG, default=False,
            tooltip=tr("writers.tip.force"))
        self.c_export_force.pack(anchor="w")
        row6 = button_row(s6.inner)
        ActionButton(row6, tr("writers.b.export"), self._run_export,
                     kind="primary", width=180,
                     tooltip=tr("writers.tip.export")).pack(side="left")

        # --- 8. эхо-фразы (06.11: BACKLOG №6 добрался до GUI) ---
        s7 = Section(parent, tr("writers.section.echo"),
                     subtitle=tr("writers.fmt.word"))
        self.f_echo = PathField(s7.inner, tr("writers.path.chapters"), "echo_input", CFG,
                                file_mode="both",
                                tooltip=tr("writers.tip.echo_input"))
        # 06.11: параметры поиска были только в CLI — теперь и здесь,
        # значения запоминаются между запусками
        r7p = ctk.CTkFrame(s7.inner, fg_color="transparent")
        r7p.pack(fill="x", pady=2)
        self.e_echo_n = EntryField(r7p, tr("writers.e.n"), "echo_n", CFG,
                                   placeholder="3", width_label=110,
                                   tooltip=tr("writers.tip.n"))
        self.e_echo_n.pack(side="left", padx=(0, 12))
        self.e_echo_n.entry.configure(width=64)
        self.e_echo_min = EntryField(r7p, tr("writers.e.min"), "echo_min_files", CFG,
                                     placeholder="2", width_label=80,
                                     tooltip=tr("writers.tip.min"))
        self.e_echo_min.pack(side="left", padx=(0, 12))
        self.e_echo_min.entry.configure(width=64)
        self.e_echo_top = EntryField(r7p, tr("writers.e.top"), "echo_top", CFG,
                                     placeholder="25", width_label=52,
                                     tooltip=tr("writers.tip.top"))
        self.e_echo_top.pack(side="left")
        self.e_echo_top.entry.configure(width=64)
        row7 = button_row(s7.inner)
        ActionButton(row7, tr("writers.b.echo"), self._run_echo,
                     kind="safe", width=200,
                     tooltip=tr("writers.tip.echo")
                     ).pack(side="left")

        # --- 9. пассивный залог (04.12: заход №1 ROADMAP, движок
        # core/passive.py) — подсветка кандидатов, не ошибка ---
        s8 = Section(parent, tr("writers.section.passive"),
                     subtitle=tr("writers.fmt.word"))
        self.f_passive = PathField(s8.inner, tr("writers.path.both"),
                                   "passive_input", CFG, file_mode="both",
                                   tooltip=tr("writers.tip.passive"))
        ctk.CTkLabel(s8.inner, justify="left", anchor="w", font=FONT_SMALL,
                     wraplength=500, text=tr("writers.hint.passive")
        ).pack(anchor="w", pady=(0, 2))
        row8 = button_row(s8.inner)
        ActionButton(row8, tr("writers.b.passive"), self._run_passive,
                     kind="safe", width=200,
                     tooltip=tr("writers.tip.passive")
                     ).pack(side="left")

    def _run_passive(self):
        # 04.12: кандидаты пассивного залога (заход №1 ROADMAP); язык
        # текстов движок берёт сам — ось text_lang из настроек
        from gui_ctk import run_cmd, tool_cmd
        p = self.f_passive.get()
        if not p:
            self._log(tr("writers.log.path"))
            return
        self._log(tr("writers.log.passive_run").format(p=p))
        # путь — позиционно: main() у core/passive.py с positional path,
        # как у find_cjk (контракт CLI-ветки textools.py тот же)
        run_cmd(tool_cmd("passive", p))

    def _run_typo(self):
        # 07.11: типографика переехала из «Чистки» (ключи конфига не менялись,
        # история путей переносится), добавлен режим вычитки
        from gui_ctk import run_internal
        p = self.f_typo.get()
        if not p:
            self._log(tr("writers.log.path"))
            return
        args = ["--input", p]
        if self.c_typo_fix.get():
            args.append("--fix")
        if self.c_typo_nbsp.get():
            args.append("--nbsp")
        run_internal("typography", args)

    def _run_typo_check(self):
        # 07.11: вычитка — список проблем с адресами, файлы не правятся
        from gui_ctk import run_internal
        p = self.f_typo.get()
        if not p:
            self._log(tr("writers.log.path"))
            return
        self._log(tr("writers.log.proof"))
        run_internal("typography", ["--input", p, "--check"])

    def _run_export(self):
        # 06.11: экспорт главы .md → .docx (движок BACKLOG №4, до этого
        # был только в CLI)
        from gui_ctk import run_internal
        src = self.f_export_in.get()
        dst = self.f_export_out.get()
        if not src or not dst:
            self._log(tr("writers.log.export_paths"))
            return
        args = ["--input", src, "--out", dst]
        if self.c_export_force.get():
            args.append("--force")
        self._log(tr("writers.log.export").format(src=src, dst=dst))
        run_internal("export_docx", args)

    def _run_echo(self):
        # 06.11: параметры поиска вынесены в карточку (echo_n,
        # echo_min_files, echo_top) — раньше только в командной строке
        from gui_ctk import run_internal
        if not self.f_echo.get():
            self._log(tr("writers.log.echo_path"))
            return
        args = ["--input", self.f_echo.get()]
        for field, flag, label in (
                (self.e_echo_n, "--n", tr("writers.lbl.n")),
                (self.e_echo_min, "--min-files", tr("writers.lbl.min")),
                (self.e_echo_top, "--top", tr("writers.lbl.top"))):
            v = field.get().strip()
            if v and not v.isdigit():
                self._log(tr("writers.log.echo_int").format(label=label),
                          "warn")
                return
            if v:
                args += [flag, v]
        self._log(tr("writers.log.echo_run"))
        run_internal("echo_finder", args)

    def _log(self, msg, tag=None):
        from gui_ctk import _app
        _app.log_line(msg, tag)

    def _run_ar(self):
        from gui_ctk import run_internal
        p = self.f_ar.get()
        if not p:
            self._log(tr("writers.log.path"))
            return
        args = ["--input", p]
        if self.c_ar_fix.get():
            args.append("--clean")
        run_internal("antiresolve", args)

    def _run_phrase_check(self):
        # 22.09: phrase_check — штампы ИИ-текста и канцелярит
        from gui_ctk import run_cmd
        p = self.f_pc.get()
        if not p:
            self._log(tr("writers.log.pc_path"))
            return
        phrase = self.f_pc_phrase.get()
        custom = self.f_pc_custom.get()
        # 22.09: «запомнить» — добавляем фразу в постоянный словарь.
        # 24.10: делаем это до поиска и в главном потоке: лог не пишется
        # из чужого потока (Tk так нельзя).
        # 04.11: запись словаря идёт прямо в процессе — раньше запускался
        # отдельный процесс с таймаутом 30 с, и всё это время окно
        # не отвечало.
        if phrase and self.c_pc_add.get():
            import io
            from contextlib import redirect_stdout
            from tools import phrase_check
            buf = io.StringIO()
            try:
                with redirect_stdout(buf):
                    phrase_check.add_phrase(phrase)
                self._log(buf.getvalue()
                          or tr("writers.log.phrase_saved"))
            except Exception as e:
                self._log(tr("writers.log.remember_fail").format(e=e),
                          "warn")
        from gui_ctk import tool_cmd
        cmd = tool_cmd("phrase_check", "--input", p)
        if custom:
            cmd += ["--custom", custom]
        if phrase:
            cmd += ["--phrase", phrase]
        # 22.09: сразу пишем в лог, что поиск запущен (скан с docx идёт долго,
        # без строки пользователь не понимает, работает кнопка или нет)
        self._log(tr("writers.log.pc_run").format(p=p))
        run_cmd(cmd)

    def _run_phrase_clean(self):
        # 22.09: чистка штампов по словарю замен (dry-run по умолчанию)
        # 01.10: «Выборочно (витрина)» — сначала обзор вхождений в диалоге
        from gui_ctk import run_cmd, _app
        p = self.f_pc.get()
        if not p:
            _app.log_line(tr("writers.log.pc_clean_path"))
            return
        if self.c_pc_review.get():
            self._run_review(p)
            return
        dry = self.c_pc_dry.get()
        from gui_ctk import tool_cmd
        cmd = tool_cmd("phrase_check", "--input", p, "--clean")
        if dry:
            cmd += ["--dry-run"]
        else:
            cmd += ["--yes"]
        _app.log_line(tr("writers.log.progress").format(
            what=tr("writers.log.plan") if dry
            else tr("writers.log.cleaning"), p=p))
        run_cmd(cmd)

    def _run_style(self):
        # 03.10: стилистический отчёт — повторы рядом + длинные предложения
        from gui_ctk import run_internal
        p = self.f_style.get()
        if not p:
            self._log(tr("writers.log.path"))
            return
        win = self.e_style_window.get()
        long = self.e_style_long.get()
        if win and not win.isdigit():
            self._log(tr("writers.log.win_int"), "warn")
            return
        if long and not long.isdigit():
            self._log(tr("writers.log.long_int"), "warn")
            return
        args = ["--input", p]
        reg = self.f_style_reg.get()
        if reg:
            args += ["--registry", reg]
        if win:
            args += ["--window", win]
        if long:
            args += ["--long", long]
        run_internal("style_report", args)

    def _run_stats(self):
        from gui_ctk import run_internal
        # 18.11: --history читает дневник, тексты не сканируются —
        # как в CLI, папка не обязательна
        if self.c_stats_history.get():
            self._log(tr("writers.log.history"))
            run_internal("text_stats", ["--history"])
            return
        if not self.f_stats.get():
            self._log(tr("writers.log.path"))
            return
        args = ["--input", self.f_stats.get()]
        # 03.10: CSV-дневник объёма (reports/stats_log.csv)
        if self.c_stats_csv.get():
            args.append("--csv")
        run_internal("text_stats", args)

    def _run_parasites(self):
        # 30.11: отчёт/чистка слов-паразитов (parasite_clean); словарь
        # tools/parasites.yaml, сухой отчёт по умолчанию, чистка с .bak
        from gui_ctk import run_cmd, _app, tool_cmd
        p = self.f_stats.get()
        if not p:
            _app.log_line(tr("writers.log.par_path"))
            return
        if self.c_par_dry.get():
            cmd = tool_cmd("parasite_clean", "--input", p)
            _app.log_line(tr("writers.log.par_report").format(p=p))
        else:
            cmd = tool_cmd("parasite_clean", "--input", p, "--clean",
                           "--yes")
            _app.log_line(tr("writers.log.par_clean").format(p=p))
        run_cmd(cmd)

    def _run_review(self, path):
        # 01.10: витрина — subprocess собирает вхождения, диалог даёт выбрать.
        # Поток кладёт результат в очередь, главный поток опрашивает через
        # after() (звать after из чужого потока нельзя: main thread is not
        # in main loop). 24.10: задача идёт через общий «занято», «Стоп»
        # умеет завершить процесс.
        import os
        import queue as _queue
        import subprocess
        import threading
        from gui_ctk import _app as app, CREATE_FLAGS

        if not app.begin_background(tr("writers.bg.review")):
            return
        from gui_ctk import tool_cmd
        q = _queue.Queue()

        def _worker():
            # 20.10: любой сбой (таймаут, нет интерпретатора) кладёт в
            # очередь маркер — раньше полл после ошибки крутился вечно
            proc = None
            # 04.11: таймаут витрины — настройка review_timeout_min (1–60)
            from gui_ctk import _cfg_int
            timeout_s = _cfg_int("review_timeout_min", 10, 1, 60) * 60
            try:
                proc = subprocess.Popen(
                    tool_cmd("phrase_check", "--input", path, "--review"),
                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                    text=True, encoding="utf-8", errors="replace",
                    # 06.12: ребёнок должен ПИСАТЬ utf-8 (читаем мы его
                    # utf-8'ом) — на Windows без PYTHONIOENCODING он
                    # пишет cp1251, диалог показывает кракозябры
                    env={**os.environ, "PYTHONIOENCODING": "utf-8"},
                    creationflags=CREATE_FLAGS)
                app._bg_proc = proc
                # 04.11: «Стоп» мог сработать между запуском и присвоением —
                # теперь такой процесс всё равно будет остановлен
                if not app._bg_active:
                    proc.terminate()
                out, _ = proc.communicate(timeout=timeout_s)
            except subprocess.TimeoutExpired:
                try:
                    proc.kill()
                    # 04.11: дожидаемся — иначе незакрытые пайпы и
                    # дескриптор процесса до сборщика мусора
                    proc.wait(timeout=5)
                except Exception:
                    pass
                q.put(("err", tr("writers.log.review_timeout").format(
                    m=timeout_s // 60)))
                return
            except Exception as e:
                q.put(("err", tr("writers.log.review_fail").format(e=e)))
                return
            finally:
                app._bg_proc = None
            hits = []
            for line in (out or "").splitlines():
                if line.startswith("REVIEW\t"):
                    parts = line.split("\t", 5)
                    if len(parts) == 6:
                        hits.append((parts[1], parts[2], parts[3],
                                     parts[4], parts[5]))
            q.put(("ok", hits))

        def _check():
            from gui_ctk import _app as app2
            try:
                kind, payload = q.get_nowait()
            except _queue.Empty:
                app2.after(150, _check)
                return
            try:
                from gui_ctk import STOP_FILE
                if STOP_FILE.exists():
                    self._log(tr("writers.log.review_stopped"), "warn")
                    return
                if kind == "err":
                    self._log(payload, "err")
                    return
                self._open_review(payload)
            finally:
                app2.finish_background()

        try:
            threading.Thread(target=_worker, daemon=True).start()
        except Exception as e:
            self._log(tr("writers.log.review_fail").format(e=e), "err")
            app.finish_background()
            return
        app.after(150, _check)
        self._log(tr("writers.log.review_run"))

    def _open_review(self, hits):
        from gui_ctk import _app
        if not hits:
            _app.log_line(tr("writers.log.review_empty"), "ok")
            return
        _app.log_line(tr("writers.log.review_count").format(n=len(hits)))

        def _apply(pairs):
            from tools import phrase_check
            out = []
            for msg in phrase_check.clean_selection(pairs):
                out.append((msg + "\n",
                            "ok" if msg.startswith("[ОЧИЩЕН]") else None))
            return out

        import review_dialog
        review_dialog.show(_app, hits, _apply)

    def _run_yo(self):
        # 20.10: ё/е-аудит — спорные места с ё и е в отдельной витрине
        import io
        import queue as _queue
        import sys
        import threading
        from gui_ctk import _app

        p = self.f_yo_input.get()
        if not p:
            self._log(tr("writers.log.yo_path"))
            return
        if not _app.begin_background(tr("writers.bg.yo")):
            return
        reg = self.f_yo_reg.get() or None
        q = _queue.Queue()

        def _worker():
            # 04.11: подмена stdout живёт только до конца задачи —
            # раньше брошенный StringIO оставался до конца процесса
            _stdout_keep = sys.stdout
            if _stdout_keep is None:
                sys.stdout = io.StringIO()  # pythonw: print движков в никуда
            try:
                from tools import yo_audit
                dictionary = yo_audit.load_dict()
                name_p = []
                if reg:
                    from core import name_registry as nr
                    name_p = yo_audit.name_pairs(nr.load_registry(reg))
                targets = yo_audit.yowords_all(dictionary, name_p)
                hits = []
                stats = {"ё_всего": 0}
                stopped = False
                for f in yo_audit.iter_text_files(p):
                    if yo_audit.stop_requested():
                        stopped = True
                        break
                    hits.extend(yo_audit.scan(f, targets, stats))
                if stopped:
                    q.put(("stopped", None, None))
                    return
                # 05.11: docx-находки больше не вырезаются — правка docx
                # реализована в yo_audit.clean_selection (пословно по всем
                # отмеченным формам документа); фильтр оставлял Word-главы
                # невидимыми для витрины
                q.put(("ok", hits, targets))
            except Exception as e:
                q.put(("err", tr("writers.log.yo_fail").format(e=e), None))
            finally:
                sys.stdout = _stdout_keep

        def _check():
            from gui_ctk import _app as app
            try:
                kind, payload, targets = q.get_nowait()
            except _queue.Empty:
                app.after(150, _check)
                return
            try:
                if kind == "stopped":
                    self._log(tr("writers.log.yo_stopped"), "warn")
                    return
                if kind == "err":
                    self._log(payload + "\n", "err")
                    return
                self._open_yo(payload, targets)
            finally:
                app.finish_background()

        try:
            threading.Thread(target=_worker, daemon=True).start()
        except Exception as e:
            self._log(tr("writers.log.yo_start_fail").format(e=e), "err")
            _app.finish_background()
            return
        _app.after(150, _check)
        self._log(tr("writers.log.yo_run"))

    def _open_yo(self, hits, _targets):
        from gui_ctk import _app
        if not hits:
            _app.log_line(tr("writers.log.yo_empty"), "ok")
            return
        _app.log_line(tr("writers.log.yo_count").format(n=len(hits)))

        # написание как в тексте -> правильная форма (для кнопки применить)
        wrong_to_right = {}
        for w, r, _fs, _ln, _frag in hits:
            wrong_to_right.setdefault(w.lower(), r)

        def _apply(pairs):
            from tools import yo_audit
            # 04.11: витрина передаёт (слово, файл, строка) — правятся
            # только отмеченные вхождения, а не все в файле
            by_file = {}
            for w, fs, ln in pairs:
                by_file.setdefault(fs, []).append(
                    (w, wrong_to_right.get(w.lower(), ""), ln))
            out = []
            for msg in yo_audit.clean_selection(by_file):
                out.append((msg + "\n",
                            "ok" if msg.startswith("[Ё]") else None))
            return out

        import review_dialog
        review_dialog.show(_app, hits, _apply)
