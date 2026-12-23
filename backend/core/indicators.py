"""
Taxas dos indexadores (CDI, SELIC, IPCA, Fed Funds) lidas das séries históricas.

As séries guardam o valor como a fonte publica: CDI e SELIC em % ao dia, um valor por
dia útil; IPCA em % ao mês, um valor por mês (datado no dia 1); Fed Funds em % ao ano,
um valor por dia corrido. O IGP-M e a TR também são % ao mês, datados no dia 1; o IVG-R
guarda a variação de cada mês sobre o anterior, em %, e não o número-índice.
"""

from datetime import date, timedelta
from decimal import Decimal

from backend.core import repository
from backend.core.dates import months_between
from backend.core.enum import IndicatorSeries
from backend.core.exceptions.http_exceptions import ConflictError
from backend.core.periods import BUSINESS_DAYS_PER_YEAR
from backend.core.rates import Percent, compose, compound, from_percent, period_rate
from backend.core.utils import business_days_in_month, next_month_turn

IPCA_WINDOW_MONTHS = 12

# Indexadores que a renda fixa usa; a partida só nasce com os três cobertos
RATE_SERIES = (IndicatorSeries.CDI, IndicatorSeries.SELIC, IndicatorSeries.IPCA)

# Meta de inflação do CMN em cada ano; fora da tabela vale a última
INFLATION_TARGETS: dict[int, Decimal] = {
    2000: Decimal("6.0"),
    2001: Decimal("4.0"),
    2002: Decimal("3.5"),
    2003: Decimal("4.0"),
    2004: Decimal("5.5"),
    **dict.fromkeys(range(2005, 2019), Decimal("4.5")),
    2019: Decimal("4.25"),
    2020: Decimal("4.0"),
    2021: Decimal("3.75"),
    2022: Decimal("3.5"),
    2023: Decimal("3.25"),
    2024: Decimal("3.0"),
}
DEFAULT_TARGET = Decimal("3.0")

# Tolerância em pontos acima e abaixo da meta, em cada ano; fora da tabela vale a última
INFLATION_TOLERANCES: dict[int, Decimal] = {
    2000: Decimal("2.0"),
    2001: Decimal("2.0"),
    2002: Decimal("2.0"),
    2003: Decimal("2.5"),
    2004: Decimal("2.5"),
    2005: Decimal("2.5"),
    **dict.fromkeys(range(2006, 2017), Decimal("2.0")),
}
DEFAULT_TOLERANCE = Decimal("1.5")


# Dívida bruta do governo geral no fim de cada ano, em % do PIB (BCB, SGS 13762)
GROSS_DEBT: dict[int, Decimal] = {
    2006: Decimal("55.48"),
    2007: Decimal("56.72"),
    2008: Decimal("55.98"),
    2009: Decimal("59.21"),
    2010: Decimal("51.77"),
    2011: Decimal("51.27"),
    2012: Decimal("53.67"),
    2013: Decimal("51.54"),
    2014: Decimal("56.28"),
    2015: Decimal("65.50"),
    2016: Decimal("69.84"),
    2017: Decimal("73.72"),
    2018: Decimal("75.27"),
    2019: Decimal("74.44"),
    2020: Decimal("86.94"),
    2021: Decimal("77.31"),
    2022: Decimal("71.68"),
    2023: Decimal("73.83"),
    2024: Decimal("76.27"),
    2025: Decimal("78.64"),
}

# Resultado primário do setor público consolidado no ano, em % do PIB; negativo é déficit (BCB, SGS 5793, que publica o déficit como positivo)
PRIMARY_RESULT: dict[int, Decimal] = {
    2002: Decimal("3.19"),
    2003: Decimal("3.24"),
    2004: Decimal("3.69"),
    2005: Decimal("3.74"),
    2006: Decimal("3.15"),
    2007: Decimal("3.24"),
    2008: Decimal("3.33"),
    2009: Decimal("1.94"),
    2010: Decimal("2.62"),
    2011: Decimal("2.94"),
    2012: Decimal("2.18"),
    2013: Decimal("1.71"),
    2014: Decimal("-0.56"),
    2015: Decimal("-1.86"),
    2016: Decimal("-2.48"),
    2017: Decimal("-1.68"),
    2018: Decimal("-1.55"),
    2019: Decimal("-0.84"),
    2020: Decimal("-9.24"),
    2021: Decimal("0.72"),
    2022: Decimal("1.25"),
    2023: Decimal("-2.28"),
    2024: Decimal("-0.40"),
    2025: Decimal("-0.43"),
}

# PIB nominal de cada ano, em R$ bilhões (IBGE, pelo BCB, SGS 4382)
NOMINAL_GDP: dict[int, Decimal] = {
    2000: Decimal("1199.1"),
    2001: Decimal("1315.8"),
    2002: Decimal("1488.8"),
    2003: Decimal("1718.0"),
    2004: Decimal("1957.8"),
    2005: Decimal("2170.6"),
    2006: Decimal("2409.4"),
    2007: Decimal("2720.3"),
    2008: Decimal("3109.8"),
    2009: Decimal("3333.0"),
    2010: Decimal("3885.8"),
    2011: Decimal("4376.4"),
    2012: Decimal("4814.8"),
    2013: Decimal("5331.6"),
    2014: Decimal("5779.0"),
    2015: Decimal("5995.8"),
    2016: Decimal("6269.3"),
    2017: Decimal("6585.5"),
    2018: Decimal("7004.1"),
    2019: Decimal("7389.1"),
    2020: Decimal("7609.6"),
    2021: Decimal("9012.1"),
    2022: Decimal("10079.7"),
    2023: Decimal("10943.3"),
    2024: Decimal("11779.3"),
    2025: Decimal("12738.6"),
}


def index_value_on(
    series: IndicatorSeries, day: date, simulation_id: int | None = None
) -> Percent | None:
    """
    Valor publicado do indexador que vale para o dia útil `day`, na série da partida
    `simulation_id` (sem ela, a da partida ativa).

    Dentro da série, um dia sem valor de CDI/SELIC é dia sem pregão (feriado) e
    devolve None. Depois do fim da série vale o último valor conhecido, como no
    preço das ações. O IPCA vale para todos os dias do mês.
    """
    history = repository.economic.get_history(series, simulation_id)
    if series is IndicatorSeries.IPCA:
        value = history.last_known(day.replace(day=1))
    elif series is IndicatorSeries.FED_FUNDS:
        # O calendário americano não é o do jogo: o dia sem valor segue o último
        value = history.last_known(day)
    elif history.end is not None and day <= history.end:
        value = history.value_on(day)
    else:
        value = history.last_known(day)
    return None if value is None else Percent(value)


def last_known_value(
    series: IndicatorSeries,
    on: date,
    *,
    stored: bool = False,
    simulation_id: int | None = None,
) -> Decimal | None:
    """Último valor publicado de uma série de nível, como o IBOV, até `on`; com `stored`, o da série guardada; `simulation_id` escolhe a série da partida."""
    return repository.economic.get_history(
        series, simulation_id, stored=stored
    ).last_known(on)


def last_known_rate(
    series: IndicatorSeries, on: date, *, stored: bool = False
) -> Percent | None:
    """Último valor de CDI/SELIC/IPCA/Fed Funds publicado até `on`: o que um investidor conhece naquele dia; com `stored`, o da série guardada."""
    history = repository.economic.get_history(series, stored=stored)
    value = history.last_known(
        on.replace(day=1) if series is IndicatorSeries.IPCA else on
    )
    return None if value is None else Percent(value)


def daily_rate(series: IndicatorSeries, value: Percent, day: date) -> Decimal:
    """
    Fração que `value` rende num dia útil: CDI/SELIC já são diários; o IPCA do
    mês se distribui pelos dias úteis do mês, que juntos fecham a taxa mensal; o Fed
    Funds é anual e se distribui pelos 252 dias úteis do ano.
    """
    if series is IndicatorSeries.IPCA:
        days = business_days_in_month(day)
        return period_rate(from_percent(value), days)
    if series is IndicatorSeries.FED_FUNDS:
        return period_rate(from_percent(value), BUSINESS_DAYS_PER_YEAR)
    return from_percent(value)


def index_daily_rate(
    series: IndicatorSeries, day: date, simulation_id: int | None = None
) -> Decimal | None:
    """Fração que o indexador rende no dia útil `day`; None em dia sem pregão."""
    value = index_value_on(series, day, simulation_id)
    return None if value is None else daily_rate(series, value, day)


def annualize_daily(value: Percent) -> Decimal:
    """Taxa anual (0.149) de uma taxa diária em % (0.0551), composta por 252 dias úteis."""
    return compound(from_percent(value), BUSINESS_DAYS_PER_YEAR)


def annual_index_rate(
    series: IndicatorSeries, on: date, *, stored: bool = False
) -> Decimal:
    """
    Taxa anual do indexador conhecida em `on` (0.149 = 14,9% a.a.); com `stored`, a da série guardada, sem o efeito das medidas do governo.

    CDI/SELIC: a taxa do dia composta por 252 dias úteis. Séries mensais (IPCA, IGP-M): o
    acumulado dos últimos 12 meses. Fed Funds: a própria taxa publicada.
    """
    if series.is_monthly:
        history = repository.economic.get_history(series, stored=stored)
        monthly = history.values_until(on.replace(day=1), IPCA_WINDOW_MONTHS)
        return compose(*(from_percent(Percent(value)) for value in monthly))

    value = last_known_rate(series, on, stored=stored)
    if value is None:
        return Decimal(0)
    if series is IndicatorSeries.FED_FUNDS:
        return from_percent(value)
    return annualize_daily(value)


# A pesquisa do Focus mais velha que isto deixa de ser o que o mercado espera
FOCUS_MAX_AGE = timedelta(days=30)


def recent_focus_rate(series: IndicatorSeries, on: date) -> Decimal | None:
    """A mediana do Focus de `series` (0.045 = 4,5% a.a.) quando a última pesquisa até `on` tem até 30 dias; None sem pesquisa recente."""
    history = repository.economic.get_history(series)
    survey = history.last_known_day(on)
    if survey is None or on - survey > FOCUS_MAX_AGE:
        return None
    return from_percent(Percent(history.values[survey]))


def month_turns(on: date, months: int) -> list[date]:
    """As viradas de mês (o 1º pregão de cada mês) dos `months` meses até o de `on`, da mais recente à mais antiga; a do mês de `on` só entra se já chegou."""
    turns: list[date] = []
    for back in range(months):
        index = on.year * 12 + on.month - 1 - back
        first = date(index // 12, index % 12 + 1, 1)
        turn = next_month_turn(first - timedelta(days=1))
        if turn <= on:
            turns.append(turn)
    return turns


def monthly_average_rate(
    series: IndicatorSeries, on: date, months: int, *, stored: bool = False
) -> Decimal | None:
    """
    Média da taxa anual de CDI/SELIC nos `months` meses até o de `on`, com uma amostra por
    mês: a taxa do primeiro pregão. Mês sem série ainda não entra na conta; nulo quando
    nenhum mês tem amostra.
    """
    samples: list[Decimal] = []
    for turn in month_turns(on, months):
        value = last_known_rate(series, turn, stored=stored)
        if value is not None:
            samples.append(annualize_daily(value))
    return Decimal(sum(samples)) / len(samples) if samples else None


def inflation_target(day: date) -> Decimal:
    if day.year in INFLATION_TARGETS:
        return from_percent(Percent(INFLATION_TARGETS[day.year]))
    return from_percent(Percent(DEFAULT_TARGET))


def inflation_tolerance(day: date) -> Decimal:
    """Folga da meta do ano, em fração: 0.015 vale 1,5 ponto para cima e para baixo."""
    return from_percent(Percent(INFLATION_TOLERANCES.get(day.year, DEFAULT_TOLERANCE)))


def ensure_indicator_coverage(start_date: date) -> None:
    """A partida só começa num dia que CDI, SELIC e IPCA já cobrem com dado real."""
    missing = [
        series.value
        for series in RATE_SERIES
        if last_known_rate(series, start_date) is None
    ]

    if missing:
        raise ConflictError(
            f"Sem dado de {', '.join(missing)} em {start_date:%d/%m/%Y}. "
            "Atualize os indicadores na Central de dados ou escolha outra data inicial."
        )


def anniversaries(start: date, day: date) -> list[date]:
    """Os aniversários de `start` até `day`, inclusive; 29/02 vira 28/02 nos anos comuns."""
    result = []
    year = start.year + 1
    while True:
        try:
            anniversary = start.replace(year=year)
        except ValueError:
            anniversary = start.replace(year=year, day=28)
        if anniversary > day:
            return result
        result.append(anniversary)
        year += 1


def inflation_factor(start: date, day: date) -> Decimal:
    """
    Quanto os valores fixos em reais da partida subiram desde `start`: o IPCA de 12
    meses acumulado em cada aniversário. É o fator do salário, da despesa, da meta e
    dos preços das ações de campanha.
    """
    factor = Decimal(1)
    for anniversary in anniversaries(start, day):
        factor *= 1 + annual_index_rate(IndicatorSeries.IPCA, anniversary)
    return factor


def monthly_index_factor(series: IndicatorSeries, start: date, day: date) -> Decimal:
    """
    Quanto um valor em reais fixado em `start` subiu até `day` pela série mensal (IPCA,
    IGP-M, IVG-R) corrida mês a mês: a variação de cada mês depois do de `start`, até o
    de `day`. No aniversário de `start` o fator é o acumulado de 12 meses da série.
    """
    months = months_between(start, day)
    if months <= 0:
        return Decimal(1)
    history = repository.economic.get_history(series)
    monthly = history.values_until(day.replace(day=1), months)
    return 1 + compose(*(from_percent(Percent(value)) for value in monthly))


def monthly_inflation_factor(start: date, day: date) -> Decimal:
    """
    Quanto um valor em reais fixado em `start` subiu até `day` pelo IPCA corrido mês a
    mês. No aniversário de `start` o fator é o de `inflation_factor`; entre aniversários
    ele sobe a cada mês.
    """
    return monthly_index_factor(IndicatorSeries.IPCA, start, day)


def nearest_year_value(table: dict[int, Decimal], year: int) -> Decimal:
    """O valor da tabela anual no ano; fora dela vale o ano mais próximo dentro dela."""
    return table[min(table, key=lambda known: abs(known - year))]


def gross_debt_ratio(year: int) -> Decimal:
    """Dívida bruta do governo geral no fim do ano, em fração do PIB (0.698)."""
    return from_percent(Percent(nearest_year_value(GROSS_DEBT, year)))


def primary_result_ratio(year: int) -> Decimal:
    """Resultado primário do ano, em fração do PIB por ano; negativo é déficit."""
    return from_percent(Percent(nearest_year_value(PRIMARY_RESULT, year)))


def nominal_gdp(year: int) -> Decimal:
    """PIB nominal do ano, em reais."""
    return nearest_year_value(NOMINAL_GDP, year) * 1_000_000_000
