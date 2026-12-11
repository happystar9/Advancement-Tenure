from datetime import date, datetime

from app.lib.dossiers.fet_review_window import (
    is_since,
    last_review_start,
    within_fet_window,
)

INTERIM = {"id": 1, "type": "interim", "date_started": date(2022, 9, 1)}
ANNUAL_BEFORE = {"id": 2, "type": "annual", "date_started": date(2021, 9, 1)}
ANNUAL_AFTER = {"id": 3, "type": "annual", "date_started": date(2023, 9, 1)}
TENURE_NOW = {"id": 4, "type": "tenure", "date_started": date(2026, 9, 1)}
OLD_ADVANCEMENT = {"id": 5, "type": "advancement", "date_started": date(2018, 9, 1)}

CATEGORIES = [
    {"id": 10, "label": "Curriculum Vitae"},
    {"id": 11, "label": "MOUs/LOAs"},
    {"id": 12, "label": "Annual Evaluations"},
    {"id": 13, "label": "Action Plan for Faculty (Form E)"},
]


def test_window_starts_at_the_previous_a_and_t_review():
    reviews = [TENURE_NOW, ANNUAL_AFTER, INTERIM, ANNUAL_BEFORE, OLD_ADVANCEMENT]

    assert last_review_start(reviews) == date(2022, 9, 1)


def test_annual_reviews_never_set_the_window():
    assert last_review_start([TENURE_NOW, ANNUAL_AFTER, ANNUAL_BEFORE]) is None


def test_first_a_and_t_review_has_no_limit():
    assert last_review_start([TENURE_NOW]) is None
    assert is_since(date(2001, 1, 1), None) is True


def test_is_since_reads_dates_timestamps_and_iso_text():
    start = date(2022, 9, 1)

    assert is_since(datetime(2022, 9, 1, 8, 30), start) is True
    assert is_since("2022-08-31T23:00:00", start) is False
    assert is_since(None, start) is False


def test_fet_window_drops_older_files_and_reviews_but_keeps_carried_files():
    docs = [
        {"id": "cv-old", "categoryId": 10, "createdAt": datetime(2020, 1, 1)},
        {"id": "cv-new", "categoryId": 10, "createdAt": datetime(2025, 1, 1)},
        {"id": "mou-old", "categoryId": 11, "createdAt": datetime(2019, 1, 1)},
        {"id": "eval-old", "categoryId": 12, "createdAt": datetime(2019, 1, 1)},
        {"id": "plan-old", "categoryId": 13, "createdAt": datetime(2019, 1, 1)},
    ]
    reviews = [TENURE_NOW, ANNUAL_AFTER, INTERIM, ANNUAL_BEFORE, OLD_ADVANCEMENT]

    visible_docs, visible_reviews = within_fet_window(docs, reviews, CATEGORIES)

    assert [doc["id"] for doc in visible_docs] == ["cv-new", "mou-old", "eval-old", "plan-old"]
    assert [review["id"] for review in visible_reviews] == [4, 3, 1, 2]
