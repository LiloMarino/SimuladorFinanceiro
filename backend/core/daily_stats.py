"""O estado diário da nota do jogador: o que o motor grava com o snapshot e as telas de Estatísticas leem."""

from dataclasses import dataclass, fields
from datetime import date
from decimal import Decimal
from typing import NamedTuple


class Balance(NamedTuple):
    """O que o passo do dia lê do snapshot: o patrimônio e o aporte acumulado, como o banco os guarda."""

    day: date
    networth: Decimal
    contribution: Decimal


class DailyPoint(NamedTuple):
    """
    O que as curvas diárias das telas leem de cada dia (cota, queda e retorno): a série de
    todos os dias carrega só estas colunas, e a linha completa fica com o último dia.
    """

    day: date
    quota: Decimal
    drawdown: Decimal | None
    log_return: Decimal | None


class MonthClose(NamedTuple):
    """A última linha de cada mês civil de um jogador: o retorno do mês, o CDI do mês e a nota."""

    day: date
    month: date | None
    month_value: Decimal
    month_cdi: Decimal
    score: Decimal | None


@dataclass(frozen=True, slots=True)
class DailyStats:
    """
    Uma linha por jogador e dia: o estado da caminhada da nota até o dia (cota, somas
    da volatilidade, meses, CDI e Ibovespa) e os valores do próprio dia.
    """

    day: date
    periods: int
    returns: int
    quota: Decimal
    peak: Decimal
    max_drawdown: Decimal
    underwater: int
    longest_underwater: int
    log_sum: Decimal
    log_squares: Decimal
    excess_sum: Decimal
    downside_sum: Decimal
    month: date | None
    month_value: Decimal
    month_cdi: Decimal
    worst_month: Decimal | None
    months: int
    months_above_cdi: int
    positive_months: int
    cdi_growth: Decimal
    ibov_base: Decimal | None
    ibov_level: Decimal | None
    # O retorno logarítmico e a queda do dia; nulos no primeiro dia e no dia sem rendimento
    log_return: Decimal | None
    drawdown: Decimal | None
    # A nota total do dia; nula antes da amostra mínima de retornos
    score: Decimal | None

    @classmethod
    def from_row(cls, row: object) -> "DailyStats":
        """A linha lida do banco (o model ou uma linha de consulta com as mesmas colunas)."""
        return cls(**{field.name: getattr(row, field.name) for field in fields(cls)})
