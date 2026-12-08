"""CSV / JSON toplu içe aktarma ve şablon dışa aktarma."""
from __future__ import annotations

import csv
import json
import os

from database import CATEGORIES, EXAM_TAGS, POS_TYPES, Database

WORD_FIELDS = ["word", "pos", "meaning_tr", "synonyms", "example", "tag"]
QUESTION_FIELDS = ["exam_type", "category", "stem", "option_a", "option_b", "option_c",
                   "option_d", "option_e", "correct", "explanation"]

WORD_SAMPLE = [
    {"word": "mitigate", "pos": "verb", "meaning_tr": "hafifletmek, azaltmak",
     "synonyms": "alleviate, reduce, ease",
     "example": "Planting trees can mitigate the effects of urban heat islands.",
     "tag": "YÖKDİL-Fen"},
    {"word": "notably", "pos": "adv", "meaning_tr": "özellikle, bilhassa",
     "synonyms": "particularly, especially, remarkably",
     "example": "Several species, notably the polar bear, are at risk.", "tag": "YDS"},
]
QUESTION_SAMPLE = [
    {"exam_type": "YÖKDİL-Fen", "category": "Vocabulary",
     "stem": "The new filter ---- most pollutants before the water reaches the tank.",
     "option_a": "removes", "option_b": "emits", "option_c": "yields", "option_d": "advocates",
     "option_e": "erodes", "correct": "A",
     "explanation": "Filtre kirleticileri 'uzaklaştırır' (removes)."},
    {"exam_type": "TOEFL", "category": "Grammar/Tenses",
     "stem": "Each of the samples ---- carefully labeled.",
     "option_a": "was", "option_b": "were", "option_c": "have been", "option_d": "are",
     "option_e": "", "correct": "A",
     "explanation": "'Each of' tekil fiil alır: was. TOEFL soruları 4 şıklıdır, option_e boş bırakılır."},
]


def _read_rows(path: str) -> list[dict]:
    ext = os.path.splitext(path)[1].lower()
    if ext == ".json":
        with open(path, encoding="utf-8-sig") as f:
            data = json.load(f)
        if isinstance(data, dict):
            # {"words": [...]} veya {"questions": [...]} biçimini de kabul et
            data = data.get("words") or data.get("questions") or []
        if not isinstance(data, list):
            raise ValueError("JSON dosyası bir liste içermeli.")
        return [{str(k).strip(): ("" if v is None else str(v)) for k, v in r.items()} for r in data]
    if ext == ".csv":
        with open(path, encoding="utf-8-sig", newline="") as f:
            sample = f.read(4096)
            f.seek(0)
            try:
                dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
            except csv.Error:
                dialect = csv.excel
            return [{(k or "").strip(): (v or "").strip() for k, v in r.items()}
                    for r in csv.DictReader(f, dialect=dialect)]
    raise ValueError("Yalnızca .csv veya .json dosyaları desteklenir.")


def import_words(db: Database, path: str) -> tuple[int, list[str]]:
    added, errors = 0, []
    for i, r in enumerate(_read_rows(path), start=1):
        try:
            word = r.get("word", "").strip()
            if not word:
                raise ValueError("'word' boş")
            pos = r.get("pos", "noun").strip() or "noun"
            if pos not in POS_TYPES:
                raise ValueError(f"geçersiz pos '{pos}'")
            tag = r.get("tag", "").strip() or "YÖKDİL-Fen"
            if tag not in EXAM_TAGS:
                raise ValueError(f"geçersiz tag '{tag}'")
            db.add_word(word, pos, r.get("meaning_tr", ""), r.get("synonyms", ""),
                        r.get("example", ""), tag)
            added += 1
        except Exception as e:  # noqa: BLE001 - satır bazlı hata raporu
            errors.append(f"Satır {i}: {e}")
    return added, errors


def import_questions(db: Database, path: str) -> tuple[int, list[str]]:
    added, errors = 0, []
    for i, r in enumerate(_read_rows(path), start=1):
        try:
            exam = r.get("exam_type", "").strip()
            if exam not in EXAM_TAGS:
                raise ValueError(f"geçersiz exam_type '{exam}'")
            cat = r.get("category", "").strip()
            if cat not in CATEGORIES:
                raise ValueError(f"geçersiz category '{cat}'")
            stem = r.get("stem", "").strip()
            if not stem:
                raise ValueError("'stem' boş")
            opts = [r.get(f"option_{c}", "") for c in "abcde"]
            db.add_question(exam, cat, stem, opts, r.get("correct", ""), r.get("explanation", ""))
            added += 1
        except Exception as e:  # noqa: BLE001
            errors.append(f"Satır {i}: {e}")
    return added, errors


def export_template(path: str, kind: str) -> None:
    """kind: 'words' veya 'questions'. Uzantıya göre CSV ya da JSON yazar."""
    fields, rows = (WORD_FIELDS, WORD_SAMPLE) if kind == "words" else (QUESTION_FIELDS, QUESTION_SAMPLE)
    if path.lower().endswith(".json"):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(rows, f, ensure_ascii=False, indent=2)
    else:
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(rows)
