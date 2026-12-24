"""Вкладка «Помодоро»: трекер времени писателя по технике Pomodoro.

18.11: таймер 25/5/15 с помидорами
и счётчиками дня. Логика фаз живёт в core/pomodoro.py (чистая машина
состояний, покрыта тестами test/test_pomodoro.py); вкладка только
рисует состояние движка и кормит его тиками по настенным часам
(after-цикл раз в полсекунды, движок получает целые секунды —
подвисание окна не собьёт отсчёт).

Длительности, серия и автостарт задаются на вкладке «Настройки»
(раздел «Помодоро», те же ключи конфига): правки едут сюда мгновенно
(трейс полей «Настроек») и, как страховка, перечитываются на каждом
такте цикла. Пустые и нечисловые значения дают классику — так же их
решает и перезапуск программы.

Почему нет CLI-версии: интерактивный таймер — живой интерфейс
(обратный отсчёт на экране, пауза, подсказка в конце фазы); строка
с обоснованием есть в docs/CLI_GUI_MAP.md. Движок при этом общий —
если CLI-режим понадобится, он переиспользует тот же класс.

Статистика дня: ключ pomo.stats в gui_config.json
({"day": "YYYY-MM-DD", "work_done": N, "work_seconds": M}) —
на новую дату счётчики откатываются в ноль (ensure_day)."""
import time
import customtkinter as ctk

from gui_config import CFG
from core.i18n import tr
from widgets_ctk import (HelpBox, Section, ActionButton, button_row,
                         FONT, FONT_SECTION, MONO_FAMILY)
from core.pomodoro import (PHASE_TITLES, WORK, DEFAULTS, PomodoroEngine,
                           clamp_min, clamp_rounds, ensure_day, fmt_mmss,
                           session_report_lines)

# цвета фаз: пара (светлая, тёмная) — CTk сам выбирает по теме.
# Работа — фирменный фиолетовый акцент, перерывы — спокойный зелёный.
COLOR_WORK = ("#5b21b6", "#c4b5fd")
COLOR_BREAK = ("#15803d", "#4ade80")


def _today():
    return time.strftime("%Y-%m-%d")


def _cfg_bool(key, default):
    """Булев ключ конфига: в JSON может оказаться строка «false»."""
    v = CFG.get(key, default)
    if isinstance(v, str):
        v = v.strip().lower() not in ("", "false", "0", "no")
    return bool(v)


def _fmt_total(seconds):
    """Чистое время работы по-человечески: до часа «N мин», дальше
    «H ч M мин». Подписи — по языку интерфейса (журнальные строки
    вкладки доезжают своим заходом)."""
    m = max(0, int(seconds)) // 60
    if m < 60:
        return tr("pomo.fmt.min").format(m=m)
    return tr("pomo.fmt.hmin").format(h=m // 60, m=m % 60)


def _phase_title(phase):
    """Заголовок фазы по языку интерфейса. Журнал движка и CLI-отчёт
    держат русские PHASE_TITLES — граница «движок общий» (LOC_PLAN)."""
    return tr("pomo.phase." + phase)


class PomodoroTab(ctk.CTkFrame):
    LABEL = "Помодоро"

    def _build(self, parent):
        HelpBox(parent, key="pomodoro", text=tr("pomo.help"))

        # --- движок и дневные счётчики ---
        self.engine = PomodoroEngine(
            work_min=CFG.get("pomo.work_min", 25),
            short_min=CFG.get("pomo.short_min", 5),
            long_min=CFG.get("pomo.long_min", 15),
            rounds=CFG.get("pomo.rounds", 4),
            auto_break=_cfg_bool("pomo.auto_break", True),
            auto_work=_cfg_bool("pomo.auto_work", False))
        loaded = CFG.get("pomo.stats", {})
        self._stats = ensure_day(loaded, _today())
        if self._stats != loaded:
            self._save_stats()
        self._seen_done = 0          # засчитанное время на момент прошлой записи
        self._last_ts = time.monotonic()

        # --- 1. таймер ---
        s1 = Section(parent, tr("pomo.section.timer"),
                     subtitle=tr("pomo.timer.subtitle"))
        row_task = ctk.CTkFrame(s1.inner, fg_color="transparent")
        row_task.pack(fill="x", pady=(0, 2))
        ctk.CTkLabel(row_task, text=tr("pomo.task.label"),
                     font=FONT).pack(side="left")
        self.e_task = ctk.CTkEntry(
            row_task, width=280, font=FONT,
            placeholder_text=tr("pomo.task.placeholder"))
        self.e_task.pack(side="left", padx=(8, 0), fill="x", expand=True)
        self.lbl_time = ctk.CTkLabel(
            s1.inner, text=fmt_mmss(self.engine.remaining),
            font=(MONO_FAMILY, 44, "bold"), text_color=COLOR_WORK)
        self.lbl_time.pack(pady=(0, 2))
        self.lbl_phase = ctk.CTkLabel(s1.inner, text="", font=FONT_SECTION)
        self.lbl_phase.pack()
        self.lbl_series = ctk.CTkLabel(s1.inner, text="", font=FONT,
                                       text_color=("gray40", "gray60"))
        self.lbl_series.pack(pady=(0, 2))
        row1 = button_row(s1.inner)
        self.b_start = ActionButton(
            row1, tr("pomo.start"), self._on_start_pause, kind="primary",
            width=130, tooltip=tr("pomo.start.tip"))
        self.b_start.pack(side="left", pady=(8, 0))
        self.b_reset = ActionButton(
            row1, tr("pomo.reset"), self._on_reset, kind="neutral",
            width=110, tooltip=tr("pomo.reset.tip"))
        self.b_reset.pack(side="left", padx=8, pady=(8, 0))
        self.b_skip = ActionButton(
            row1, tr("pomo.skip"), self._on_skip, kind="neutral",
            width=180, tooltip=tr("pomo.skip.tip"))
        self.b_skip.pack(side="left", pady=(8, 0))
        row1b = button_row(s1.inner)
        self.b_interrupt = ActionButton(
            row1b, tr("pomo.interrupt"), self._on_interrupt,
            kind="neutral", width=150, tooltip=tr("pomo.interrupt.tip"))
        self.b_interrupt.pack(side="left", pady=(2, 0))
        self.b_report = ActionButton(
            row1b, tr("pomo.report"), self._on_report, kind="neutral",
            width=160, tooltip=tr("pomo.report.tip"))
        self.b_report.pack(side="left", padx=8, pady=(2, 0))

        # --- 2. сегодня ---
        s_today = Section(parent, tr("pomo.section.today"),
                          subtitle=tr("pomo.today.subtitle"))
        self.lbl_done = ctk.CTkLabel(s_today.inner, text="", font=FONT,
                                     anchor="w")
        self.lbl_done.pack(anchor="w")
        self.lbl_total = ctk.CTkLabel(s_today.inner, text="", font=FONT,
                                      anchor="w")
        self.lbl_total.pack(anchor="w")
        row3 = button_row(s_today.inner)
        self.b_zero = ActionButton(
            row3, tr("pomo.zero"), self._on_zero, kind="neutral",
            width=180, tooltip=tr("pomo.zero.tip"))
        self.b_zero.pack(side="left")

        self._refresh()
        # тики: полсекунды — движку уходят целые секунды по настенным
        # часам, поэтому кратковременное подвисание окна отсчёт не собьёт
        self.after(500, self._loop)

    # --- журнал и уведомления ---

    def _log(self, msg):
        try:
            from gui_ctk import _app
            _app.log_line(msg + "\n")
        except Exception:
            pass

    def _notify(self, text, level="info", beep=True):
        """Всплывающая подсказка; звук — по галочке «pomo.sound», общий
        переключатель звука проверяется внутри тоста."""
        try:
            from gui_ctk import _app
            _app.toast(text, level, beep=beep and
                       _cfg_bool("pomo.sound", True))
        except Exception:
            pass

    # --- статистика дня ---

    def _save_stats(self):
        CFG.set("pomo.stats", dict(self._stats))

    # --- синхронизация с настройками ---

    def _apply_cfg(self):
        """Длительности и автостарт — из конфига (вкладка «Настройки»,
        раздел «Помодоро»). Пустые и нечисловые значения дают
        классические 25/5/15/4 — как обещают подсказки полей и как
        при перезапуске программы. Правка применяется к следующей
        фазе; пока таймер стоит в начале фазы — сразу (движок сам
        решает, когда перезаряжать отсчёт). Вызывается из трейсов
        «Настроек» и на каждом такте цикла — дёшево и идемпотентно."""
        self.engine.set_durations(
            work_min=clamp_min(CFG.get("pomo.work_min",
                                       DEFAULTS["work_min"]),
                               DEFAULTS["work_min"]),
            short_min=clamp_min(CFG.get("pomo.short_min",
                                        DEFAULTS["short_min"]),
                                DEFAULTS["short_min"]),
            long_min=clamp_min(CFG.get("pomo.long_min",
                                       DEFAULTS["long_min"]),
                               DEFAULTS["long_min"]),
            rounds=clamp_rounds(CFG.get("pomo.rounds",
                                        DEFAULTS["rounds"]),
                                DEFAULTS["rounds"]))
        self.engine.auto_break = _cfg_bool("pomo.auto_break", True)
        self.engine.auto_work = _cfg_bool("pomo.auto_work", False)

    def _pump_day(self):
        """Новый день — счётчики в ноль (проверка на каждом тике)."""
        today = _today()
        if self._stats.get("day") != today:
            self._stats = {"day": today, "work_done": 0, "work_seconds": 0}
            self._save_stats()
            self._log(tr("pomo.log.new_day"))

    # --- цикл таймера ---

    def _loop(self):
        try:
            self._pump_day()
            self._apply_cfg()
            if self.engine.running:
                now = time.monotonic()
                whole = int(now - self._last_ts)
                if whole >= 1:
                    self._last_ts += whole
                    for ev in self.engine.tick(whole):
                        self._on_event(ev)
            else:
                self._last_ts = time.monotonic()
            self._refresh()
        except Exception:
            pass  # вкладка не должна ронять приложение
        try:
            self.after(500, self._loop)
        except Exception:
            pass  # окно закрывается

    def _on_event(self, ev):
        kind, value = ev
        if kind == "phase_end":
            self._log(f"Помодоро: «{PHASE_TITLES[value]}» завершена.")
            self._notify(tr("pomo.notify.end").format(
                title=_phase_title(value)), "ok")
        elif kind == "work_done":
            done = self.engine.done_work_seconds - self._seen_done
            self._seen_done = self.engine.done_work_seconds
            self._stats["work_done"] = int(self._stats.get("work_done", 0)) + 1
            self._stats["work_seconds"] = (int(self._stats.get(
                "work_seconds", 0)) + done)
            self._save_stats()
            self._log(f"Помодоро: помидор {value} в серии засчитан — "
                      f"сегодня {self._stats['work_done']}, "
                      f"чистое время {_fmt_total(self._stats['work_seconds'])}.")
        elif kind == "phase_start":
            title = _phase_title(value)
            secs = fmt_mmss(self.engine.state()["durations"][value])
            self._log(f"Помодоро: {PHASE_TITLES[value].lower()} {secs}.")
            self._notify(f"{title} — {secs}", "info", beep=False)

    # --- кнопки ---

    def _on_start_pause(self):
        if self.engine.running:
            self.engine.pause()
            self._log(f"Помодоро: пауза — осталось "
                      f"{fmt_mmss(self.engine.remaining)}.")
        else:
            # свежие настройки «Настроек» сразу: цикл подхватил бы их
            # за полсекунды, но старт в тот же миг — честнее применить
            self._apply_cfg()
            self.engine.set_task(self.e_task.get())
            self.engine.start()
            self._last_ts = time.monotonic()
            self._log(f"Помодоро: {PHASE_TITLES[self.engine.phase].lower()} "
                      f"{fmt_mmss(self.engine.remaining)} — вперёд.")
        self._refresh()

    def _on_reset(self):
        self.engine.reset()
        self._log(f"Помодоро: сброс — {PHASE_TITLES[self.engine.phase].lower()} "
                  f"{fmt_mmss(self.engine.remaining)}, отсчёт стоит.")
        self._refresh()

    def _on_skip(self):
        prev = self.engine.phase
        self.engine.skip()
        self._log(f"Помодоро: «{PHASE_TITLES[prev]}» пропущена — дальше "
                  f"{PHASE_TITLES[self.engine.phase].lower()} "
                  f"{fmt_mmss(self.engine.remaining)}.")
        self._refresh()

    def _on_zero(self):
        self._stats = {"day": _today(), "work_done": 0, "work_seconds": 0}
        self._save_stats()
        self._log(tr("pomo.log.zeroed"))
        self._refresh()

    def _on_interrupt(self):
        """«Отвлечение» — диалог причины (ревью 22.11); причина
        в движок: список + журнал. Пустой ввод — «без причины».
        Esc/закрытие окна (get_input вернул None) — ничего не
        записываем; отсчёт не трогается."""
        try:
            dlg = ctk.CTkInputDialog(
                text=tr("pomo.interrupt.prompt"),
                title=tr("pomo.interrupt.title"))
            raw = dlg.get_input()
        except Exception:
            return
        if raw is None:
            return  # Esc/закрытие окна — ничего не записываем
        reason = raw.strip()
        self.engine.add_interruption(reason)
        self._log(f"Помодоро: отвлечение записано — «{reason or 'без причины'}».")
        self._refresh()

    def _on_report(self):
        """«Итог сессии» — завершить сессию и показать отчёт (формат
        итогового отчёта, ревью 22.11). Отсчёт останавливается; дневные
        счётчики не трогаются (они уже учтены по ходу работы)."""
        rep = self.engine.finish_session()
        lines = session_report_lines(rep)
        self._log("Помодоро: сессия завершена — "
                  f"помидоров {rep['done_pomodoros']}, "
                  f"отвлечений {len(rep['interruptions'])}.")
        self._notify(tr("pomo.report.done"), "ok")
        self._show_report_window(tr("pomo.report.title"), lines)
        self._refresh()

    def _show_report_window(self, title, lines):
        try:
            dlg = ctk.CTkToplevel(self)
            dlg.title(title)
            dlg.geometry("640x480")
            dlg.transient(self.winfo_toplevel())
            box = ctk.CTkTextbox(dlg, font=(MONO_FAMILY, 12), wrap="word")
            box.pack(fill="both", expand=True, padx=10, pady=(10, 6))
            box.insert("1.0", "\n".join(lines))
            box.configure(state="disabled")
            ctk.CTkButton(dlg, text=tr("pomo.close"), width=120,
                          command=dlg.destroy).pack(pady=(0, 10))
            # 24.12: окно могли закрыть раньше таймера — lifting по
            # уничтоженному окну давал TclError через report_callback_exception
            def _lift():
                try:
                    if dlg.winfo_exists():
                        dlg.lift()
                except Exception:
                    pass
            dlg.after(200, _lift)
        except Exception:
            pass  # окно закрывается — отчёт остаётся в журнале приложения

    # --- отображение ---

    def _phase_text(self, st):
        title = _phase_title(st["phase"])
        if st["running"]:
            return f"{title} — {tr('pomo.state.running')}"
        if st["remaining"] == st["durations"][st["phase"]]:
            return f"{title} — {tr('pomo.state.ready')}"
        return f"{title} — {tr('pomo.state.paused')}"

    def _refresh(self):
        st = self.engine.state()
        color = COLOR_WORK if st["phase"] == WORK else COLOR_BREAK
        try:
            self.lbl_time.configure(text=fmt_mmss(st["remaining"]),
                                    text_color=color)
            self.lbl_phase.configure(text=self._phase_text(st))
            self.lbl_series.configure(
                text=tr("pomo.series").format(x=st["round_in_series"],
                                              y=st["rounds"]))
            self.b_start.configure(
                text=tr("pomo.pause") if st["running"]
                else tr("pomo.start"))
            self.lbl_done.configure(
                text=tr("pomo.today.done").format(
                    n=int(self._stats.get("work_done", 0))))
            self.lbl_total.configure(
                text=tr("pomo.today.total").format(
                    t=_fmt_total(self._stats.get("work_seconds", 0))))
        except Exception:
            pass
