from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import Any

import pytest

from backend.core.dto.profession import FreelancerState
from backend.core.enum import IncomeLoss, IndicatorSeries, Profession
from backend.core.indicators import inflation_factor, monthly_inflation_factor
from backend.core.life_budget import LifeBudget
from backend.core.periods import IVG_R_START
from backend.core.professions import (
    DRIVER_CURVES,
    NOMINAL_INHERITANCE_RATE,
    PROFESSIONS,
    REAL_INHERITANCE_RATE,
    REFERENCE_CONSUMPTION_RATE,
    REFERENCE_CORPORATE_RATE,
    REFERENCE_PERSONAL_RATE,
    IncomeDriver,
    LifeLevers,
    available_bot_professions,
    available_professions,
    driver_factor,
    no_levers,
)
from backend.features.tax_policy import DEFAULT_TAX_POLICY
from tests.conftest import SetIndicator
from tests.fakes import monthly_series

START = date(2020, 1, 2)
SALARY = Decimal(5000)


def budget(
    profession: Profession,
    *,
    inflation_adjusted: bool = False,
    growth: str = "0.02",
    levers: LifeLevers | None = None,
    dollar_change: str = "0",
    selic: str = "0.12",
) -> LifeBudget:
    life = LifeBudget(
        monthly_salary=SALARY,
        monthly_expense=Decimal(3000),
        withdrawal_rate=Decimal("0.04"),
        inflation_adjusted=inflation_adjusted,
        start_date=START,
        growth_on=lambda _day: Decimal(growth),
        dollar_change_on=lambda _day: Decimal(dollar_change),
        selic_on=lambda _day: Decimal(selic),
        levers_on=(lambda _day: levers) if levers else no_levers,
    )
    return life.for_profession(profession)


def test_reference_rates_match_the_default_tax_policy():
    assert DEFAULT_TAX_POLICY.personal_rate == REFERENCE_PERSONAL_RATE
    assert DEFAULT_TAX_POLICY.corporate_rate == REFERENCE_CORPORATE_RATE
    assert DEFAULT_TAX_POLICY.consumption_rate == REFERENCE_CONSUMPTION_RATE


@pytest.mark.parametrize(
    ("profession", "expected"),
    [
        (Profession.CLT, "5000"),
        (Profession.PUBLIC_SERVANT, "4750"),
        # PIB de 2%: o fator do empreendedor é 1
        (Profession.ENTREPRENEUR, "5500"),
        (Profession.RETIREE, "4750"),
        # Bico de 0,5x + auxílio de 0,45x no gasto de referência
        (Profession.WELFARE, "4750"),
        # Aluguel de 1,1x o salário
        (Profession.LANDLORD, "5500"),
        # Com dólar e Selic nos valores neutros o fator é 1
        (Profession.EXPORTER, "5250"),
        (Profession.BANKER, "5500"),
        (Profession.FREELANCER, "7000"),
        # Parte fixa de 0,7x; a comissão da sala soma por cima
        (Profession.BROKER, "5250"),
        # Vive do capital da herança: sem renda de trabalho
        (Profession.HEIR, "0"),
        # Começa em 0,85x e sobe com a carreira
        (Profession.NEW_GRADUATE, "4250"),
        # Salário fixo do Banqueiro de ofertas; a comissão entra pelo caixa
        (Profession.OFFERS_BANKER, "5250"),
    ],
)
def test_each_profession_earns_its_multiple_of_the_host_salary(
    profession: Profession, expected: str
):
    assert budget(profession).net_salary_on(START) == Decimal(expected)


def test_public_servant_raise_follows_the_servants_measure(indicators: SetIndicator):
    # IPCA de ~12,68% no ano, mais 1% de reajuste real de base e 3% de reajuste dos servidores
    indicators(IndicatorSeries.IPCA, monthly_series(date(2019, 1, 1), 36, "1"))
    ipca = Decimal("1.01") ** 12 - 1
    levers = LifeLevers(servant_raise=Decimal("0.03"))

    life = budget(Profession.PUBLIC_SERVANT, inflation_adjusted=True, levers=levers)

    assert life.salary_on(date(2021, 6, 1)) == (
        SALARY * Decimal("0.95") * (1 + ipca + Decimal("0.01") + Decimal("0.03"))
    ).quantize(Decimal("0.01"))


def test_entrepreneur_income_follows_the_gdp_with_a_floor():
    # PIB de -3,5%: fator de 1 + 3 x (-3,5% - 2%) = 0,835
    assert budget(Profession.ENTREPRENEUR, growth="-0.035").net_salary_on(
        START
    ) == Decimal("4592.50")
    assert driver_factor(DRIVER_CURVES[IncomeDriver.GDP], Decimal("-0.5")) == Decimal(
        "0.5"
    )


def test_welfare_income_doubles_when_the_government_doubles_the_spending():
    levers = LifeLevers(welfare_spending=Decimal("0.03"))

    # Bico de 2.500 + auxílio de 2.250 x 2
    assert budget(Profession.WELFARE, levers=levers).net_salary_on(START) == Decimal(
        7000
    )


@pytest.mark.parametrize(
    ("profession", "expected"),
    [
        (Profession.CLT, "0"),
        (Profession.PUBLIC_SERVANT, "4750"),
        (Profession.ENTREPRENEUR, "5500"),
        (Profession.RETIREE, "4750"),
        # Só o auxílio sobra quando o bico se perde
        (Profession.WELFARE, "2250"),
        (Profession.EXPORTER, "5250"),
        (Profession.BANKER, "0"),
        # O mês sem cliente tira toda a renda
        (Profession.FREELANCER, "0"),
        (Profession.BROKER, "5250"),
        (Profession.HEIR, "0"),
        (Profession.NEW_GRADUATE, "0"),
    ],
)
def test_the_layoff_draw_takes_only_the_income_the_profession_is_exposed_to(
    profession: Profession, expected: str
):
    life = budget(profession)

    assert life.net_salary_on(START, income_lost=True) == Decimal(expected)


@pytest.mark.parametrize("profession", list(Profession))
def test_the_presidency_pays_three_salaries_whatever_the_profession(
    profession: Profession,
):
    life = budget(profession).as_president(Decimal(3))

    assert life.net_salary_on(START) == 3 * SALARY
    # O cargo não tem demissão, vaga nem perda de bico
    assert life.net_salary_on(START, income_lost=True) == 3 * SALARY
    assert life.income_loss() is None


def test_the_presidency_pays_nothing_when_the_match_salary_is_zero():
    life = replace(budget(Profession.CLT), monthly_salary=Decimal(0)).as_president(
        Decimal(3)
    )

    assert life.net_salary_on(START) == 0


def test_each_profession_loses_income_in_its_own_way():
    assert {p: PROFESSIONS[p].loss for p in Profession} == {
        Profession.CLT: IncomeLoss.LAYOFF,
        Profession.PUBLIC_SERVANT: None,
        Profession.ENTREPRENEUR: None,
        Profession.RETIREE: None,
        Profession.WELFARE: IncomeLoss.GIG_LOSS,
        Profession.LANDLORD: None,
        Profession.EXPORTER: None,
        Profession.BANKER: IncomeLoss.LAYOFF,
        Profession.FREELANCER: IncomeLoss.NO_CLIENTS,
        Profession.BROKER: None,
        Profession.HEIR: None,
        Profession.NEW_GRADUATE: IncomeLoss.LAYOFF,
        Profession.ADMINISTRATOR: IncomeLoss.LAYOFF,
        Profession.COMMISSIONED: None,
        Profession.OFFERS_BANKER: IncomeLoss.LAYOFF,
    }


def test_only_the_retiree_pays_double_for_health():
    doubled = [p for p in Profession if PROFESSIONS[p].health_multiple == 2]

    assert doubled == [Profession.RETIREE]


def test_tax_deviation_cuts_the_income_of_the_profession_tax_only():
    levers = replace(no_levers(START), corporate_rate=Decimal("0.44"))

    # 10 pontos acima da lei no IR das empresas: só o empreendedor perde 10%
    assert budget(Profession.ENTREPRENEUR, levers=levers).net_salary_on(
        START
    ) == Decimal("4950.00")
    assert budget(Profession.CLT, levers=levers).net_salary_on(START) == SALARY


@pytest.mark.parametrize("driver", list(IncomeDriver))
def test_each_driver_curve_is_one_at_the_neutral_value(driver: IncomeDriver):
    curve = DRIVER_CURVES[driver]

    assert driver_factor(curve, curve.neutral) == 1


@pytest.mark.parametrize("driver", list(IncomeDriver))
def test_each_driver_curve_stops_at_its_floor(driver: IncomeDriver):
    curve = DRIVER_CURVES[driver]

    assert driver_factor(curve, Decimal(-10)) == curve.floor


@pytest.mark.parametrize(
    "driver", [d for d in IncomeDriver if DRIVER_CURVES[d].ceiling is not None]
)
def test_each_capped_driver_curve_stops_at_its_ceiling(driver: IncomeDriver):
    curve = DRIVER_CURVES[driver]

    assert driver_factor(curve, Decimal(10)) == curve.ceiling


def test_the_gdp_curve_has_no_ceiling():
    assert driver_factor(DRIVER_CURVES[IncomeDriver.GDP], Decimal("0.5")) > 2


@pytest.mark.parametrize(
    ("profession", "kwargs", "expected"),
    [
        # Dólar 20% acima em 12 meses: fator de 1,2 sobre 5.250
        (Profession.EXPORTER, {"dollar_change": "0.2"}, "6300"),
        # Selic de 16%: fator de 1 + 4 x (16% - 12%) = 1,16 sobre 5.500
        (Profession.BANKER, {"selic": "0.16"}, "6380"),
    ],
)
def test_the_income_follows_the_variable_of_the_profession(
    profession: Profession, kwargs: dict[str, Any], expected: str
):
    assert budget(profession, **kwargs).net_salary_on(START) == Decimal(expected)


def test_the_freelancer_income_at_the_reference_price_follows_the_inflation_month_by_month(
    indicators: SetIndicator,
):
    indicators(IndicatorSeries.IPCA, monthly_series(date(2019, 1, 1), 48, "1"))
    later = date(2022, 6, 1)

    freelancer = budget(Profession.FREELANCER, inflation_adjusted=True)
    fixed = replace(freelancer, start_date=START).with_mechanic_state(
        lambda: FreelancerState(price=freelancer.reference_price_on(later))
    )

    # Preço parado no valor da partida: a referência sobe e o preço fica para trás
    assert freelancer.price_on(later) == SALARY * Decimal("1.4") / 34
    assert freelancer.price_deviation_on(later) < Decimal("-0.2")
    # No preço da referência do dia, a renda é a do início corrida pela inflação
    assert fixed.price_deviation_on(later) == 0
    assert fixed.salary_on(later) > SALARY * Decimal("1.4")


def test_the_monthly_inflation_factor_compounds_each_month_and_meets_the_annual_one(
    indicators: SetIndicator,
):
    indicators(IndicatorSeries.IPCA, monthly_series(date(2019, 1, 1), 48, "1"))

    assert monthly_inflation_factor(START, date(2020, 1, 31)) == 1
    assert monthly_inflation_factor(START, date(2020, 4, 1)) == Decimal("1.01") ** 3
    # No aniversário o fator é o do salário corrigido uma vez por ano
    assert monthly_inflation_factor(START, date(2021, 1, 4)) == inflation_factor(
        START, date(2021, 1, 4)
    )


def test_the_new_graduate_career_rises_from_the_start_to_the_final_multiple():
    life = budget(Profession.NEW_GRADUATE)
    middle = START + timedelta(days=1826)
    end = START + timedelta(days=3653)

    assert life.multiple_on(START) == Decimal("0.85")
    assert abs(life.multiple_on(middle) - Decimal("1.075")) < Decimal("0.001")
    assert life.multiple_on(end) == Decimal("1.3")
    assert life.multiple_on(end + timedelta(days=3650)) == Decimal("1.3")


def test_the_new_graduate_layoff_weight_falls_to_one_in_ten_years():
    life = budget(Profession.NEW_GRADUATE)

    assert life.layoff_weight_on(START) == 2
    assert life.layoff_weight_on(START + timedelta(days=3653)) == 1
    assert budget(Profession.CLT).layoff_weight_on(START) == 1


def test_the_starting_capital_is_the_room_cash_except_for_the_heir_and_the_new_graduate():
    room = Decimal(10000)
    end = START + timedelta(days=3653)

    capitals = {p: budget(p).starting_capital(room, START, end) for p in Profession}

    assert capitals[Profession.NEW_GRADUATE] == 0
    assert capitals[Profession.HEIR] > room
    others = set(Profession) - {Profession.HEIR, Profession.NEW_GRADUATE}
    assert {capitals[p] for p in others} == {room}


@pytest.mark.parametrize(
    ("inflation_adjusted", "rate"),
    [(True, REAL_INHERITANCE_RATE), (False, NOMINAL_INHERITANCE_RATE)],
)
def test_the_inheritance_is_the_present_value_of_the_salaries_left_in_the_match(
    inflation_adjusted: bool, rate: Decimal
):
    room = Decimal(10000)
    one_year = START + timedelta(days=365)
    ten_years = START + timedelta(days=3653)
    heir = budget(Profession.HEIR, inflation_adjusted=inflation_adjusted)

    short = heir.starting_capital(room, START, one_year) - room
    long = heir.starting_capital(room, START, ten_years) - room
    late = heir.starting_capital(room, one_year, ten_years) - room

    # Um ano de salário trazido a valor presente: 12 x 5.000 / (1 + taxa)
    expected = SALARY * 12 / (1 + rate)
    assert abs(short - expected) < expected * Decimal("0.01")
    assert long > short
    # Quem entra com a partida rodando recebe só os anos que faltam
    assert short < late < long


def rooms(**changes: Any) -> dict[str, Any]:
    return {
        "inflation_adjusted": True,
        "government_enabled": True,
        "funds_enabled": True,
        "start_date": date(2020, 1, 1),
        **changes,
    }


def test_the_freelancer_exists_only_in_a_room_with_inflation_correction():
    assert Profession.FREELANCER in available_professions(**rooms())
    assert Profession.FREELANCER not in available_professions(
        **rooms(inflation_adjusted=False)
    )
    assert set(available_professions(**rooms(inflation_adjusted=False))) == set(
        Profession
    ) - {Profession.FREELANCER}


def test_the_landlord_exists_only_in_a_room_that_starts_with_the_property_index():
    before = rooms(start_date=IVG_R_START - timedelta(days=1))
    assert Profession.LANDLORD not in available_professions(**before)
    assert Profession.LANDLORD not in available_bot_professions(**before)
    assert set(available_professions(**before)) == set(Profession) - {
        Profession.LANDLORD
    }
    from_index = rooms(start_date=IVG_R_START)
    assert Profession.LANDLORD in available_professions(**from_index)
    assert Profession.LANDLORD in available_bot_professions(**from_index)


def test_each_expansion_profession_exists_only_with_its_expansion():
    assert set(available_professions(**rooms())) == set(Profession)
    no_government = available_professions(**rooms(government_enabled=False))
    no_funds = available_professions(**rooms(funds_enabled=False))
    assert Profession.COMMISSIONED not in no_government
    assert Profession.OFFERS_BANKER in no_government
    assert Profession.OFFERS_BANKER not in no_funds
    assert Profession.COMMISSIONED in no_funds


def test_the_bot_never_gets_the_commissioned():
    assert Profession.COMMISSIONED in available_professions(**rooms())
    assert Profession.COMMISSIONED not in available_bot_professions(**rooms())
    assert Profession.OFFERS_BANKER in available_bot_professions(**rooms())


def commissioned(in_government: bool) -> LifeBudget:
    return budget(Profession.COMMISSIONED).with_party(lambda _day: in_government)


def test_the_commissioned_earns_one_and_a_half_with_the_party_in_government():
    assert commissioned(True).net_salary_on(START) == Decimal("7500")


def test_the_commissioned_earns_six_tenths_with_the_party_out_of_government():
    assert commissioned(False).net_salary_on(START) == Decimal("3000")


def test_the_commissioned_income_follows_the_party_day_by_day():
    handover = START + timedelta(days=30)
    life = budget(Profession.COMMISSIONED).with_party(lambda day: day < handover)

    assert life.net_salary_on(START) == Decimal("7500")
    assert life.net_salary_on(handover) == Decimal("3000")


def test_the_room_without_inflation_correction_discounts_the_inheritance_at_a_higher_rate():
    room = Decimal(10000)
    end = START + timedelta(days=3653)

    real = budget(Profession.HEIR, inflation_adjusted=True)
    nominal = budget(Profession.HEIR, inflation_adjusted=False)

    assert NOMINAL_INHERITANCE_RATE > REAL_INHERITANCE_RATE
    assert nominal.starting_capital(room, START, end) < real.starting_capital(
        room, START, end
    )
