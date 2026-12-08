"""YÖKDİL / YDS / TOEFL Hazırlık — PyQt6 masaüstü uygulaması (offline, SQLite)."""
from __future__ import annotations

import html
import random
import re
import sys
import time

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QAction, QKeySequence, QShortcut, QTextCursor
from PyQt6.QtWidgets import (
    QAbstractItemView, QApplication, QButtonGroup, QCheckBox, QComboBox, QDialog,
    QDialogButtonBox, QFileDialog, QFormLayout, QFrame, QGridLayout, QHBoxLayout, QHeaderView,
    QLabel, QLineEdit, QListWidget, QMainWindow, QMessageBox, QPlainTextEdit, QProgressBar,
    QPushButton, QRadioButton, QScrollArea, QSpinBox, QSplitter, QStackedWidget, QTableWidget,
    QTableWidgetItem, QTabWidget, QTextBrowser, QTextEdit, QVBoxLayout, QWidget,
)

import importers
from database import (CATEGORIES, CATEGORY_TR, EXAM_TAGS, POS_TYPES, Database,
                      option_count)
from seed_data import seed
from srs_engine import GRADE_BUTTONS, preview_intervals, sm2

LETTERS = "ABCDE"
LOG_KIND_TR = {
    "exam": "Süreli Deneme",
    "practice": "Alıştırma",
    "wrong_review": "Yanlış Tekrarı",
    "flashcards": "Kelime Tekrarı",
}

STYLE = """
* { font-family: 'Segoe UI', 'Arial'; font-size: 11pt; }
QMainWindow, QWidget { background: #11141a; color: #e8ecf1; }
QLabel { background: transparent; }
QLabel#h1 { font-size: 19pt; font-weight: 700; color: #ffffff; }
QLabel#h2 { font-size: 13pt; font-weight: 600; color: #ffffff; }
QLabel#muted { color: #9aa5b8; }
QLabel#bigword { font-size: 34pt; font-weight: 700; color: #ffffff; }
QLabel#timer { font-size: 22pt; font-weight: 700; color: #f6c445; font-family: 'Consolas'; }
QLabel#cardValue { font-size: 24pt; font-weight: 700; color: #63b3ed; }
QLabel#cardTitle { color: #9aa5b8; font-size: 10pt; }
QListWidget#nav { background: #0b0d12; border: none; padding-top: 6px; outline: 0; }
QListWidget#nav::item { padding: 12px 14px; margin: 2px 8px; border-radius: 8px; color: #c9d2e0; }
QListWidget#nav::item:selected { background: #2b6cb0; color: #ffffff; font-weight: 600; }
QListWidget#nav::item:hover:!selected { background: #1c2230; }
QFrame#card, QFrame#panel { background: #171c26; border: 1px solid #262e3d; border-radius: 12px; }
QPushButton { background: #1f2633; border: 1px solid #33405a; border-radius: 8px; padding: 8px 14px; color: #e8ecf1; }
QPushButton:hover { background: #273044; border-color: #4a90e2; }
QPushButton:pressed { background: #1a2130; }
QPushButton:disabled { color: #5b6577; border-color: #262e3d; }
QPushButton#primary { background: #2b6cb0; border-color: #2b6cb0; color: #ffffff; font-weight: 600; }
QPushButton#primary:hover { background: #3182ce; }
QPushButton#danger { background: #742a2a; border-color: #9b2c2c; }
QPushButton#g1 { background: #5c1e24; border-color: #e3342f; }
QPushButton#g3 { background: #5a4310; border-color: #f6c445; }
QPushButton#g4 { background: #1d3d5c; border-color: #4a90e2; }
QPushButton#g5 { background: #174a2e; border-color: #38c172; }
QLabel#option { background: #171c26; border: 1px solid #33405a; border-radius: 8px; padding: 10px 14px; color: #e8ecf1; }
QLabel#option:hover { border-color: #4a90e2; background: #1b2231; }
QLabel#option[state="selected"] { border: 2px solid #4a90e2; background: #1d2a40; }
QLabel#option[state="correct"] { border: 2px solid #38c172; background: #163d2a; }
QLabel#option[state="wrong"] { border: 2px solid #e3342f; background: #4a1d22; }
QLabel#feedback { border-radius: 8px; padding: 12px; background: #1a2030; border: 1px solid #33405a; }
QLineEdit, QPlainTextEdit, QTextEdit, QTextBrowser, QComboBox, QSpinBox {
    background: #0d1016; border: 1px solid #33405a; border-radius: 6px; padding: 6px;
    color: #f1f4f8; selection-background-color: #2b6cb0; selection-color: #ffffff; }
QLineEdit:focus, QPlainTextEdit:focus, QTextEdit:focus, QComboBox:focus, QSpinBox:focus { border-color: #4a90e2; }
QComboBox QAbstractItemView { background: #0d1016; selection-background-color: #2b6cb0; border: 1px solid #33405a; }
QTableWidget { background: #0d1016; gridline-color: #232a38; alternate-background-color: #141924;
    border: 1px solid #262e3d; border-radius: 6px; selection-background-color: #2b6cb0; }
QHeaderView::section { background: #1a2030; color: #e8ecf1; padding: 6px; border: none; font-weight: 600; }
QTabWidget::pane { border: 1px solid #262e3d; border-radius: 8px; top: -1px; }
QTabBar::tab { background: #171c26; padding: 9px 18px; border-top-left-radius: 8px; border-top-right-radius: 8px; margin-right: 3px; color: #9aa5b8; }
QTabBar::tab:selected { background: #2b6cb0; color: #ffffff; }
QProgressBar { border: 1px solid #33405a; border-radius: 6px; text-align: center; background: #0d1016; min-height: 22px; color: #ffffff; }
QProgressBar::chunk { background: #38c172; border-radius: 5px; }
QScrollArea { border: none; }
QSplitter::handle { background: #262e3d; width: 3px; }
QCheckBox, QRadioButton { spacing: 8px; }
QMenu { background: #171c26; border: 1px solid #33405a; }
QMenu::item { padding: 6px 20px; }
QMenu::item:selected { background: #2b6cb0; }
"""


# --------------------------------------------------------------------- helpers
def label(text="", obj=None, wrap=False):
    lb = QLabel(text)
    if obj:
        lb.setObjectName(obj)
    lb.setWordWrap(wrap)
    return lb


def button(text, obj=None, slot=None):
    b = QPushButton(text)
    if obj:
        b.setObjectName(obj)
    if slot:
        b.clicked.connect(slot)
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    return b


def repolish(w):
    w.style().unpolish(w)
    w.style().polish(w)


def pct(correct, total):
    return f"%{(correct or 0) * 100 / total:.0f}" if total else "–"


def fmt_secs(sec):
    sec = max(0, int(sec))
    return f"{sec // 60:02d}:{sec % 60:02d}"


def make_table(headers):
    t = QTableWidget(0, len(headers))
    t.setHorizontalHeaderLabels(headers)
    t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    t.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    t.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
    t.setAlternatingRowColors(True)
    t.verticalHeader().setVisible(False)
    t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    return t


def fill_table(t, rows, ids=None):
    t.setRowCount(0)
    for r, row in enumerate(rows):
        t.insertRow(r)
        for c, val in enumerate(row):
            item = QTableWidgetItem("" if val is None else str(val))
            if ids is not None and c == 0:
                item.setData(Qt.ItemDataRole.UserRole, ids[r])
            t.setItem(r, c, item)


def exam_filter_combo(include_group=True):
    cb = QComboBox()
    cb.addItem("Tüm sınavlar", None)
    if include_group:
        cb.addItem("YÖKDİL (tüm alanlar)", "YÖKDİL")
    for t in EXAM_TAGS:
        cb.addItem(t, t)
    return cb


def category_combo(with_all=True):
    cb = QComboBox()
    if with_all:
        cb.addItem("Tüm kategoriler", None)
    for c in CATEGORIES:
        cb.addItem(f"{CATEGORY_TR[c]} ({c})", c)
    return cb


class OptionLabel(QLabel):
    """Uzun şık metinlerini satır kaydırarak gösteren, tıklanabilir şık kutusu."""
    clicked = pyqtSignal(str)

    def __init__(self, letter):
        super().__init__()
        self.letter = letter
        self.setObjectName("option")
        self.setWordWrap(True)
        self.setTextFormat(Qt.TextFormat.RichText)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover, True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setProperty("state", "")

    def set_option(self, text):
        self.setText(f"<b>{self.letter})</b>&nbsp;&nbsp;{html.escape(text)}")

    def set_state(self, state):
        self.setProperty("state", state)
        repolish(self)

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.letter)
        super().mousePressEvent(e)


class OptionGroup(QWidget):
    """A-E şıkları; TOEFL için E şıkkını otomatik gizler."""
    chosen = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)
        self.opts = []
        for L in LETTERS:
            o = OptionLabel(L)
            o.clicked.connect(self.chosen.emit)
            lay.addWidget(o)
            self.opts.append(o)

    def set_question(self, q):
        n = option_count(q["exam_type"])
        for i, o in enumerate(self.opts):
            o.setVisible(i < n)
            o.set_option(q[f"option_{LETTERS[i].lower()}"] or "")
            o.set_state("")

    def show_selected(self, letter):
        for o in self.opts:
            o.set_state("selected" if o.letter == letter else "")

    def show_result(self, chosen, correct):
        for o in self.opts:
            if o.letter == correct:
                o.set_state("correct")
            elif o.letter == chosen:
                o.set_state("wrong")
            else:
                o.set_state("")


def feedback_html(chosen, q):
    ok = chosen == q["correct"]
    head = ("<span style='color:#38c172;font-weight:700;font-size:13pt'>✔ Doğru!</span>" if ok else
            f"<span style='color:#ff6b6b;font-weight:700;font-size:13pt'>✘ Yanlış.</span> "
            f"Doğru cevap: <b>{q['correct']}</b>")
    extra = "" if ok else "<br><i style='color:#9aa5b8'>Bu soru 'Yanlışlarım' havuzuna eklendi.</i>"
    expl = html.escape(q["explanation"] or "Açıklama eklenmemiş.")
    return f"{head}<br><br><b>Çözüm:</b> {expl}{extra}"


# ================================================================= Dashboard
class DashboardPage(QWidget):
    go_flashcards = pyqtSignal()
    go_quiz = pyqtSignal()

    def __init__(self, db: Database):
        super().__init__()
        self.db = db
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        outer.addWidget(scroll)
        body = QWidget()
        scroll.setWidget(body)
        lay = QVBoxLayout(body)
        lay.setContentsMargins(24, 20, 24, 20)
        lay.setSpacing(16)

        top = QHBoxLayout()
        top.addWidget(label("İstatistik ve Gelişim Paneli", "h1"))
        top.addStretch()
        top.addWidget(button("Kelime Tekrarına Başla", "primary", self.go_flashcards.emit))
        top.addWidget(button("Soru Çöz", None, self.go_quiz.emit))
        lay.addLayout(top)

        grid = QGridLayout()
        grid.setSpacing(12)
        self.cards = {}
        specs = [("total_words", "Toplam Kelime"), ("learned_words", "Öğrenilmiş Kelime"),
                 ("due_words", "Bugün Tekrar Bekleyen"), ("solved", "Çözülen Soru"),
                 ("accuracy", "Genel Başarı"), ("wrong_pool", "Yanlışlarım Havuzu"),
                 ("streak", "Çalışma Serisi (gün)"), ("study_minutes", "Kayıtlı Çalışma (dk)")]
        for i, (key, title) in enumerate(specs):
            f = QFrame()
            f.setObjectName("card")
            v = QVBoxLayout(f)
            v.setContentsMargins(16, 12, 16, 12)
            val = label("0", "cardValue")
            v.addWidget(label(title, "cardTitle"))
            v.addWidget(val)
            self.cards[key] = val
            grid.addWidget(f, i // 4, i % 4)
        lay.addLayout(grid)

        goal = QFrame()
        goal.setObjectName("panel")
        g = QHBoxLayout(goal)
        g.setContentsMargins(16, 12, 16, 12)
        g.addWidget(label("Günlük tekrar hedefi:", "h2"))
        self.goal_bar = QProgressBar()
        g.addWidget(self.goal_bar, 1)
        g.addWidget(label("Hedef:"))
        self.goal_spin = QSpinBox()
        self.goal_spin.setRange(5, 500)
        self.goal_spin.setSingleStep(5)
        self.goal_spin.valueChanged.connect(self._goal_changed)
        g.addWidget(self.goal_spin)
        lay.addWidget(goal)

        row = QHBoxLayout()
        row.setSpacing(12)
        self.exam_table = make_table(["Sınav Türü", "Çözülen", "Doğru", "Başarı"])
        self.cat_table = make_table(["Kategori", "Çözülen", "Doğru", "Başarı"])
        self.tag_table = make_table(["Kelime Etiketi", "Kelime", "Öğrenilen", "Oran"])
        for title, t in (("Sınav türüne göre başarı", self.exam_table),
                         ("Kategoriye göre başarı", self.cat_table),
                         ("Etikete göre kelime durumu", self.tag_table)):
            col = QVBoxLayout()
            col.addWidget(label(title, "h2"))
            t.setMinimumHeight(220)
            hh = t.horizontalHeader()
            hh.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
            hh.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
            col.addWidget(t)
            row.addLayout(col)
        lay.addLayout(row)

        lay.addWidget(label("Son denemeler ve çalışma oturumları", "h2"))
        self.log_table = make_table(["Tarih", "Tür", "Sınav", "Soru", "Doğru", "Yanlış", "Boş",
                                     "Puan", "Süre"])
        self.log_table.setMinimumHeight(260)
        lay.addWidget(self.log_table)

    def _goal_changed(self, v):
        self.db.set_setting("daily_goal", v)
        self._update_goal_bar()

    def _update_goal_bar(self):
        done = self.db.reviews_today()
        goal = self.goal_spin.value()
        self.goal_bar.setMaximum(goal)
        self.goal_bar.setValue(min(done, goal))
        self.goal_bar.setFormat(f"{done} / {goal} kart" + ("  ✔ Hedef tamamlandı!" if done >= goal else ""))

    def refresh(self):
        s = self.db.stats()
        for key in ("total_words", "learned_words", "due_words", "solved", "wrong_pool",
                    "streak", "study_minutes"):
            self.cards[key].setText(str(s[key]))
        self.cards["accuracy"].setText(pct(s["solved_correct"], s["solved"]))
        self.goal_spin.blockSignals(True)
        self.goal_spin.setValue(s["daily_goal"])
        self.goal_spin.blockSignals(False)
        self._update_goal_bar()
        fill_table(self.exam_table, [(r["name"], r["total"], r["correct"], pct(r["correct"], r["total"]))
                                     for r in s["by_exam"]])
        fill_table(self.cat_table, [(CATEGORY_TR.get(r["name"], r["name"]), r["total"], r["correct"],
                                     pct(r["correct"], r["total"])) for r in s["by_category"]])
        fill_table(self.tag_table, [(r["name"], r["total"], r["learned"], pct(r["learned"], r["total"]))
                                    for r in s["words_by_tag"]])
        logs = self.db.recent_logs(30)
        fill_table(self.log_table, [
            (r["created_at"][:16], LOG_KIND_TR.get(r["kind"], r["kind"]), r["exam_type"] or "–",
             r["total"], r["correct"], r["wrong"], r["blank"],
             f"{r['score']:.0f}" if r["kind"] != "flashcards" else "–", fmt_secs(r["duration_sec"]))
            for r in logs])


# ================================================================ Flashcards
class WordDialog(QDialog):
    def __init__(self, parent, row=None):
        super().__init__(parent)
        self.setWindowTitle("Kelimeyi Düzenle" if row else "Yeni Kelime")
        self.setMinimumWidth(520)
        form = QFormLayout(self)
        self.word = QLineEdit(row["word"] if row else "")
        self.pos = QComboBox()
        self.pos.addItems(POS_TYPES)
        self.meaning = QLineEdit(row["meaning_tr"] if row else "")
        self.syn = QLineEdit(row["synonyms"] if row else "")
        self.example = QPlainTextEdit(row["example"] if row else "")
        self.example.setFixedHeight(80)
        self.tag = QComboBox()
        self.tag.addItems(EXAM_TAGS)
        if row:
            self.pos.setCurrentText(row["pos"])
            self.tag.setCurrentText(row["tag"])
        form.addRow("Kelime:", self.word)
        form.addRow("Tür:", self.pos)
        form.addRow("Türkçe anlam:", self.meaning)
        form.addRow("Eş anlamlılar:", self.syn)
        form.addRow("Örnek cümle:", self.example)
        form.addRow("Sınav etiketi:", self.tag)
        bb = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        form.addRow(bb)

    def values(self):
        return dict(word=self.word.text().strip(), pos=self.pos.currentText(),
                    meaning_tr=self.meaning.text().strip(), synonyms=self.syn.text().strip(),
                    example=self.example.toPlainText().strip(), tag=self.tag.currentText())


class FlashcardPage(QWidget):
    def __init__(self, db: Database):
        super().__init__()
        self.db = db
        self.queue = []
        self.current = None
        self.revealed = False
        self.session_start = None
        self.session_count = 0
        self.session_good = 0

        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 20, 24, 20)
        lay.setSpacing(12)
        lay.addWidget(label("Akademik Kelime & Aralıklı Tekrar (SM-2)", "h1"))

        bar = QHBoxLayout()
        self.tag_cb = QComboBox()
        self.tag_cb.addItem("Tüm etiketler", None)
        for t in EXAM_TAGS:
            self.tag_cb.addItem(t, t)
        self.pos_cb = QComboBox()
        self.pos_cb.addItem("Tüm türler", None)
        for p in POS_TYPES:
            self.pos_cb.addItem(p, p)
        self.search = QLineEdit()
        self.search.setPlaceholderText("Ara: kelime, Türkçe anlam veya eş anlamlı…")
        self.search.setClearButtonEnabled(True)
        bar.addWidget(label("Etiket:"))
        bar.addWidget(self.tag_cb)
        bar.addWidget(label("Tür:"))
        bar.addWidget(self.pos_cb)
        bar.addWidget(self.search, 1)
        lay.addLayout(bar)
        self.tag_cb.currentIndexChanged.connect(self._filters_changed)
        self.pos_cb.currentIndexChanged.connect(self._filters_changed)
        self.search.textChanged.connect(self._filters_changed)

        self.tabs = QTabWidget()
        lay.addWidget(self.tabs, 1)
        self.tabs.addTab(self._build_study(), "Tekrar Kartları")
        self.tabs.addTab(self._build_list(), "Kelime Listesi")
        self.tabs.currentChanged.connect(lambda _: self._filters_changed())

    # --------------------------------------------------------------- study
    def _build_study(self):
        w = QWidget()
        self.study_tab = w
        v = QVBoxLayout(w)
        v.setContentsMargins(16, 16, 16, 16)
        top = QHBoxLayout()
        self.remaining_lbl = label("", "muted")
        self.include_all = QCheckBox("Vadesi gelmeyen kartları da çalış (erken tekrar)")
        self.include_all.toggled.connect(lambda _: self.load_queue())
        top.addWidget(self.remaining_lbl)
        top.addStretch()
        top.addWidget(self.include_all)
        top.addWidget(button("Yenile", None, self.load_queue))
        v.addLayout(top)

        card = QFrame()
        card.setObjectName("card")
        card.setMinimumHeight(330)
        c = QVBoxLayout(card)
        c.setContentsMargins(30, 24, 30, 24)
        c.setSpacing(10)
        self.meta_lbl = label("", "muted")
        self.meta_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.word_lbl = label("", "bigword")
        self.word_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.word_lbl.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.back_lbl = label("", wrap=True)
        self.back_lbl.setTextFormat(Qt.TextFormat.RichText)
        self.back_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        c.addWidget(self.meta_lbl)
        c.addStretch()
        c.addWidget(self.word_lbl)
        c.addSpacing(8)
        c.addWidget(self.back_lbl)
        c.addStretch()
        v.addWidget(card, 1)

        self.reveal_btn = button("Anlamı Göster  (Space)", "primary", self.reveal)
        self.reveal_btn.setMinimumHeight(44)
        v.addWidget(self.reveal_btn)
        g = QHBoxLayout()
        self.grade_btns = []
        for i, (q, text) in enumerate(GRADE_BUTTONS):
            b = button(text, f"g{q}", lambda _=False, q=q: self.grade(q))
            b.setMinimumHeight(52)
            b.setToolTip(f"Kısayol: {i + 1}")
            g.addWidget(b)
            self.grade_btns.append((q, text, b))
        v.addLayout(g)
        v.addWidget(label("Kısayollar: Space = anlamı göster • 1 = Unuttum • 2 = Zorlandım • "
                          "3 = İyi • 4 = Çok Kolay", "muted"))

        ctx = Qt.ShortcutContext.WidgetWithChildrenShortcut
        QShortcut(QKeySequence("Space"), w, self.reveal, context=ctx)
        for i, (q, _) in enumerate(GRADE_BUTTONS):
            QShortcut(QKeySequence(str(i + 1)), w, lambda q=q: self.grade(q), context=ctx)
        return w

    def load_queue(self):
        tag, pos = self.tag_cb.currentData(), self.pos_cb.currentData()
        text = self.search.text().strip().lower()
        if self.include_all.isChecked():
            rows = list(self.db.search_words("", tag, pos))
            random.shuffle(rows)
            rows.sort(key=lambda r: r["due_date"])
        else:
            rows = list(self.db.due_words(tag, pos))
        if text:
            rows = [r for r in rows if text in r["word"].lower() or text in r["meaning_tr"].lower()
                    or text in r["synonyms"].lower()]
        self.queue = [dict(r) for r in rows]
        self.next_card()

    def next_card(self):
        self.revealed = False
        self.current = self.queue[0] if self.queue else None
        for _, _, b in self.grade_btns:
            b.setEnabled(False)
        if not self.current:
            self.meta_lbl.setText("")
            self.word_lbl.setText("🎉")
            self.back_lbl.setText(
                "<span style='font-size:14pt'>Bu filtre için tekrar bekleyen kart yok.</span><br>"
                "<span style='color:#9aa5b8'>Yeni kelime ekleyebilir veya 'erken tekrar' seçeneğini "
                "açabilirsin.</span>")
            self.reveal_btn.setEnabled(False)
            self.remaining_lbl.setText("Kalan kart: 0")
            return
        w = self.current
        self.reveal_btn.setEnabled(True)
        self.remaining_lbl.setText(f"Kalan kart: {len(self.queue)}   •   Bugün tekrar edilen: "
                                   f"{self.db.reviews_today()}")
        self.meta_lbl.setText(f"{w['tag']}   •   tekrar #{w['repetitions']}   •   "
                              f"kolaylık {w['easiness']:.2f}")
        self.word_lbl.setText(w["word"])
        self.back_lbl.setText(f"<span style='color:#9aa5b8;font-size:13pt'><i>{html.escape(w['pos'])}</i></span>")
        self.study_tab.setFocus()

    def reveal(self):
        if not self.current or self.revealed:
            return
        self.revealed = True
        w = self.current
        e = html.escape
        parts = [f"<span style='color:#9aa5b8;font-size:13pt'><i>{e(w['pos'])}</i></span>",
                 f"<p style='font-size:20pt;color:#f6c445;font-weight:700'>{e(w['meaning_tr'])}</p>"]
        if w["synonyms"]:
            parts.append(f"<p style='font-size:13pt'><b>Synonyms:</b> {e(w['synonyms'])}</p>")
        if w["example"]:
            ex = e(w["example"])
            ex = re.sub(rf"(?i)\b({re.escape(e(w['word']))}\w*)", r"<b style='color:#63b3ed'>\1</b>", ex)
            parts.append(f"<p style='font-size:13pt;color:#d5dbe5'><i>“{ex}”</i></p>")
        self.back_lbl.setText("".join(parts))
        prev = preview_intervals(w["easiness"], w["interval"], w["repetitions"])
        for q, text, b in self.grade_btns:
            b.setText(f"{text}\n({prev[q]} gün sonra)")
            b.setEnabled(True)
        self.reveal_btn.setEnabled(False)

    def grade(self, quality):
        if not self.current or not self.revealed:
            return
        w = self.current
        res = sm2(quality, w["easiness"], w["interval"], w["repetitions"])
        self.db.save_review(w["id"], quality, res.easiness, res.interval, res.repetitions, res.due_date)
        if self.session_start is None:
            self.session_start = time.time()
        self.session_count += 1
        self.session_good += quality >= 3
        self.queue.pop(0)
        if quality < 3:  # unutulan kart oturum sonunda tekrar gelir
            w.update(easiness=res.easiness, interval=res.interval, repetitions=res.repetitions)
            self.queue.append(w)
        for q, text, b in self.grade_btns:
            b.setText(text)
        self.next_card()

    def leave(self):
        """Sayfadan çıkarken kelime tekrar oturumunu study_logs'a yazar."""
        if self.session_count:
            dur = int(time.time() - self.session_start)
            self.db.add_study_log("flashcards", self.tag_cb.currentData(), self.session_count,
                                  self.session_good, self.session_count - self.session_good, 0,
                                  self.session_good * 100 / self.session_count, dur, {})
        self.session_start, self.session_count, self.session_good = None, 0, 0

    # ---------------------------------------------------------------- list
    def _build_list(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(12, 12, 12, 12)
        self.table = make_table(["Kelime", "Tür", "Türkçe Anlam", "Eş Anlamlılar", "Etiket",
                                 "Sonraki Tekrar"])
        self.table.doubleClicked.connect(lambda _: self.edit_selected())
        v.addWidget(self.table, 1)
        h = QHBoxLayout()
        self.count_lbl = label("", "muted")
        h.addWidget(self.count_lbl)
        h.addStretch()
        h.addWidget(button("Yeni Kelime", "primary", self.add_word))
        h.addWidget(button("Düzenle", None, self.edit_selected))
        h.addWidget(button("Sil", "danger", self.delete_selected))
        v.addLayout(h)
        return w

    def load_list(self):
        rows = self.db.search_words(self.search.text().strip(), self.tag_cb.currentData(),
                                    self.pos_cb.currentData())
        self._rows = {r["id"]: r for r in rows}
        fill_table(self.table, [(r["word"], r["pos"], r["meaning_tr"], r["synonyms"], r["tag"],
                                 r["due_date"]) for r in rows], [r["id"] for r in rows])
        self.count_lbl.setText(f"{len(rows)} kelime")

    def _selected_id(self):
        r = self.table.currentRow()
        return None if r < 0 else self.table.item(r, 0).data(Qt.ItemDataRole.UserRole)

    def add_word(self):
        d = WordDialog(self)
        if d.exec() and d.values()["word"]:
            v = d.values()
            self.db.add_word(v["word"], v["pos"], v["meaning_tr"], v["synonyms"], v["example"], v["tag"])
            self.load_list()

    def edit_selected(self):
        wid = self._selected_id()
        if wid is None:
            return
        d = WordDialog(self, self._rows[wid])
        if d.exec() and d.values()["word"]:
            try:
                self.db.update_word(wid, **d.values())
            except Exception as e:  # noqa: BLE001
                QMessageBox.warning(self, "Hata", str(e))
            self.load_list()

    def delete_selected(self):
        wid = self._selected_id()
        if wid is None:
            return
        if QMessageBox.question(self, "Sil", f"'{self._rows[wid]['word']}' silinsin mi?") \
                == QMessageBox.StandardButton.Yes:
            self.db.delete_word(wid)
            self.load_list()

    def _filters_changed(self):
        if self.tabs.currentIndex() == 0:
            self.load_queue()
        else:
            self.load_list()

    def refresh(self):
        self._filters_changed()


# ===================================================================== Quiz
class QuizPage(QWidget):
    def __init__(self, db: Database):
        super().__init__()
        self.db = db
        self.passage_cache = {}
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 20, 24, 20)
        lay.addWidget(label("Soru Çözümü ve Deneme Sınavı", "h1"))
        self.stack = QStackedWidget()
        lay.addWidget(self.stack, 1)
        self.stack.addWidget(self._build_setup())
        self.stack.addWidget(self._build_question())
        self.stack.addWidget(self._build_result())

    # --------------------------------------------------------------- setup
    def _build_setup(self):
        w = QFrame()
        w.setObjectName("panel")
        v = QVBoxLayout(w)
        v.setContentsMargins(24, 20, 24, 20)
        form = QFormLayout()
        form.setSpacing(12)
        self.exam_cb = exam_filter_combo()
        self.cat_cb = category_combo()
        self.count_spin = QSpinBox()
        self.count_spin.setRange(1, 200)
        self.count_spin.setValue(20)
        self.minutes_spin = QSpinBox()
        self.minutes_spin.setRange(1, 240)
        self.minutes_spin.setValue(25)
        self.minutes_spin.setSuffix(" dk")
        self.include_passages = QCheckBox("Okuma parçasına bağlı soruları da dahil et")
        form.addRow("Sınav türü:", self.exam_cb)
        form.addRow("Kategori:", self.cat_cb)
        form.addRow("Soru sayısı:", self.count_spin)
        form.addRow("Deneme süresi:", self.minutes_spin)
        form.addRow("", self.include_passages)
        v.addLayout(form)

        v.addSpacing(10)
        v.addWidget(label("Mod", "h2"))
        self.mode_group = QButtonGroup(self)
        modes = [("practice", "Alıştırma Modu — şık işaretlenince anında geri bildirim ve Türkçe çözüm"),
                 ("exam", "Süreli Deneme Modu — geri sayım, bitişte net ve kategori analizi"),
                 ("wrong_review", "Yanlışlarım / Tekrar Çöz — havuzdaki soruları yeniden çöz "
                                  "(doğru çözülen havuzdan çıkar)")]
        self.mode_btns = {}
        for i, (key, text) in enumerate(modes):
            rb = QRadioButton(text)
            self.mode_group.addButton(rb, i)
            self.mode_btns[key] = rb
            v.addWidget(rb)
        self.mode_btns["practice"].setChecked(True)
        self.pool_lbl = label("", "muted")
        v.addWidget(self.pool_lbl)
        v.addWidget(label("Bilgi: YÖKDİL ve YDS soruları 5 şıklı (A–E), TOEFL soruları 4 şıklıdır "
                          "(A–D). YDS/YÖKDİL'de yanlış cevaplar doğruları götürmez.", "muted", True))
        v.addStretch()
        start = button("Başla", "primary", self.start)
        start.setMinimumHeight(46)
        v.addWidget(start)
        return w

    def refresh(self):
        if self.stack.currentIndex() == 0:
            self.pool_lbl.setText(f"Veritabanında {self.db.stats()['total_questions']} soru, "
                                  f"Yanlışlarım havuzunda {len(self.db.wrong_questions())} soru var.")

    def start(self):
        exam, cat = self.exam_cb.currentData(), self.cat_cb.currentData()
        n = self.count_spin.value()
        self.mode = next(k for k, rb in self.mode_btns.items() if rb.isChecked())
        if self.mode == "wrong_review":
            qs = list(self.db.wrong_questions(exam, cat))[:n]
            random.shuffle(qs)
        else:
            qs = self.db.get_questions(exam, cat, n, exclude_passage=not self.include_passages.isChecked())
        if not qs:
            QMessageBox.information(self, "Soru yok", "Seçilen filtrelere uygun soru bulunamadı.")
            return
        self.qs = [dict(q) for q in qs]
        self.answers = {}
        self.idx = 0
        self.start_time = time.time()
        self.exam_label = self.exam_cb.currentText() if exam else "Karışık"
        if self.mode == "exam":
            self.remaining = self.minutes_spin.value() * 60
            self.timer_lbl.setText(fmt_secs(self.remaining))
            self.timer_lbl.show()
            self.timer.start(1000)
        else:
            self.timer_lbl.hide()
        self.stack.setCurrentIndex(1)
        self.show_question()

    # ------------------------------------------------------------ question
    def _build_question(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 8, 0, 0)
        head = QHBoxLayout()
        self.q_header = label("", "h2")
        self.timer_lbl = label("", "timer")
        head.addWidget(self.q_header)
        head.addStretch()
        head.addWidget(self.timer_lbl)
        v.addLayout(head)
        self.progress = QProgressBar()
        self.progress.setTextVisible(False)
        self.progress.setMaximumHeight(8)
        v.addWidget(self.progress)

        self.q_split = QSplitter(Qt.Orientation.Horizontal)
        self.passage_view = QTextBrowser()
        self.passage_view.setMinimumWidth(300)
        self.q_split.addWidget(self.passage_view)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        inner = QWidget()
        iv = QVBoxLayout(inner)
        iv.setSpacing(12)
        self.stem_lbl = label("", wrap=True)
        self.stem_lbl.setStyleSheet("font-size: 13pt; line-height: 140%;")
        self.stem_lbl.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        iv.addWidget(self.stem_lbl)
        self.options = OptionGroup()
        self.options.chosen.connect(self.on_option)
        iv.addWidget(self.options)
        self.feedback = label("", "feedback", True)
        self.feedback.setTextFormat(Qt.TextFormat.RichText)
        iv.addWidget(self.feedback)
        iv.addStretch()
        scroll.setWidget(inner)
        self.q_split.addWidget(scroll)
        self.q_split.setSizes([450, 650])
        v.addWidget(self.q_split, 1)

        nav = QHBoxLayout()
        self.prev_btn = button("◀ Önceki", None, lambda: self.goto(self.idx - 1))
        self.next_btn = button("Sonraki ▶", "primary", self._next_or_finish)
        self.finish_btn = button("Bitir", "danger", self.confirm_finish)
        self.answered_lbl = label("", "muted")
        nav.addWidget(self.prev_btn)
        nav.addWidget(self.answered_lbl)
        nav.addStretch()
        nav.addWidget(self.finish_btn)
        nav.addWidget(self.next_btn)
        v.addLayout(nav)
        return w

    def _passage(self, pid):
        if pid not in self.passage_cache:
            row = self.db._one("SELECT * FROM passages WHERE id=?", (pid,))
            self.passage_cache[pid] = row
        return self.passage_cache[pid]

    def show_question(self):
        q = self.qs[self.idx]
        total = len(self.qs)
        mode_name = {"practice": "Alıştırma", "exam": "Deneme", "wrong_review": "Yanlış Tekrarı"}[self.mode]
        self.q_header.setText(f"{mode_name}  •  Soru {self.idx + 1}/{total}  •  {q['exam_type']}  •  "
                              f"{CATEGORY_TR.get(q['category'], q['category'])}")
        self.progress.setMaximum(total)
        self.progress.setValue(self.idx + 1)
        if q["passage_id"]:
            p = self._passage(q["passage_id"])
            self.passage_view.setHtml(f"<h3>{html.escape(p['title'])}</h3>" +
                                      "".join(f"<p style='font-size:12pt;line-height:150%'>{html.escape(par)}</p>"
                                              for par in p["body"].split("\n\n")))
            self.passage_view.show()
        else:
            self.passage_view.hide()
        self.stem_lbl.setText(q["stem"])
        self.options.set_question(q)
        chosen = self.answers.get(self.idx)
        if self.mode == "exam":
            self.feedback.hide()
            self.options.show_selected(chosen)
        elif chosen is not None:
            self.options.show_result(chosen, q["correct"])
            self.feedback.setText(feedback_html(chosen, q))
            self.feedback.show()
        else:
            self.feedback.hide()
        self.prev_btn.setEnabled(self.idx > 0)
        last = self.idx == total - 1
        self.next_btn.setText("Sonuçları Gör ✔" if last else "Sonraki ▶")
        self.answered_lbl.setText(f"Cevaplanan: {len(self.answers)}/{total}")

    def on_option(self, letter):
        q = self.qs[self.idx]
        if LETTERS.index(letter) >= option_count(q["exam_type"]):
            return
        if self.mode == "exam":
            # Aynı şıkka tekrar tıklamak işareti kaldırır (boş bırakma).
            if self.answers.get(self.idx) == letter:
                self.answers.pop(self.idx)
            else:
                self.answers[self.idx] = letter
            self.options.show_selected(self.answers.get(self.idx))
            self.answered_lbl.setText(f"Cevaplanan: {len(self.answers)}/{len(self.qs)}")
            return
        if self.idx in self.answers:
            return
        self.answers[self.idx] = letter
        self.db.record_attempt(q["id"], letter, letter == q["correct"], self.mode)
        self.show_question()

    def goto(self, i):
        if 0 <= i < len(self.qs):
            self.idx = i
            self.show_question()

    def _next_or_finish(self):
        if self.idx == len(self.qs) - 1:
            self.confirm_finish()
        else:
            self.goto(self.idx + 1)

    def confirm_finish(self):
        blank = len(self.qs) - len(self.answers)
        msg = "Bitirmek istiyor musun?" + (f"\n{blank} soru boş." if blank else "")
        if QMessageBox.question(self, "Bitir", msg) == QMessageBox.StandardButton.Yes:
            self.finish()

    def _tick(self):
        self.remaining -= 1
        self.timer_lbl.setText(fmt_secs(self.remaining))
        if self.remaining <= 60:
            self.timer_lbl.setStyleSheet("color:#ff6b6b;")
        if self.remaining <= 0:
            QApplication.beep()
            self.finish()
            QMessageBox.information(self, "Süre doldu", "Deneme süresi doldu; sonuçlar hazırlandı.")

    # -------------------------------------------------------------- result
    def finish(self):
        self.timer.stop()
        self.timer_lbl.setStyleSheet("")
        duration = int(time.time() - self.start_time)
        per_cat = {}
        correct = wrong = blank = 0
        rows_html = []
        for i, q in enumerate(self.qs):
            chosen = self.answers.get(i)
            c = per_cat.setdefault(q["category"], {"total": 0, "correct": 0, "wrong": 0, "blank": 0})
            c["total"] += 1
            if chosen is None:
                status, color = "blank", "#9aa5b8"
                blank += 1
            elif chosen == q["correct"]:
                status, color = "correct", "#38c172"
                correct += 1
            else:
                status, color = "wrong", "#ff6b6b"
                wrong += 1
            c[status] += 1
            if self.mode == "exam":
                self.db.record_attempt(q["id"], chosen, status == "correct", "exam")
            label_tr = {"correct": "Doğru", "wrong": "Yanlış", "blank": "Boş"}[status]
            rows_html.append(
                f"<div style='margin-bottom:14px'><b>{i + 1}. [{html.escape(q['exam_type'])} • "
                f"{CATEGORY_TR.get(q['category'], q['category'])}]</b> "
                f"<span style='color:{color};font-weight:700'>{label_tr}</span> — Senin cevabın: "
                f"<b>{chosen or '–'}</b>, doğru cevap: <b>{q['correct']}</b><br>"
                f"<span style='color:#d5dbe5'>{html.escape(q['stem'][:400])}</span><br>"
                f"<span style='color:#9aa5b8'><i>Çözüm: {html.escape(q['explanation'])}</i></span></div>")
        total = len(self.qs)
        score = correct * 100 / total if total else 0
        self.db.add_study_log(self.mode, self.exam_label, total, correct, wrong, blank, score,
                              duration, {"categories": per_cat})

        self.res_title.setText(f"Puan: {score:.1f} / 100   •   Net: {correct}")
        self.res_summary.setText(
            f"Toplam {total} soru  —  <span style='color:#38c172'><b>{correct} doğru</b></span>, "
            f"<span style='color:#ff6b6b'><b>{wrong} yanlış</b></span>, <b>{blank} boş</b>  •  "
            f"Süre: {fmt_secs(duration)}  •  Mod: {LOG_KIND_TR[self.mode]}<br>"
            f"<span style='color:#9aa5b8'>Yanlış ve boş bırakılan sorular 'Yanlışlarım' havuzuna eklendi.</span>")
        fill_table(self.res_table, [
            (CATEGORY_TR.get(k, k), v["total"], v["correct"], v["wrong"], v["blank"],
             pct(v["correct"], v["total"])) for k, v in sorted(per_cat.items())])
        self.res_review.setHtml("".join(rows_html))
        self.stack.setCurrentIndex(2)

    def _build_result(self):
        w = QWidget()
        v = QVBoxLayout(w)
        self.res_title = label("", "h1")
        self.res_summary = label("", wrap=True)
        self.res_summary.setTextFormat(Qt.TextFormat.RichText)
        v.addWidget(self.res_title)
        v.addWidget(self.res_summary)
        v.addWidget(label("Kategori bazlı başarı", "h2"))
        self.res_table = make_table(["Kategori", "Soru", "Doğru", "Yanlış", "Boş", "Başarı"])
        self.res_table.setMaximumHeight(240)
        v.addWidget(self.res_table)
        v.addWidget(label("Soru soru inceleme", "h2"))
        self.res_review = QTextBrowser()
        v.addWidget(self.res_review, 1)
        h = QHBoxLayout()
        h.addStretch()
        h.addWidget(button("Yeni Oturum", "primary", self._back_to_setup))
        v.addLayout(h)
        return w

    def _back_to_setup(self):
        self.stack.setCurrentIndex(0)
        self.refresh()


# ================================================================== Reading
class ReadingPage(QWidget):
    add_word_requested = pyqtSignal(str, str, str)

    def __init__(self, db: Database):
        super().__init__()
        self.db = db
        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 20, 24, 20)
        top = QHBoxLayout()
        top.addWidget(label("Akademik Okuma & Kelime Yakalama", "h1"))
        top.addStretch()
        top.addWidget(label("Parça:"))
        self.passage_cb = QComboBox()
        self.passage_cb.setMinimumWidth(320)
        self.passage_cb.currentIndexChanged.connect(self.load_passage)
        top.addWidget(self.passage_cb)
        lay.addLayout(top)

        split = QSplitter(Qt.Orientation.Horizontal)
        left = QWidget()
        lv = QVBoxLayout(left)
        lv.setContentsMargins(0, 0, 0, 0)
        self.text = QTextEdit()
        self.text.setReadOnly(True)
        self.text.setStyleSheet("font-size: 13pt;")
        self.text.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.text.customContextMenuRequested.connect(self._context_menu)
        lv.addWidget(self.text, 1)
        h = QHBoxLayout()
        h.addWidget(label("Bir kelime seç (veya sağ tıkla) ve havuza ekle:", "muted"))
        h.addStretch()
        h.addWidget(button("Kelime Havuzuna Ekle", "primary", lambda: self._capture(self.text.textCursor())))
        lv.addLayout(h)
        split.addWidget(left)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        self.q_host = QWidget()
        self.q_lay = QVBoxLayout(self.q_host)
        self.q_lay.setSpacing(18)
        scroll.setWidget(self.q_host)
        split.addWidget(scroll)
        split.setSizes([620, 520])
        lay.addWidget(split, 1)
        self.score_lbl = label("", "muted")
        lay.addWidget(self.score_lbl)

    def refresh(self):
        current = self.passage_cb.currentData()
        self.passage_cb.blockSignals(True)
        self.passage_cb.clear()
        for p in self.db.passages():
            self.passage_cb.addItem(f"{p['title']}  [{p['exam_type']}]", p["id"])
        idx = self.passage_cb.findData(current)
        self.passage_cb.setCurrentIndex(max(0, idx))
        self.passage_cb.blockSignals(False)
        self.load_passage()

    def load_passage(self):
        pid = self.passage_cb.currentData()
        while self.q_lay.count():
            item = self.q_lay.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        if pid is None:
            self.text.setPlainText("Henüz okuma parçası yok.")
            return
        p = self.db._one("SELECT * FROM passages WHERE id=?", (pid,))
        self.passage = dict(p)
        self.text.setPlainText(p["body"])
        self.answered, self.correct = 0, 0
        qs = self.db.passage_questions(pid)
        for i, q in enumerate(qs, start=1):
            self.q_lay.addWidget(self._question_card(i, dict(q)))
        self.q_lay.addStretch()
        self._update_score(len(qs))

    def _question_card(self, num, q):
        f = QFrame()
        f.setObjectName("panel")
        v = QVBoxLayout(f)
        v.setContentsMargins(14, 12, 14, 12)
        stem = label(f"<b>{num}.</b> {html.escape(q['stem'])}", wrap=True)
        stem.setTextFormat(Qt.TextFormat.RichText)
        v.addWidget(stem)
        opts = OptionGroup()
        opts.set_question(q)
        fb = label("", "feedback", True)
        fb.setTextFormat(Qt.TextFormat.RichText)
        fb.hide()
        v.addWidget(opts)
        v.addWidget(fb)
        state = {"done": False}

        def choose(letter):
            if state["done"] or LETTERS.index(letter) >= option_count(q["exam_type"]):
                return
            state["done"] = True
            ok = letter == q["correct"]
            self.db.record_attempt(q["id"], letter, ok, "reading")
            opts.show_result(letter, q["correct"])
            fb.setText(feedback_html(letter, q))
            fb.show()
            self.answered += 1
            self.correct += ok
            self._update_score(self._total)

        opts.chosen.connect(choose)
        return f

    def _update_score(self, total):
        self._total = total
        self.score_lbl.setText(f"Bu parçada: {self.answered}/{total} cevaplandı, {self.correct} doğru.")

    def _context_menu(self, pos):
        cursor = self.text.textCursor()
        if not cursor.hasSelection():
            cursor = self.text.cursorForPosition(pos)
            cursor.select(QTextCursor.SelectionType.WordUnderCursor)
        word = self._clean(cursor.selectedText())
        menu = self.text.createStandardContextMenu()
        menu.addSeparator()
        act = QAction(f"Kelime Havuzuna Ekle: “{word}”" if word else "Kelime Havuzuna Ekle", menu)
        act.setEnabled(bool(word))
        act.triggered.connect(lambda: self._capture(cursor))
        menu.addAction(act)
        menu.exec(self.text.mapToGlobal(pos))

    @staticmethod
    def _clean(s):
        s = s.replace(" ", " ").strip()
        return re.sub(r"^[^\w]+|[^\w]+$", "", s)

    def _capture(self, cursor):
        word = self._clean(cursor.selectedText())
        if not word:
            QMessageBox.information(self, "Kelime seç", "Önce metinden bir kelime veya ifade seç.")
            return
        text = self.text.toPlainText()
        s, e = cursor.selectionStart(), cursor.selectionEnd()
        start = max(text.rfind(ch, 0, s) for ch in ".!?\n") + 1
        ends = [i for i in (text.find(ch, e) for ch in ".!?\n") if i != -1]
        end = (min(ends) + 1) if ends else len(text)
        sentence = " ".join(text[start:end].split())
        if not word.isupper():
            word = word.lower()
        self.add_word_requested.emit(word, sentence, self.passage.get("exam_type", "YÖKDİL-Fen"))


# ================================================================== Writing
WRITING_TASKS = {
    "TOEFL Integrated Writing (20 dk)": ("Integrated", 20 * 60, "Hedef: 150–225 kelime"),
    "TOEFL Academic Discussion (10 dk)": ("Academic Discussion", 10 * 60, "Hedef: en az 100 kelime"),
}
WRITING_PROMPTS = {
    "Integrated": [
        ("Four-day work week",
         "Reading: A four-day work week increases productivity and employee well-being. "
         "Lecture: The professor challenges each point, citing customer-service gaps, compressed "
         "workloads and limited evidence outside office jobs. Summarize the lecture's points and "
         "explain how they cast doubt on the reading."),
        ("Electric vehicles and emissions",
         "Reading: Electric vehicles eliminate transport emissions. Lecture: The professor argues that "
         "battery production, electricity sources and vehicle lifespan complicate this claim. Explain "
         "how the lecture challenges the reading."),
        ("Bees and pesticides",
         "Reading: Banning neonicotinoid pesticides will reverse bee population decline. Lecture: The "
         "professor points to parasites, habitat loss and economic costs of alternatives. Summarize "
         "the lecture and relate it to the reading."),
    ],
    "Academic Discussion": [
        ("Online vs. in-person learning",
         "Professor: Some argue universities should move most courses online. Do you think online "
         "learning can fully replace in-person classes? Why or why not?"),
        ("Funding space exploration",
         "Professor: Governments spend billions on space exploration. Should this money instead be used "
         "to solve problems on Earth? Explain your view."),
        ("Social media and young people",
         "Professor: Should schools teach students how to use social media responsibly, or is this the "
         "responsibility of parents? Support your opinion."),
    ],
}


class WritingPage(QWidget):
    def __init__(self, db: Database):
        super().__init__()
        self.db = db
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 20, 24, 20)
        lay.addWidget(label("TOEFL Writing & Kronometre", "h1"))
        split = QSplitter(Qt.Orientation.Horizontal)
        lay.addWidget(split, 1)

        left = QWidget()
        v = QVBoxLayout(left)
        v.setContentsMargins(0, 0, 8, 0)
        row = QHBoxLayout()
        self.task_cb = QComboBox()
        self.task_cb.addItems(list(WRITING_TASKS))
        self.task_cb.currentIndexChanged.connect(self.reset_timer)
        row.addWidget(label("Görev:"))
        row.addWidget(self.task_cb, 1)
        row.addWidget(button("Rastgele Konu", None, self.random_prompt))
        v.addLayout(row)
        self.topic = QLineEdit()
        self.topic.setPlaceholderText("Konu başlığı (örn. Four-day work week)")
        v.addWidget(self.topic)
        self.prompt_lbl = label("", "muted", True)
        v.addWidget(self.prompt_lbl)

        tbar = QHBoxLayout()
        self.timer_lbl = label("20:00", "timer")
        self.start_btn = button("Başlat", "primary", self.toggle_timer)
        tbar.addWidget(self.timer_lbl)
        tbar.addWidget(self.start_btn)
        tbar.addWidget(button("Sıfırla", None, self.reset_timer))
        tbar.addStretch()
        self.wc_lbl = label("0 kelime", "h2")
        self.target_lbl = label("", "muted")
        tbar.addWidget(self.wc_lbl)
        tbar.addWidget(self.target_lbl)
        v.addLayout(tbar)
        self.editor = QPlainTextEdit()
        self.editor.setPlaceholderText("Yazmaya başla… (Kronometre ilk tuşta otomatik başlar)")
        self.editor.setStyleSheet("font-size: 12.5pt;")
        self.editor.textChanged.connect(self._text_changed)
        v.addWidget(self.editor, 1)
        sv = QHBoxLayout()
        sv.addStretch()
        sv.addWidget(button("Temizle", None, self._clear_editor))
        sv.addWidget(button("Kaydet", "primary", self.save))
        v.addLayout(sv)
        split.addWidget(left)

        right = QWidget()
        rv = QVBoxLayout(right)
        rv.setContentsMargins(8, 0, 0, 0)
        rv.addWidget(label("Geçmiş Yazılar", "h2"))
        self.hist = make_table(["Tarih", "Görev", "Konu", "Kelime", "Süre"])
        self.hist.itemSelectionChanged.connect(self._show_selected)
        rv.addWidget(self.hist, 1)
        self.viewer = QTextBrowser()
        rv.addWidget(self.viewer, 1)
        hb = QHBoxLayout()
        hb.addStretch()
        hb.addWidget(button("Seçili Yazıyı Sil", "danger", self._delete_selected))
        rv.addLayout(hb)
        split.addWidget(right)
        split.setSizes([700, 450])
        self.reset_timer()

    def _task(self):
        return WRITING_TASKS[self.task_cb.currentText()]

    def random_prompt(self):
        kind = self._task()[0]
        title, prompt = random.choice(WRITING_PROMPTS[kind])
        self.topic.setText(title)
        self.prompt_lbl.setText(prompt)

    def reset_timer(self):
        self.timer.stop()
        kind, total, target = self._task()
        self.total = total
        self.remaining = total
        self.timer_lbl.setText(fmt_secs(total))
        self.timer_lbl.setStyleSheet("")
        self.start_btn.setText("Başlat")
        self.target_lbl.setText(target)

    def toggle_timer(self):
        if self.timer.isActive():
            self.timer.stop()
            self.start_btn.setText("Devam")
        elif self.remaining > 0:
            self.timer.start(1000)
            self.start_btn.setText("Duraklat")

    def _tick(self):
        self.remaining -= 1
        self.timer_lbl.setText(fmt_secs(self.remaining))
        if self.remaining <= 60:
            self.timer_lbl.setStyleSheet("color:#ff6b6b;")
        if self.remaining <= 0:
            self.timer.stop()
            self.start_btn.setText("Süre doldu")
            QApplication.beep()
            QMessageBox.information(self, "Süre doldu", "Süre doldu! Yazını kaydedebilirsin.")

    @staticmethod
    def count_words(text):
        return len(re.findall(r"[A-Za-zÀ-ÿĞğİıŞşÇçÖöÜü0-9]+(?:['’-][A-Za-zÀ-ÿĞğİıŞşÇçÖöÜü0-9]+)*", text))

    def _text_changed(self):
        n = self.count_words(self.editor.toPlainText())
        self.wc_lbl.setText(f"{n} kelime")
        if not self.timer.isActive() and self.remaining == self.total and n > 0:
            self.toggle_timer()

    def _clear_editor(self):
        if self.editor.toPlainText().strip() and QMessageBox.question(
                self, "Temizle", "Metin silinsin mi?") != QMessageBox.StandardButton.Yes:
            return
        self.editor.clear()
        self.reset_timer()

    def save(self):
        text = self.editor.toPlainText().strip()
        topic = self.topic.text().strip() or "Konusuz"
        if not text:
            QMessageBox.warning(self, "Boş metin", "Kaydedilecek bir metin yok.")
            return
        self.timer.stop()
        kind = self._task()[0]
        elapsed = self.total - self.remaining
        self.db.add_writing(kind, topic, text, self.count_words(text), elapsed)
        QMessageBox.information(self, "Kaydedildi",
                                f"Yazı kaydedildi ({self.count_words(text)} kelime, {fmt_secs(elapsed)}).")
        self.editor.blockSignals(True)
        self.editor.clear()
        self.editor.blockSignals(False)
        self.wc_lbl.setText("0 kelime")
        self.reset_timer()
        self.refresh()

    def refresh(self):
        rows = self.db.writings()
        self._writings = {r["id"]: r for r in rows}
        fill_table(self.hist, [(r["created_at"][:16], r["task_type"], r["topic"], r["word_count"],
                                fmt_secs(r["duration_sec"])) for r in rows], [r["id"] for r in rows])
        self.viewer.clear()

    def _selected(self):
        r = self.hist.currentRow()
        if r < 0 or not self.hist.item(r, 0):
            return None
        return self._writings.get(self.hist.item(r, 0).data(Qt.ItemDataRole.UserRole))

    def _show_selected(self):
        w = self._selected()
        if not w:
            return
        e = html.escape
        self.viewer.setHtml(
            f"<h3>{e(w['topic'])}</h3><p style='color:#9aa5b8'>{e(w['task_type'])} • {w['created_at']} • "
            f"{w['word_count']} kelime • {fmt_secs(w['duration_sec'])}</p>"
            + "".join(f"<p>{e(p)}</p>" for p in w["content"].split("\n") if p.strip()))

    def _delete_selected(self):
        w = self._selected()
        if w and QMessageBox.question(self, "Sil", f"'{w['topic']}' yazısı silinsin mi?") \
                == QMessageBox.StandardButton.Yes:
            self.db.delete_writing(w["id"])
            self.refresh()


# ============================================================ Data management
class DataPage(QWidget):
    def __init__(self, db: Database):
        super().__init__()
        self.db = db
        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 20, 24, 20)
        lay.addWidget(label("Veri Yönetimi & Toplu İçe Aktarma", "h1"))
        self.tabs = QTabWidget()
        lay.addWidget(self.tabs, 1)
        self.tabs.addTab(self._word_form(), "Yeni Kelime")
        self.tabs.addTab(self._question_form(), "Yeni Soru")
        self.tabs.addTab(self._import_tab(), "Toplu İçe / Dışa Aktarma")

    # ---------------------------------------------------------------- word
    def _word_form(self):
        w = QWidget()
        form = QFormLayout(w)
        form.setContentsMargins(20, 20, 20, 20)
        form.setSpacing(12)
        self.w_hint = label("", "muted", True)
        self.w_word = QLineEdit()
        self.w_pos = QComboBox()
        self.w_pos.addItems(POS_TYPES)
        self.w_meaning = QLineEdit()
        self.w_syn = QLineEdit()
        self.w_syn.setPlaceholderText("virgülle ayır: confirm, verify, …")
        self.w_example = QPlainTextEdit()
        self.w_example.setFixedHeight(90)
        self.w_tag = QComboBox()
        self.w_tag.addItems(EXAM_TAGS)
        form.addRow(self.w_hint)
        form.addRow("İngilizce kelime *:", self.w_word)
        form.addRow("Kelime türü:", self.w_pos)
        form.addRow("Türkçe anlamı *:", self.w_meaning)
        form.addRow("Eş anlamlılar:", self.w_syn)
        form.addRow("Akademik örnek cümle:", self.w_example)
        form.addRow("Sınav etiketi:", self.w_tag)
        h = QHBoxLayout()
        h.addStretch()
        h.addWidget(button("Temizle", None, self._clear_word))
        h.addWidget(button("Kelimeyi Kaydet", "primary", self._save_word))
        form.addRow(h)
        return w

    def prefill_word(self, word, sentence, tag):
        self.tabs.setCurrentIndex(0)
        self._clear_word()
        self.w_word.setText(word)
        self.w_example.setPlainText(sentence)
        if tag in EXAM_TAGS:
            self.w_tag.setCurrentText(tag)
        self.w_hint.setText("📖 Okuma parçasından aktarıldı. Türkçe anlamı ve türünü doldurup kaydet.")
        self.w_meaning.setFocus()

    def _clear_word(self):
        for e in (self.w_word, self.w_meaning, self.w_syn):
            e.clear()
        self.w_example.clear()
        self.w_hint.setText("")

    def _save_word(self):
        if not self.w_word.text().strip() or not self.w_meaning.text().strip():
            QMessageBox.warning(self, "Eksik bilgi", "Kelime ve Türkçe anlam zorunludur.")
            return
        self.db.add_word(self.w_word.text(), self.w_pos.currentText(), self.w_meaning.text(),
                         self.w_syn.text(), self.w_example.toPlainText(), self.w_tag.currentText())
        QMessageBox.information(self, "Kaydedildi",
                                f"'{self.w_word.text().strip()}' kelime havuzuna eklendi.")
        self._clear_word()

    # ------------------------------------------------------------ question
    def _question_form(self):
        w = QWidget()
        form = QFormLayout(w)
        form.setContentsMargins(20, 20, 20, 20)
        form.setSpacing(10)
        self.q_exam = QComboBox()
        self.q_exam.addItems(EXAM_TAGS)
        self.q_exam.currentTextChanged.connect(self._exam_changed)
        self.q_cat = category_combo(with_all=False)
        self.q_stem = QPlainTextEdit()
        self.q_stem.setPlaceholderText("Soru kökü (boşluk için ---- kullan)")
        self.q_stem.setFixedHeight(90)
        self.q_opts = [QLineEdit() for _ in LETTERS]
        self.q_correct = QComboBox()
        self.q_expl = QPlainTextEdit()
        self.q_expl.setPlaceholderText("Türkçe detaylı çözüm açıklaması")
        self.q_expl.setFixedHeight(80)
        form.addRow("Sınav türü:", self.q_exam)
        form.addRow("Kategori:", self.q_cat)
        form.addRow("Soru kökü *:", self.q_stem)
        for L, e in zip(LETTERS, self.q_opts):
            form.addRow(f"Şık {L}:", e)
        form.addRow("Doğru cevap:", self.q_correct)
        form.addRow("Çözüm açıklaması:", self.q_expl)
        h = QHBoxLayout()
        h.addStretch()
        h.addWidget(button("Soruyu Kaydet", "primary", self._save_question))
        form.addRow(h)
        self._exam_changed(self.q_exam.currentText())
        return w

    def _exam_changed(self, exam):
        n = option_count(exam)
        self.q_opts[4].setEnabled(n == 5)
        self.q_opts[4].setPlaceholderText("" if n == 5 else "TOEFL: 4 şık (E kullanılmaz)")
        cur = self.q_correct.currentText()
        self.q_correct.clear()
        self.q_correct.addItems(list(LETTERS[:n]))
        if cur and cur in LETTERS[:n]:
            self.q_correct.setCurrentText(cur)

    def _save_question(self):
        try:
            if not self.q_stem.toPlainText().strip():
                raise ValueError("Soru kökü boş olamaz.")
            self.db.add_question(self.q_exam.currentText(), self.q_cat.currentData(),
                                 self.q_stem.toPlainText(), [e.text() for e in self.q_opts],
                                 self.q_correct.currentText(), self.q_expl.toPlainText())
        except ValueError as e:
            QMessageBox.warning(self, "Eksik bilgi", str(e))
            return
        QMessageBox.information(self, "Kaydedildi", "Soru eklendi.")
        self.q_stem.clear()
        self.q_expl.clear()
        for e in self.q_opts:
            e.clear()

    # -------------------------------------------------------------- import
    def _import_tab(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(20, 20, 20, 20)
        grid = QGridLayout()
        grid.addWidget(label("Kelimeler", "h2"), 0, 0)
        grid.addWidget(button("CSV / JSON'dan Kelime İçe Aktar", "primary", lambda: self._import("words")), 1, 0)
        grid.addWidget(button("Örnek Kelime Şablonu Dışa Aktar", None, lambda: self._export("words")), 2, 0)
        grid.addWidget(label("Sorular", "h2"), 0, 1)
        grid.addWidget(button("CSV / JSON'dan Soru İçe Aktar", "primary", lambda: self._import("questions")), 1, 1)
        grid.addWidget(button("Örnek Soru Şablonu Dışa Aktar", None, lambda: self._export("questions")), 2, 1)
        v.addLayout(grid)
        info = label(
            f"<b>Kelime sütunları:</b> {', '.join(importers.WORD_FIELDS)}<br>"
            f"&nbsp;&nbsp;pos: {', '.join(POS_TYPES)}<br>"
            f"&nbsp;&nbsp;tag: {', '.join(EXAM_TAGS)}<br><br>"
            f"<b>Soru sütunları:</b> {', '.join(importers.QUESTION_FIELDS)}<br>"
            f"&nbsp;&nbsp;category: {', '.join(CATEGORIES)}<br>"
            "&nbsp;&nbsp;correct: A–E (TOEFL için A–D; option_e boş bırakılır)<br><br>"
            "CSV dosyaları UTF-8 olmalı; ayırıcı virgül, noktalı virgül veya sekme olabilir. "
            "JSON dosyası nesnelerden oluşan bir liste olmalı. Aynı kelime + etiket tekrar içe "
            "aktarılırsa bilgileri güncellenir (SRS ilerlemesi korunur).", "muted", True)
        info.setTextFormat(Qt.TextFormat.RichText)
        v.addWidget(info)
        v.addWidget(label("İşlem günlüğü", "h2"))
        self.log = QPlainTextEdit()
        self.log.setReadOnly(True)
        v.addWidget(self.log, 1)
        return w

    def _import(self, kind):
        path, _ = QFileDialog.getOpenFileName(self, "Dosya seç", "", "Veri dosyaları (*.csv *.json)")
        if not path:
            return
        try:
            fn = importers.import_words if kind == "words" else importers.import_questions
            added, errors = fn(self.db, path)
        except Exception as e:  # noqa: BLE001
            QMessageBox.critical(self, "İçe aktarma hatası", str(e))
            return
        name = "kelime" if kind == "words" else "soru"
        self.log.appendPlainText(f"[{path}] {added} {name} içe aktarıldı, {len(errors)} hata.")
        for err in errors[:50]:
            self.log.appendPlainText("   " + err)
        QMessageBox.information(self, "Tamamlandı", f"{added} {name} eklendi. Hatalı satır: {len(errors)}")

    def _export(self, kind):
        default = "kelime_sablonu.csv" if kind == "words" else "soru_sablonu.csv"
        path, _ = QFileDialog.getSaveFileName(self, "Şablonu kaydet", default,
                                              "CSV (*.csv);;JSON (*.json)")
        if not path:
            return
        importers.export_template(path, kind)
        self.log.appendPlainText(f"Şablon kaydedildi: {path}")


# =============================================================== MainWindow
class MainWindow(QMainWindow):
    def __init__(self, db: Database):
        super().__init__()
        self.db = db
        self.setWindowTitle("YÖKDİL • YDS • TOEFL Hazırlık")
        self.resize(1320, 860)
        self.setMinimumSize(1000, 680)

        central = QWidget()
        self.setCentralWidget(central)
        h = QHBoxLayout(central)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(0)

        side = QWidget()
        side.setStyleSheet("background:#0b0d12;")
        side.setFixedWidth(230)
        sv = QVBoxLayout(side)
        sv.setContentsMargins(0, 18, 0, 12)
        brand = label("Sınav Hazırlık", "h2")
        brand.setStyleSheet("padding-left:20px; font-size:15pt; color:#63b3ed; background:transparent;")
        sv.addWidget(brand)
        sub = label("YÖKDİL • YDS • TOEFL", "muted")
        sub.setStyleSheet("padding-left:20px; background:transparent;")
        sv.addWidget(sub)
        sv.addSpacing(12)
        self.nav = QListWidget()
        self.nav.setObjectName("nav")
        self.nav.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.nav.setWordWrap(True)
        sv.addWidget(self.nav, 1)
        h.addWidget(side)

        self.stack = QStackedWidget()
        h.addWidget(self.stack, 1)

        self.dashboard = DashboardPage(db)
        self.flash = FlashcardPage(db)
        self.quiz = QuizPage(db)
        self.reading = ReadingPage(db)
        self.writing = WritingPage(db)
        self.data = DataPage(db)
        self.pages = [
            ("İstatistik Paneli", self.dashboard),
            ("Kelime & Tekrar (SRS)", self.flash),
            ("Soru & Deneme", self.quiz),
            ("Akademik Okuma", self.reading),
            ("TOEFL Writing", self.writing),
            ("Veri Yönetimi", self.data),
        ]
        for i, (name, page) in enumerate(self.pages):
            self.nav.addItem(name)
            self.stack.addWidget(page)
            QShortcut(QKeySequence(f"Ctrl+{i + 1}"), self, lambda i=i: self.nav.setCurrentRow(i))
        self._current = None
        self.nav.currentRowChanged.connect(self._switch)
        self.dashboard.go_flashcards.connect(lambda: self.nav.setCurrentRow(1))
        self.dashboard.go_quiz.connect(lambda: self.nav.setCurrentRow(2))
        self.reading.add_word_requested.connect(self._add_word_from_reading)
        self.nav.setCurrentRow(0)

    def _switch(self, row):
        if self._current is not None and hasattr(self._current, "leave"):
            self._current.leave()
        page = self.pages[row][1]
        self._current = page
        self.stack.setCurrentWidget(page)
        if hasattr(page, "refresh"):
            page.refresh()

    def _add_word_from_reading(self, word, sentence, tag):
        self.nav.setCurrentRow(5)
        self.data.prefill_word(word, sentence, tag)

    def closeEvent(self, e):
        if hasattr(self._current, "leave"):
            self._current.leave()
        self.db.close()
        super().closeEvent(e)


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Sınav Hazırlık")
    app.setStyleSheet(STYLE)
    db = Database()
    seed(db)
    win = MainWindow(db)
    win.show()
    # Otomatik test: --smoke-test bayrağıyla birkaç saniye sonra kapanır.
    if "--smoke-test" in sys.argv:
        QTimer.singleShot(2500, win.close)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
