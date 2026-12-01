"""Calendário: aritmética de meses e trimestres sobre `date` e os nomes dos meses em português."""

import calendar
from datetime import date

from backend.core.periods import MONTHS_PER_YEAR

MONTHS_PER_QUARTER = 3

MONTH_NAMES = (
    "janeiro",
    "fevereiro",
    "março",
    "abril",
    "maio",
    "junho",
    "julho",
    "agosto",
    "setembro",
    "outubro",
    "novembro",
    "dezembro",
)

MONTH_ABBREVIATIONS = (
    "jan",
    "fev",
    "mar",
    "abr",
    "mai",
    "jun",
    "jul",
    "ago",
    "set",
    "out",
    "nov",
    "dez",
)


def add_months(day: date, months: int) -> date:
    """Mesmo dia `months` meses depois (antes, se negativo); mês mais curto cai no último dia dele."""
    index = day.month - 1 + months
    year, month = day.year + index // MONTHS_PER_YEAR, index % MONTHS_PER_YEAR + 1
    return date(year, month, min(day.day, calendar.monthrange(year, month)[1]))


def next_month_start(day: date) -> date:
    """O dia 1 do mês seguinte ao de `day`."""
    return add_months(day.replace(day=1), 1)


def months_between(start: date, end: date) -> int:
    """Quantas viradas de mês do calendário passaram de `start` até `end`; negativo se `end` vem antes."""
    return (end.year - start.year) * MONTHS_PER_YEAR + end.month - start.month


def quarter_start(day: date) -> date:
    """O 1º dia do trimestre do calendário de `day`."""
    return date(
        day.year, MONTHS_PER_QUARTER * ((day.month - 1) // MONTHS_PER_QUARTER) + 1, 1
    )


def day_month(day: date) -> str:
    """O dia e o mês em números: 29/05."""
    return f"{day.day:02d}/{day.month:02d}"


def month_year(day: date) -> str:
    """O mês abreviado e o ano: mai 2026."""
    return f"{MONTH_ABBREVIATIONS[day.month - 1]} {day.year}"


def short_date(day: date) -> str:
    """O dia como o jogo escreve: 29 mai 2026."""
    return f"{day.day:02d} {MONTH_ABBREVIATIONS[day.month - 1]} {day.year}"
