"""O histórico patrimonial de uma gestora, montado dos fechamentos dela."""

from datetime import date
from decimal import Decimal

from backend.core import repository
from backend.core.dto.patrimonial_history import PatrimonialHistoryDTO
from backend.core.dto.venture import (
    VentureDayDTO,
)


def patrimonial_history(days: list[VentureDayDTO]) -> list[PatrimonialHistoryDTO]:
    """
    O patrimônio é o PL por cota vezes as cotas; o aporte acumulado soma a variação de cotas
    vezes o PL por cota do dia; a dívida é o empréstimo mais a taxa a pagar. A gestora não
    tem renda variável, renda fixa, caixa nem conta travada: esses totais são zero.
    """
    history: list[PatrimonialHistoryDTO] = []
    contribution = Decimal(0)
    previous_quotas: Decimal | None = None
    for day in days:
        networth = day.nav * day.quotas
        if previous_quotas is None:
            contribution = networth
        else:
            contribution += (day.quotas - previous_quotas) * day.nav
        previous_quotas = day.quotas
        history.append(
            PatrimonialHistoryDTO(
                snapshot_date=day.day,
                total_networth=networth,
                total_equity=Decimal(0),
                total_fixed=Decimal(0),
                total_cash=Decimal(0),
                total_contribution=contribution,
                total_debt=day.loan_debt + day.payable,
                total_locked=Decimal(0),
            )
        )
    return history


def fund_patrimonial_history(
    player_id: int, before: date | None = None, last: int | None = None
) -> list[PatrimonialHistoryDTO]:
    """O histórico da gestora dona da carteira, em ordem de data; com `last`, só os `last` mais recentes antes de `before`."""
    return patrimonial_history(
        repository.venture.days_of_portfolio(player_id, before, last)
    )
