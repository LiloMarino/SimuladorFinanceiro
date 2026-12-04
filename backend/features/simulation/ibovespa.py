"""O Ibovespa como a partida o lê, para a comparação no gráfico do ativo."""

from bisect import bisect_right
from datetime import date

from backend.core import repository
from backend.core.dto.chart import IbovespaPointDTO
from backend.core.enum import IndicatorSeries


def ibovespa_until(simulation_id: int, day: date) -> list[IbovespaPointDTO]:
    """Um ponto por pregão, do começo da série até `day`: o gráfico só mostra o que já aconteceu."""
    history = repository.economic.get_history(IndicatorSeries.IBOV, simulation_id)
    end = bisect_right(history.dates, day)
    return [
        IbovespaPointDTO(date=d, value=float(history.values[d]))
        for d in history.dates[:end]
    ]


def ibovespa_on(simulation_id: int, day: date) -> IbovespaPointDTO | None:
    """O ponto do pregão `day`; nulo quando o índice não fechou nesse dia."""
    value = repository.economic.get_history(
        IndicatorSeries.IBOV, simulation_id
    ).value_on(day)
    return None if value is None else IbovespaPointDTO(date=day, value=float(value))
