# Реестр инструментов проверки (TOOLBOX)

Зачем: прежде чем писать новый скрипт — загляни сюда. Половина
«новых» задач закрывается тем, что уже написано. Реестр заведён
04.12 по решению автора: **сохранять и переиспользовать временные
скрипты и парсеры вместо создания новых инструментов каждый раз.**

## Правила реиспользования

1. Новый скрипт пишется только после взгляда в этот реестр.
2. Временный скрипт, проживший больше одного прогона, переезжает
   в `tools/` с докстрингом (что делает, когда запускать, код
   возврата) и строкой в этом реестре.
3. Парсеры виджетов, CLI-парсера и карты живут внутри готовых
   инструментов (audit_map, audit_buttons, acceptance_click,
   probe_click) — новые разборы дерева виджетов или парсера CLI
   не пишутся с нуля, старые дорабатываются.
4. Одноразовые кодемоды (`patch_*`) в репо не идут: паттерн
   остаётся в песочнице `scripts/`, суть правки уезжает в CHANGELOG.
5. Изоляция конфига: `TEXTOOLS_CONFIG=<путь>` (читается
   `gui_config.CONFIG_FILE`); живой прогон снимает/возвращает файл
   через `gui_config.config_snapshot()` и `reload()`, не `reset()`.

## Статические — без дисплея, мгновенно

| Инструмент | Что проверяет | Запуск |
|---|---|---|
| `tools/audit_map.py` | карта CLI ↔ GUI ↔ движки ↔ docs исполняется, а не обещается | `python tools/audit_map.py` |
| `tools/audit_buttons.py` | у каждой привязки `command=` есть канал видимого отклика в теле обработчика | `python tools/audit_buttons.py` |
| `tools/audit_keys.py` | ключи `gui_config.example.json` ↔ чтения `Cfg.get` в коде | `python tools/audit_keys.py` |
| `tools/log_audit.py` | записи журнала: инвентарь точек log_line/_log/_toast/warn_script, ключи i18n ru+en, плейсхолдеры под .format, дисциплина \n, теги панели | `python tools/log_audit.py` |
| `tools/audit_loops.py` | AST-аудит циклов: `while True` без break/return/raise, холостые тела | `python tools/audit_loops.py` |
| `tools/meta_check.py` | версии и счётчики README, ссылки на локальные файлы | `python textools.py meta-check` |
| `tools/cli_smoke.py` | смоук всех CLI-команд на тестовых данных | `python textools.py smoke` |
| `tools/app_check.py` | doctor: файлы, словари, зависимости, версии | `python textools.py doctor` |

## Живые — нужен дисплей (Xvfb :77)

| Инструмент | Что проверяет | Запуск |
|---|---|---|
| `tools/acceptance_click.py` | полный клик-обход всех кнопок и галочек (253 элемента); классификация OK/WARN/SKIP/FAIL; ошибки отложенных callback через `report_callback_exception`; сторож 30 с на элемент (`TEXTOOLS_CLICK_TIMEOUT`); `--json`; временный конфиг, боевой не трогается | `xvfb-run -a python tools/acceptance_click.py` |
| `tools/probe_click.py` | точечный зонд одной кнопки при разборе: команды/диалоги/журнал/дельта конфига/stderr | `python tools/probe_click.py --tab Настройки --button Русский` |
| `tools/log_audit.py --live` | живой рендер: каждый ключ журнала выводится в реальное окно (строка появилась, без сырого ключа и скобок), покраска тегов, авто-тег «> …» | `python tools/log_audit.py --live` |
| `tools/config_audit.py` | справочник ключей `gui_config.example.json` ↔ живые поля окна; конфиг восстанавливается байт-в-байт | `python tools/config_audit.py` |
| `tools/gui_gate.py` | весь гейт GUI одним прогоном: статика (audit_map/buttons/keys/log_audit/audit_loops) → pytest → 12 корневых сценариев → рендер журнала → клик-приёмка (20 шагов); конфиг снапшотится и восстанавливается (`config_snapshot`); коды 0/1/2 | `python tools/gui_gate.py` (дисплей; `--fast` — без живого слоя, `--list` — шаги, `--only <подстрока>` — выборочно) |
| `test_gui_buttons.py` | геометрия окна: перекрытия, обрезанные подписи, мёртвые `command`, размещение и размер кнопок, галочек и полей | `python test_gui_buttons.py` (дисплей) |
| корневые `test_*.py` | 12 сценарных прогонов (настройки, помодоро, меню, stale-guard, прямой запуск, витрина выбора, виджеты и диалоги…) | напрямую, не pytest |

## Практика и шаблоны — остаются в песочнице `scripts/`

| Скрипт | Что это |
|---|---|
| `probe_passive.py` | шаблон «живая приёмка одной карточки с реальным прогоном»; переедет в `tools/` как `probe_card.py`, когда карточек станет больше |
| `patch_fuse_tools.py`, `patch_out_dirs.py`, `patch_update_bat.py`, `restructure_gui_guide.py`, `update_pomo_docs.py`, `make_bitmap_fonts.py` | одноразовые кодемоды прошлых правок — паттерн для повторения подобных работ |
| `gui_fit_check.py`, `probe_truncate.py`, `probe_buttons.py`, `probe_order.py`, `check_docs.py`, `gui_settings_audit.py`, `polygon_run.py`, `audit_map.py`, `acceptance_click_all.py`, `probe_warn_buttons.py`, `check_icons_card.py` | перекрыты репо-инструментами (test_gui_buttons, meta_check, test_settings, cli_smoke, audit_map, acceptance_click, probe_click, probe_passive) — не запускать, держать как историю подходов |
| `audit_buttons.py`, `audit_keys.py` (в песочнице) | устаревшие копии после переезда в `tools/` — запускать только `tools/audit_buttons.py` и `tools/audit_keys.py` |
| `gui_shots.py`, `shot_gui.py`, `shoot_screens.py`, `montage.py` | скриншотная практика docs/screenshots: съёмка вкладок под Xvfb в двух темах (`shot_gui.py` — по флагам темы/размера, `shoot_screens.py` — полный обход со снапшотом и восстановлением конфига, `gui_shots.py` — простой прогон) и монтаж в сетку (`montage.py`); в репо кладутся только PNG |
| `push_gt.sh`, `msg_map.py` | служебные пайплайна сессии: push-гейт до «SYNC OK», нормализация сообщений коммитов |

## Как заводится новый инструмент

Шапка-докстринг (что делает / когда запускать / код возврата) →
строка в этом реестре → если закрывает уровень пирамиды проверки —
ссылка в docs/AUDIT_METHOD.md. Метод уровней и переносимость —
[docs/AUDIT_METHOD.md](AUDIT_METHOD.md).
