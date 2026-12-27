"""O teste de estresse: o banco que atravessa uma recessão inteira com a Basileia em dia."""

from collections.abc import Mapping, Sequence
from datetime import date

from backend.core.dto.bank import BankMonthDTO
from backend.features.banks.rules import BASEL_MINIMUM, RECESSION_MIN_MONTHS
from backend.features.economy.growth import MacroMonth


def ended_recessions(months: Sequence[MacroMonth]) -> list[list[date]]:
    """
    As recessões que já acabaram, cada uma com os meses dela (no dia 1º): meses fechados
    seguidos com o PIB de 12 meses negativo, pelo menos o mínimo deles, até o primeiro mês
    sem PIB negativo.
    """
    recessions: list[list[date]] = []
    streak: list[date] = []
    for month in months:
        if month.growth < 0:
            streak.append(month.month_end.replace(day=1))
            continue
        if len(streak) >= RECESSION_MIN_MONTHS:
            recessions.append(streak)
        streak = []
    return recessions


def withstood(
    recession: Sequence[date], manager_since: date, months: Mapping[date, BankMonthDTO]
) -> bool:
    """Se o banco era do mesmo dono desde antes da recessão e fechou todos os meses dela
    emprestando e com a Basileia no mínimo ou acima."""
    return manager_since < recession[0] and all(
        (closed := months.get(month)) is not None
        and closed.credit > 0
        and closed.basel is not None
        and closed.basel >= BASEL_MINIMUM
        for month in recession
    )
