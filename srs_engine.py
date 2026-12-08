"""SuperMemo-2 (SM-2) aralıklı tekrar algoritması."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

# Arayüzdeki butonlar -> SM-2 kalite puanı
GRADE_BUTTONS = [
    (1, "1 - Unuttum"),
    (3, "3 - Zorlandım"),
    (4, "4 - İyi"),
    (5, "5 - Çok Kolay"),
]
MIN_EASINESS = 1.3


@dataclass
class ReviewResult:
    easiness: float
    interval: int
    repetitions: int
    due_date: str  # ISO (YYYY-MM-DD)


def sm2(quality: int, easiness: float, interval: int, repetitions: int,
        today: date | None = None) -> ReviewResult:
    """SM-2 ile yeni kolaylık faktörü, aralık ve tekrar tarihini hesaplar.

    quality: 0-5 (bu uygulamada 1, 3, 4, 5 kullanılır)
    """
    if not 0 <= quality <= 5:
        raise ValueError("quality 0-5 aralığında olmalı")
    today = today or date.today()

    if quality < 3:
        repetitions = 0
        interval = 1
    else:
        if repetitions == 0:
            interval = 1
        elif repetitions == 1:
            interval = 6
        else:
            interval = max(1, round(interval * easiness))
        repetitions += 1

    easiness = easiness + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    easiness = max(MIN_EASINESS, round(easiness, 3))

    due = today + timedelta(days=interval)
    return ReviewResult(easiness, interval, repetitions, due.isoformat())


def preview_intervals(easiness: float, interval: int, repetitions: int) -> dict[int, int]:
    """Her buton için kaç gün sonra tekrar edileceğini döndürür (buton etiketleri için)."""
    return {q: sm2(q, easiness, interval, repetitions).interval for q, _ in GRADE_BUTTONS}
