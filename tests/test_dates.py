"""Calendário: aritmética de meses nos limites do ano e do tamanho do mês."""

from datetime import date

from backend.core.dates import (
    add_months,
    day_month,
    month_year,
    months_between,
    next_month_start,
    quarter_start,
    short_date,
)


def test_add_months_lands_on_the_last_day_of_a_shorter_month():
    assert add_months(date(2024, 1, 31), 1) == date(2024, 2, 29)
    assert add_months(date(2023, 1, 31), 1) == date(2023, 2, 28)
    assert add_months(date(2024, 5, 31), 1) == date(2024, 6, 30)


def test_add_months_crosses_the_year_in_both_directions():
    assert add_months(date(2024, 11, 15), 3) == date(2025, 2, 15)
    assert add_months(date(2024, 1, 15), -2) == date(2023, 11, 15)
    assert add_months(date(2024, 12, 31), 12) == date(2025, 12, 31)


def test_add_months_subtracting_keeps_the_day_when_the_month_fits_it():
    assert add_months(date(2024, 3, 31), -1) == date(2024, 2, 29)
    assert add_months(date(2024, 1, 15), -6) == date(2023, 7, 15)


def test_add_months_zero_is_the_same_day():
    assert add_months(date(2024, 2, 29), 0) == date(2024, 2, 29)


def test_next_month_start_from_any_day_of_the_month():
    assert next_month_start(date(2024, 1, 1)) == date(2024, 2, 1)
    assert next_month_start(date(2024, 1, 31)) == date(2024, 2, 1)
    assert next_month_start(date(2024, 12, 31)) == date(2025, 1, 1)


def test_months_between_counts_calendar_months_regardless_of_the_day():
    assert months_between(date(2020, 1, 31), date(2020, 7, 1)) == 6
    assert months_between(date(2020, 11, 5), date(2021, 2, 1)) == 3
    assert months_between(date(2020, 3, 15), date(2020, 3, 31)) == 0


def test_months_between_is_negative_when_the_end_comes_first():
    assert months_between(date(2021, 2, 1), date(2020, 11, 5)) == -3


def test_quarter_start():
    assert quarter_start(date(2024, 2, 29)) == date(2024, 1, 1)
    assert quarter_start(date(2024, 12, 31)) == date(2024, 10, 1)


def test_date_formatters_use_the_month_abbreviation():
    day = date(2026, 5, 9)

    assert day_month(day) == "09/05"
    assert month_year(day) == "mai 2026"
    assert short_date(day) == "09 mai 2026"
