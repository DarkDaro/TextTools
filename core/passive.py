# -*- coding: utf-8 -*-
"""
core: passive — кандидаты пассивного залога ru/en (04.12.2026, заход №1
ROADMAP).

Философия из разбора (docs/STATUS.md, «Пассивный залог (30.11)»):
пассив — не ошибка. Проверка подсвечивает КАНДИДАТОВ, решение по
контексту — за автором. Оправданный пассив («Мост был построен в 1900
году») тоже попадает в отчёт — это кандидат, не приговор.

Правила:
  ru, совершенный вид — краткое страдательное причастие (pymorphy3:
  PRTS + pssv), с «быть» или без: «Дом был построен», «Всё решено».
  ru, несовершенный вид — глагол на -ся/-сь при творительном деятеля:
  «Дом строится рабочими». Без деятеля не подсвечиваем — иначе шум
  на каждом «он улыбается».
  en — be + причастие прошедшего времени: was eaten, is built.
  Нерегулярные причастия — data/passive_en_participles.yaml (словники
  в YAML, правило 30.11); регулярные (-ed) в словаре не нужны.

Подход зафиксирован (docs/ROADMAP.md, заход №1): движок свой, всё
локально, внешние NLP-стеки и бэкенды не подключаются. Без pymorphy3 —
мягкая деградация: ru-ось по окончаниям и только с «быть», en без
изменений; в отчёте честная пометка.

CLI (контракт как у cjk):
  python core/passive.py <путь> [--lang ru|en] [--limit N]
  python core/passive.py <путь> --json -            # JSON в stdout
  python core/passive.py <путь> --quiet             # только итог
Код возврата: 0 — чисто, 1 — есть кандидаты, 2 — путь не найден
или прогон прерван. Только чтение.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import dictload
from core import lang as lang_mod
from core import morph
from core import text_parser as tp

# --- словарь en: нерегулярные причастия (YAML, правило 30.11) ------------
EN_IRREGULAR = dictload.load_set("data/passive_en_participles.yaml")

# быть-связки ru: был построен, всё будет решено, дом быть... (был/будут)
BE_RU = frozenset(("был", "была", "было", "были", "будет", "будут",
                   "быть", "бы", "будучи"))
# be-связки en: was eaten, is built, were written (долгие формы; been
# ловит перфект was been eaten? — нет, been+причастие это тоже пассив)
BE_EN = frozenset(("am", "is", "are", "was", "were", "be", "been", "being"))

_TOKEN_RE = re.compile(r"[А-ЯЁа-яёA-Za-z]+")
# деградация без pymorphy3: сосед справа от «быть» кончается как краткое
# причастие (-н/-т/-ен/-ён, включая женские/средние/множественные -на/-но/-ны)
_FALLBACK_SHORT_RE = re.compile(r".{3,}?(?:ен|ён|н|т)$")
_EN_AGENT_RE = re.compile(r"\bby\s+[a-zA-Z]")


def _grammemes(word):
    """Множество граммем и POS по всем разборам слова; None без pymorphy3."""
    if not morph.AVAILABLE:
        return None
    try:
        parses = morph.analyzer().parse(word.lower())
    except Exception:
        return None
    grams = set()
    for p in parses:
        grams.update(p.tag.grammemes)
        if p.tag.POS:
            grams.add(p.tag.POS)
    return grams


def _first_parse_grams(word):
    """Граммемы первого (наилучшего) разбора; None без pymorphy3.

    Первый разбор нужен там, где короткие слова врут объединением:
    у «и» и «про» среди прочих разборов есть аббревиатурный NOUN+ablt,
    и union превратил бы любой союз в «творительный деятеля»."""
    if not morph.AVAILABLE:
        return None
    try:
        parses = morph.analyzer().parse(word.lower())
    except Exception:
        return None
    if not parses:
        return None
    p = parses[0]
    grams = set(p.tag.grammemes)
    if p.tag.POS:
        grams.add(p.tag.POS)
    return grams


def _tokens(sentence):
    """[(слово в нижнем регистре, match)] — позиции для вырезки фрагментов."""
    return [(m.group(0).lower(), m)
            for m in _TOKEN_RE.finditer(sentence)]


def _has_agent_ablt(words):
    """Творительный деятеля в предложении: существительное/местоимение
    в ablt («рабочими», «кем-то»). Инструмент («мочалкой») тоже пройдёт —
    это кандидат, автор разберётся."""
    for w in words:
        g = _first_parse_grams(w)
        if g and ("NOUN" in g or "NPRO" in g) and "ablt" in g:
            return True
    return False


def find_ru(sentence):
    """Кандидаты пассива в одном предложении (ru-ось)."""
    findings = []
    toks = _tokens(sentence)
    words = [w for w, _ in toks]
    morph_ok = morph.AVAILABLE
    agent = morph_ok and _has_agent_ablt(words)

    # совершенный вид: «быть» + краткое причастие (или причастие без «быть»)
    for i, (lw, m) in enumerate(toks):
        if morph_ok:
            g = _grammemes(lw)
            if not g or "PRTS" not in g or "pssv" not in g:
                continue
            kind = ("быть + краткое причастие"
                    if i > 0 and words[i - 1] in BE_RU
                    else "краткое причастие")
            findings.append({"fragment": m.group(0), "kind": kind,
                             "agent": agent})
        else:
            # деградация: только конструкция «быть + слово на -н/-т»
            if i == 0 or words[i - 1] not in BE_RU:
                continue
            if lw not in BE_RU and _FALLBACK_SHORT_RE.match(lw):
                findings.append({"fragment": m.group(0),
                                 "kind": "краткое причастие (эвристика)",
                                 "agent": False})

    # несовершенный вид: глагол на -ся/-сь + творительный деятеля (нужен pymorphy3)
    if morph_ok and _has_agent_ablt(words):
        for lw, m in toks:
            if not lw.endswith(("ся", "сь")) or len(lw) < 5:
                continue
            g = _grammemes(lw)
            if g and "VERB" in g and "impf" in g:
                findings.append({"fragment": m.group(0),
                                 "kind": "глагол на -ся + деятель",
                                 "agent": True})
    return findings


def find_en(sentence):
    """Кандидаты пассива в одном предложении (en-ось)."""
    findings = []
    toks = _tokens(sentence)
    words = [w for w, _ in toks]
    agent = _EN_AGENT_RE.search(sentence) is not None
    for i, (lw, m) in enumerate(toks):
        if lw not in BE_EN or i + 1 >= len(words):
            continue
        nxt = words[i + 1]
        if nxt in BE_EN:
            # «was being eaten»: подсветит внутренняя связка — не дублируем
            continue
        if nxt in EN_IRREGULAR or (nxt.endswith("ed") and len(nxt) >= 5):
            findings.append({"fragment": "%s %s" % (m.group(0),
                                                    toks[i + 1][1].group(0)),
                             "kind": "be + причастие",
                             "agent": agent})
    return findings


def scan_text(text, lang=None):
    """Кандидаты по всему тексту; язык — по оси text_lang (аргумент >
    TEXTOOLS_LANG > конфиг > «ru», как у всех проверок)."""
    lang = lang_mod.get_text_lang(lang)
    finder = find_ru if lang == "ru" else find_en
    out = []
    for sent in tp.sentences(text):
        s = sent.strip()
        if not s:
            continue
        for f in finder(s):
            out.append({"sentence": s, "lang": lang, **f})
    return out


def scan_file(path, lang=None):
    """(находки, ошибка) — ошибка «не читается» или None."""
    text = tp.read_text(path)
    if text is None:
        return [], "не читается"
    return scan_text(text, lang), None


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Кандидаты пассивного залога (ru/en): подсветка, "
                    "не ошибка — решение по контексту за автором")
    parser.add_argument("path", nargs="?", default=".",
                        help="папка или файл (по умолчанию текущая)")
    parser.add_argument("--lang", choices=("ru", "en"),
                        help="язык текстов (по умолчанию — из настроек)")
    parser.add_argument("--limit", type=int,
                        help="обработать не больше N файлов")
    parser.add_argument("--json", dest="json_out", default="",
                        help="сохранить отчёт в JSON («-» — в stdout)")
    parser.add_argument("--quiet", action="store_true",
                        help="только итог, без деталей")
    parser.add_argument("--exit-zero", action="store_true",
                        help="вернуть 0 даже при находках")
    args = parser.parse_args(argv)

    root = Path(args.path).expanduser().resolve()
    if not root.exists():
        print(f"Путь не найден: {root}", file=sys.stderr)
        return 2

    # «--json -» — stdout под JSON, человеческий отчёт в stderr (как у cjk)
    _real_stdout = sys.stdout
    if str(args.json_out).strip() == "-":
        sys.stdout = sys.stderr

    exts = () if root.is_file() else tp.ANALYSIS_EXTS
    files = list(tp.iter_text_files(root, exts=exts, limit=args.limit))
    total = len(files)
    lang_eff = lang_mod.get_text_lang(args.lang)
    morphy_note = ("есть" if morph.AVAILABLE else
                   "нет — ru-ось по окончаниям, только конструкции с «быть»")
    print(f"Сканирую: {root}", flush=True)
    print(f"Язык: {lang_eff}; pymorphy3: {morphy_note}", flush=True)
    if total:
        print(f"PROGRESS:0/{total}", flush=True)

    results = {}
    errors = []
    n_files = 0
    stopped = False
    for idx, path in enumerate(files, 1):
        if tp.stop_requested():
            stopped = True
            print("Остановлено пользователем.", flush=True)
            break
        n_files += 1
        findings, err = scan_file(path, args.lang)
        if err:
            errors.append(f"{path}: {err}")
        elif findings:
            rel = path.name if root.is_file() else str(path.relative_to(root))
            results[rel] = findings
        print(f"PROGRESS:{idx}/{total}", flush=True)

    total_hits = sum(len(v) for v in results.values())
    print(f"Файлов проверено: {n_files}", flush=True)
    if errors:
        print(f"Ошибок чтения: {len(errors)}")
        for e in errors[:5]:
            print(f"  {e}")

    def write_json(payload):
        if str(args.json_out).strip() == "-":
            print(json.dumps(payload, ensure_ascii=False, indent=2),
                  file=_real_stdout)
            return
        out = Path(args.json_out)
        if out.parent and not out.parent.exists():
            out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(payload, ensure_ascii=False, indent=2),
                       encoding="utf-8")

    if not results:
        print()
        print("ЧИСТО — пассивных кандидатов не найдено")
        if args.json_out:
            write_json({"root": str(root), "lang": lang_mod.get_text_lang(args.lang),
                        "scanned": n_files, "stopped": stopped,
                        "results": {}, "total": 0})
        sys.stdout = _real_stdout
        return 2 if stopped else 0

    print()
    if not args.quiet:
        for rel, findings in results.items():
            print(f"{rel}: {len(findings)}")
            for n, f in enumerate(findings, 1):
                sent = f["sentence"].replace("\n", " ")
                if len(sent) > 160:
                    sent = sent[:157] + "..."
                agent = ("деятель в предложении: да"
                         if f.get("agent") else "деятель не опознан")
                print(f"  [{n}] {f['kind']} — «{f['fragment']}», {agent}")
                print(f"      {sent}")
            print()
    files_word = "файле" if len(results) == 1 else "файлах"
    print(f"Итого кандидатов: {total_hits} (в {len(results)} {files_word}) — "
          f"кандидат, не приговор: решение по контексту за автором")
    if args.json_out:
        write_json({"root": str(root),
                    "lang": lang_mod.get_text_lang(args.lang),
                    "scanned": n_files, "stopped": stopped,
                    "results": {k: v for k, v in results.items()},
                    "total": total_hits})
    sys.stdout = _real_stdout
    if stopped:
        return 2
    return 0 if args.exit_zero else 1


if __name__ == "__main__":
    sys.exit(main())
