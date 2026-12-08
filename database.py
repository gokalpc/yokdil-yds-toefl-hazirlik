"""SQLite veri katmanı: şema, CRUD ve istatistik sorguları."""
from __future__ import annotations

import json
import os
import sqlite3
from datetime import date, datetime

import sys

# Exe (PyInstaller) olarak çalışırken veritabanı exe'nin yanında tutulur;
# aksi halde geçici açma klasörüne yazılıp her kapanışta kaybolurdu.
if getattr(sys, "frozen", False):
    APP_DIR = os.path.dirname(os.path.abspath(sys.executable))
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(APP_DIR, "exam_prep.db")

EXAM_TAGS = ["YÖKDİL-Fen", "YÖKDİL-Sosyal", "YÖKDİL-Sağlık", "YDS", "TOEFL"]
POS_TYPES = ["verb", "noun", "adj", "adv", "conj", "phrasal verb"]
CATEGORIES = [
    "Vocabulary",
    "Grammar/Tenses",
    "Conjunctions",
    "Sentence Completion",
    "Cloze Test",
    "Reading/Inference",
]
CATEGORY_TR = {
    "Vocabulary": "Kelime",
    "Grammar/Tenses": "Dilbilgisi / Zamanlar",
    "Conjunctions": "Bağlaçlar",
    "Sentence Completion": "Cümle Tamamlama",
    "Cloze Test": "Cloze Test",
    "Reading/Inference": "Paragraf / Okuduğunu Anlama",
}

SCHEMA = """
CREATE TABLE IF NOT EXISTS words (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    word TEXT NOT NULL,
    pos TEXT NOT NULL DEFAULT 'noun',
    meaning_tr TEXT NOT NULL DEFAULT '',
    synonyms TEXT NOT NULL DEFAULT '',
    example TEXT NOT NULL DEFAULT '',
    tag TEXT NOT NULL DEFAULT 'YÖKDİL-Fen',
    easiness REAL NOT NULL DEFAULT 2.5,
    interval INTEGER NOT NULL DEFAULT 0,
    repetitions INTEGER NOT NULL DEFAULT 0,
    due_date TEXT NOT NULL DEFAULT (date('now','localtime')),
    last_review TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now','localtime')),
    UNIQUE(word, tag)
);
CREATE TABLE IF NOT EXISTS review_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    word_id INTEGER NOT NULL REFERENCES words(id) ON DELETE CASCADE,
    quality INTEGER NOT NULL,
    reviewed_at TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);
CREATE TABLE IF NOT EXISTS passages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    body TEXT NOT NULL,
    exam_type TEXT NOT NULL DEFAULT 'YÖKDİL-Fen'
);
CREATE TABLE IF NOT EXISTS questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    exam_type TEXT NOT NULL,
    category TEXT NOT NULL,
    stem TEXT NOT NULL,
    option_a TEXT NOT NULL,
    option_b TEXT NOT NULL,
    option_c TEXT NOT NULL,
    option_d TEXT NOT NULL,
    option_e TEXT NOT NULL DEFAULT '',
    correct TEXT NOT NULL,
    explanation TEXT NOT NULL DEFAULT '',
    passage_id INTEGER REFERENCES passages(id) ON DELETE SET NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);
CREATE TABLE IF NOT EXISTS question_attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    question_id INTEGER NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
    chosen TEXT,
    is_correct INTEGER NOT NULL,
    mode TEXT NOT NULL,
    attempted_at TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);
CREATE TABLE IF NOT EXISTS wrong_pool (
    question_id INTEGER PRIMARY KEY REFERENCES questions(id) ON DELETE CASCADE,
    wrong_count INTEGER NOT NULL DEFAULT 1,
    added_at TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);
CREATE TABLE IF NOT EXISTS study_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kind TEXT NOT NULL,
    exam_type TEXT,
    total INTEGER NOT NULL DEFAULT 0,
    correct INTEGER NOT NULL DEFAULT 0,
    wrong INTEGER NOT NULL DEFAULT 0,
    blank INTEGER NOT NULL DEFAULT 0,
    score REAL NOT NULL DEFAULT 0,
    duration_sec INTEGER NOT NULL DEFAULT 0,
    details TEXT NOT NULL DEFAULT '{}',
    created_at TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);
CREATE TABLE IF NOT EXISTS writings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_type TEXT NOT NULL,
    topic TEXT NOT NULL,
    content TEXT NOT NULL,
    word_count INTEGER NOT NULL,
    duration_sec INTEGER NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);
CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_words_due ON words(due_date);
CREATE INDEX IF NOT EXISTS idx_q_exam ON questions(exam_type, category);
"""


def option_count(exam_type: str) -> int:
    """TOEFL soruları 4 şıklı (A-D), YÖKDİL/YDS 5 şıklı (A-E)."""
    return 4 if (exam_type or "").upper().startswith("TOEFL") else 5


class Database:
    def __init__(self, path: str = DB_PATH):
        self.path = path
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.executescript(SCHEMA)
        self.conn.commit()

    # ------------------------------------------------------------------ util
    def close(self):
        self.conn.close()

    def _q(self, sql, params=()):
        return self.conn.execute(sql, params).fetchall()

    def _one(self, sql, params=()):
        return self.conn.execute(sql, params).fetchone()

    def get_setting(self, key, default=None):
        row = self._one("SELECT value FROM settings WHERE key=?", (key,))
        return row["value"] if row else default

    def set_setting(self, key, value):
        self.conn.execute(
            "INSERT INTO settings(key,value) VALUES(?,?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (key, str(value)),
        )
        self.conn.commit()

    def is_empty(self) -> bool:
        w = self._one("SELECT COUNT(*) c FROM words")["c"]
        q = self._one("SELECT COUNT(*) c FROM questions")["c"]
        return w == 0 and q == 0

    # ----------------------------------------------------------------- words
    def add_word(self, word, pos, meaning_tr, synonyms="", example="", tag="YÖKDİL-Fen"):
        """Kelime ekler; aynı kelime+etiket varsa bilgilerini günceller. id döner."""
        word = word.strip()
        if not word:
            raise ValueError("Kelime boş olamaz.")
        cur = self.conn.execute(
            "INSERT INTO words(word,pos,meaning_tr,synonyms,example,tag) VALUES(?,?,?,?,?,?) "
            "ON CONFLICT(word,tag) DO UPDATE SET pos=excluded.pos, meaning_tr=excluded.meaning_tr, "
            "synonyms=excluded.synonyms, example=excluded.example",
            (word, pos.strip(), meaning_tr.strip(), synonyms.strip(), example.strip(), tag.strip()),
        )
        self.conn.commit()
        return cur.lastrowid

    def update_word(self, word_id, **fields):
        allowed = {"word", "pos", "meaning_tr", "synonyms", "example", "tag"}
        sets = {k: v for k, v in fields.items() if k in allowed}
        if not sets:
            return
        cols = ", ".join(f"{k}=?" for k in sets)
        self.conn.execute(f"UPDATE words SET {cols} WHERE id=?", (*sets.values(), word_id))
        self.conn.commit()

    def delete_word(self, word_id):
        self.conn.execute("DELETE FROM words WHERE id=?", (word_id,))
        self.conn.commit()

    def search_words(self, text="", tag=None, pos=None):
        sql = "SELECT * FROM words WHERE 1=1"
        params = []
        if text:
            sql += " AND (word LIKE ? OR meaning_tr LIKE ? OR synonyms LIKE ?)"
            like = f"%{text}%"
            params += [like, like, like]
        if tag:
            sql += " AND tag=?"
            params.append(tag)
        if pos:
            sql += " AND pos=?"
            params.append(pos)
        sql += " ORDER BY word COLLATE NOCASE"
        return self._q(sql, params)

    def due_words(self, tag=None, pos=None, limit=200):
        sql = "SELECT * FROM words WHERE due_date <= date('now','localtime')"
        params = []
        if tag:
            sql += " AND tag=?"
            params.append(tag)
        if pos:
            sql += " AND pos=?"
            params.append(pos)
        sql += " ORDER BY repetitions ASC, due_date ASC, RANDOM() LIMIT ?"
        params.append(limit)
        return self._q(sql, params)

    def save_review(self, word_id, quality, easiness, interval, repetitions, due_date):
        self.conn.execute(
            "UPDATE words SET easiness=?, interval=?, repetitions=?, due_date=?, "
            "last_review=datetime('now','localtime') WHERE id=?",
            (easiness, interval, repetitions, due_date, word_id),
        )
        self.conn.execute(
            "INSERT INTO review_log(word_id, quality) VALUES(?,?)", (word_id, quality)
        )
        self.conn.commit()

    def reviews_today(self) -> int:
        return self._one(
            "SELECT COUNT(*) c FROM review_log WHERE date(reviewed_at)=date('now','localtime')"
        )["c"]

    # ------------------------------------------------------------- passages
    def add_passage(self, title, body, exam_type="YÖKDİL-Fen"):
        cur = self.conn.execute(
            "INSERT INTO passages(title, body, exam_type) VALUES(?,?,?)", (title, body, exam_type)
        )
        self.conn.commit()
        return cur.lastrowid

    def passages(self):
        return self._q("SELECT * FROM passages ORDER BY id")

    def passage_questions(self, passage_id):
        return self._q("SELECT * FROM questions WHERE passage_id=? ORDER BY id", (passage_id,))

    # ------------------------------------------------------------ questions
    def add_question(self, exam_type, category, stem, options, correct, explanation="",
                     passage_id=None):
        opts = list(options) + [""] * (5 - len(options))
        correct = correct.strip().upper()
        n = option_count(exam_type)
        if correct not in "ABCDE"[:n] or not correct:
            raise ValueError(f"Doğru cevap {'A-D' if n == 4 else 'A-E'} aralığında olmalı.")
        if any(not o.strip() for o in opts[:n]):
            raise ValueError(f"{n} şıkkın tamamı doldurulmalı.")
        cur = self.conn.execute(
            "INSERT INTO questions(exam_type,category,stem,option_a,option_b,option_c,option_d,"
            "option_e,correct,explanation,passage_id) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
            (exam_type, category, stem.strip(), *[o.strip() for o in opts[:5]], correct,
             explanation.strip(), passage_id),
        )
        self.conn.commit()
        return cur.lastrowid

    def get_questions(self, exam_type=None, category=None, limit=None, random=True,
                      exclude_passage=False):
        sql = "SELECT * FROM questions WHERE 1=1"
        params = []
        if exam_type:
            if exam_type == "YÖKDİL":
                sql += " AND exam_type LIKE 'YÖKDİL%'"
            else:
                sql += " AND exam_type=?"
                params.append(exam_type)
        if category:
            sql += " AND category=?"
            params.append(category)
        if exclude_passage:
            sql += " AND passage_id IS NULL"
        sql += " ORDER BY RANDOM()" if random else " ORDER BY id"
        if limit:
            sql += " LIMIT ?"
            params.append(int(limit))
        return self._q(sql, params)

    def wrong_questions(self, exam_type=None, category=None):
        sql = ("SELECT q.*, w.wrong_count FROM wrong_pool w JOIN questions q ON q.id=w.question_id "
               "WHERE 1=1")
        params = []
        if exam_type:
            if exam_type == "YÖKDİL":
                sql += " AND q.exam_type LIKE 'YÖKDİL%'"
            else:
                sql += " AND q.exam_type=?"
                params.append(exam_type)
        if category:
            sql += " AND q.category=?"
            params.append(category)
        sql += " ORDER BY w.wrong_count DESC, w.added_at DESC"
        return self._q(sql, params)

    def record_attempt(self, question_id, chosen, is_correct, mode):
        self.conn.execute(
            "INSERT INTO question_attempts(question_id, chosen, is_correct, mode) VALUES(?,?,?,?)",
            (question_id, chosen, int(bool(is_correct)), mode),
        )
        if not is_correct:
            self.conn.execute(
                "INSERT INTO wrong_pool(question_id) VALUES(?) ON CONFLICT(question_id) "
                "DO UPDATE SET wrong_count=wrong_count+1, added_at=datetime('now','localtime')",
                (question_id,),
            )
        elif mode == "wrong_review":
            # Yanlışlar havuzunda doğru çözülen soru havuzdan çıkar.
            self.conn.execute("DELETE FROM wrong_pool WHERE question_id=?", (question_id,))
        self.conn.commit()

    def remove_from_wrong_pool(self, question_id):
        self.conn.execute("DELETE FROM wrong_pool WHERE question_id=?", (question_id,))
        self.conn.commit()

    # ----------------------------------------------------------- study logs
    def add_study_log(self, kind, exam_type, total, correct, wrong, blank, score, duration_sec,
                      details: dict):
        self.conn.execute(
            "INSERT INTO study_logs(kind,exam_type,total,correct,wrong,blank,score,duration_sec,"
            "details) VALUES(?,?,?,?,?,?,?,?,?)",
            (kind, exam_type, total, correct, wrong, blank, score, duration_sec,
             json.dumps(details, ensure_ascii=False)),
        )
        self.conn.commit()

    def recent_logs(self, limit=20, kind=None):
        if kind:
            return self._q("SELECT * FROM study_logs WHERE kind=? ORDER BY id DESC LIMIT ?",
                           (kind, limit))
        return self._q("SELECT * FROM study_logs ORDER BY id DESC LIMIT ?", (limit,))

    # -------------------------------------------------------------- writing
    def add_writing(self, task_type, topic, content, word_count, duration_sec):
        cur = self.conn.execute(
            "INSERT INTO writings(task_type,topic,content,word_count,duration_sec) "
            "VALUES(?,?,?,?,?)",
            (task_type, topic, content, word_count, duration_sec),
        )
        self.conn.commit()
        return cur.lastrowid

    def writings(self):
        return self._q("SELECT * FROM writings ORDER BY id DESC")

    def delete_writing(self, wid):
        self.conn.execute("DELETE FROM writings WHERE id=?", (wid,))
        self.conn.commit()

    # ---------------------------------------------------------------- stats
    def stats(self) -> dict:
        s = {}
        s["total_words"] = self._one("SELECT COUNT(*) c FROM words")["c"]
        s["learned_words"] = self._one(
            "SELECT COUNT(*) c FROM words WHERE repetitions >= 3 AND interval >= 6")["c"]
        s["due_words"] = self._one(
            "SELECT COUNT(*) c FROM words WHERE due_date <= date('now','localtime')")["c"]
        s["reviews_today"] = self.reviews_today()
        s["daily_goal"] = int(self.get_setting("daily_goal", 20))
        s["total_questions"] = self._one("SELECT COUNT(*) c FROM questions")["c"]
        row = self._one("SELECT COUNT(*) c, COALESCE(SUM(is_correct),0) k FROM question_attempts")
        s["solved"] = row["c"]
        s["solved_correct"] = row["k"]
        s["wrong_pool"] = self._one("SELECT COUNT(*) c FROM wrong_pool")["c"]
        s["writings"] = self._one("SELECT COUNT(*) c FROM writings")["c"]
        s["study_minutes"] = round(
            (self._one("SELECT COALESCE(SUM(duration_sec),0) s FROM study_logs")["s"]
             + self._one("SELECT COALESCE(SUM(duration_sec),0) s FROM writings")["s"]) / 60)
        s["by_exam"] = [dict(r) for r in self._q(
            "SELECT q.exam_type AS name, COUNT(*) AS total, SUM(a.is_correct) AS correct "
            "FROM question_attempts a JOIN questions q ON q.id=a.question_id "
            "GROUP BY q.exam_type ORDER BY q.exam_type")]
        s["by_category"] = [dict(r) for r in self._q(
            "SELECT q.category AS name, COUNT(*) AS total, SUM(a.is_correct) AS correct "
            "FROM question_attempts a JOIN questions q ON q.id=a.question_id "
            "GROUP BY q.category ORDER BY q.category")]
        s["words_by_tag"] = [dict(r) for r in self._q(
            "SELECT tag AS name, COUNT(*) AS total, "
            "SUM(CASE WHEN repetitions>=3 AND interval>=6 THEN 1 ELSE 0 END) AS learned "
            "FROM words GROUP BY tag ORDER BY tag")]
        # Ardışık çalışma günü (seri)
        days = {r["d"] for r in self._q(
            "SELECT DISTINCT date(reviewed_at) d FROM review_log UNION "
            "SELECT DISTINCT date(attempted_at) FROM question_attempts UNION "
            "SELECT DISTINCT date(created_at) FROM writings")}
        streak, d = 0, date.today()
        from datetime import timedelta
        if d.isoformat() not in days:
            d -= timedelta(days=1)
        while d.isoformat() in days:
            streak += 1
            d -= timedelta(days=1)
        s["streak"] = streak
        return s


def now_str():
    return datetime.now().strftime("%Y-%m-%d %H:%M")
