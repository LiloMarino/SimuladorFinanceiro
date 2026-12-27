from __future__ import annotations

import random
from collections import Counter
from datetime import date, timedelta
from decimal import Decimal

import pytest

from backend.core.dto.fixed_income_asset import FixedIncomeAssetDTO
from backend.core.enum import FixedIncomeType, IndicatorSeries, RateIndexType
from backend.features.fixed_income.factory import (
    RARE_OFFER_PLAYER_CAP,
    FixedIncomeFactory,
)
from backend.features.fixed_income.market import FixedIncomeMarket
from tests.conftest import SetIndicator
from tests.fakes import daily_series, monthly_series

TODAY = date(2020, 1, 1)
COMBINATIONS = 9  # CDB, LCI e LCA x 3 indexadores


@pytest.fixture(autouse=True)
def economic_rates(indicators: SetIndicator):
    """Indicadores fixos no lugar da série histórica do banco (≈10%, 11% e 4% a.a.)."""
    indicators(IndicatorSeries.CDI, daily_series(TODAY, TODAY, "0.0378"))
    indicators(IndicatorSeries.SELIC, daily_series(TODAY, TODAY, "0.0414"))
    indicators(IndicatorSeries.IPCA, monthly_series(date(2019, 1, 1), 13, "0.33"))


def _generate(n: int, seed: int = 42) -> list[FixedIncomeAssetDTO]:
    rng = random.Random(seed)
    return list(FixedIncomeFactory.generate_assets(TODAY, n=n, rng=rng).values())


def test_same_seed_generates_same_assets():
    """Mesmo seed gera os mesmos títulos, com os mesmos ids."""
    assert _generate(10) == _generate(10)


def test_every_type_and_index_is_balanced():
    """Com N múltiplo das combinações, cada tipo+indexador aparece o mesmo número de vezes."""
    assets = _generate(2 * COMBINATIONS)

    counts = Counter((a.investment_type, a.rate_index) for a in assets)

    assert len(counts) == COMBINATIONS
    assert set(counts.values()) == {2}


def test_maturity_never_precedes_generation():
    """Vencimento nunca antecede a geração."""
    for seed in range(20):
        for asset in _generate(COMBINATIONS, seed):
            assert asset.maturity_date >= TODAY


def test_rates_stay_in_range_and_fit_database_precision():
    """Taxas ficam na faixa do indexador e com até 6 casas, a precisão do banco."""
    for seed in range(20):
        for asset in _generate(COMBINATIONS, seed):
            rate = asset.interest_rate
            assert rate == rate.quantize(Decimal("0.000001"))
            match asset.rate_index:
                case RateIndexType.CDI:
                    # 85% a 120% do CDI, em passos de 0,5 p.p.
                    assert Decimal("0.85") <= rate <= Decimal("1.2")
                    assert rate % Decimal("0.005") == 0
                case RateIndexType.SELIC:
                    assert Decimal("0.0005") <= rate <= Decimal("0.002")
                case RateIndexType.PREFIXADO | RateIndexType.IPCA:
                    assert Decimal(0) < rate < Decimal("0.2")


def test_daily_liquidity_cdb_has_a_stable_uuid_per_match():
    """O CDB de 100% do CDI mantém o UUID da partida e vence um ano depois do fim dela."""
    end = date(2024, 12, 31)
    first = FixedIncomeFactory.daily_liquidity_cdb(7, end)
    again = FixedIncomeFactory.daily_liquidity_cdb(7, end)
    other = FixedIncomeFactory.daily_liquidity_cdb(8, end)

    assert first == again
    assert first.asset_uuid != other.asset_uuid
    assert first.daily_liquidity and first.player_cap is None
    assert (first.rate_index, first.interest_rate) == (RateIndexType.CDI, Decimal(1))
    assert first.maturity_date == end + timedelta(days=365)


def test_rare_offer_is_capped_and_leaves_at_the_end_of_the_month():
    """A oferta rara paga de 102% a 110% do CDI, tem teto de R$ 20 mil e vence em 2 a 3 anos."""
    month = date(2023, 3, 1)
    candidates = (
        FixedIncomeFactory.rare_daily_liquidity_offer(month, random.Random(seed))
        for seed in range(60)
    )
    offers = [offer for offer in candidates if offer]

    # Em média 1 mês em 3 tem oferta rara
    assert 10 < len(offers) < 35
    for o in offers:
        assert o.daily_liquidity
        assert Decimal("1.02") <= o.interest_rate <= Decimal("1.10")
        assert o.player_cap == Decimal(20000)
        assert o.offered_until == date(2023, 3, 31)
        assert month + timedelta(days=2 * 365) <= o.maturity_date
        assert o.maturity_date <= month + timedelta(days=3 * 365)


def test_issuers_come_from_a_real_bank_pool_and_name_the_asset():
    """Cada título do catálogo leva o banco no nome, sem o emissor fictício antigo."""
    for asset in _generate(COMBINATIONS * 3):
        assert asset.name.startswith(asset.investment_type.name)
        assert asset.name.endswith(asset.issuer)
        assert "XPTO" not in asset.issuer


def test_the_saved_match_sees_the_same_month_offers():
    """A ordem das listas de emissores entra no sorteio com semente: o catálogo de um mês
    da semente 42 é sempre este."""
    rng = FixedIncomeFactory.month_rng(42, TODAY)

    offers = FixedIncomeFactory.generate_assets(TODAY, n=18, rng=rng)

    assert [asset.name for asset in offers.values()] == [
        "CDB Nubank",
        "CDB Nubank",
        "CDB IPCA+ Santander",
        "CDB IPCA+ C6 Bank",
        "CDB Prefixado Santander",
        "CDB Prefixado Nubank",
        "LCI Banco do Brasil",
        "LCI Banco do Brasil",
        "LCI IPCA+ Bradesco",
        "LCI IPCA+ Bradesco",
        "LCI Prefixado Caixa",
        "LCI Prefixado Banco do Brasil",
        "LCA Bradesco",
        "LCA Itaú",
        "LCA IPCA+ Banco Safra",
        "LCA IPCA+ Banco do Brasil",
        "LCA Prefixado Sicredi",
        "LCA Prefixado Santander",
    ]


def test_banks_never_issue_treasury_titles():
    """O Tesouro tem catálogo próprio: a vitrine dos bancos não sorteia título do governo."""
    for seed in range(20):
        for asset in _generate(COMBINATIONS, seed):
            assert asset.investment_type is not FixedIncomeType.TESOURO_DIRETO
            assert asset.risk_premium is None


# =========================
# As ofertas do mês saem da semente da partida
# =========================

OFFERS_MONTH = date(2020, 3, 1)


@pytest.fixture
def market_economy(indicators: SetIndicator) -> None:
    """CDI, SELIC e IPCA constantes por alguns anos, para o catálogo de qualquer mês do teste."""
    indicators(IndicatorSeries.CDI, daily_series(TODAY, date(2024, 1, 1), "0.0378"))
    indicators(IndicatorSeries.SELIC, daily_series(TODAY, date(2024, 1, 1), "0.0414"))
    indicators(IndicatorSeries.IPCA, monthly_series(date(2019, 1, 1), 72, "0.33"))


def _month_offers(
    seed: int, month: date = OFFERS_MONTH
) -> dict[str, FixedIncomeAssetDTO]:
    """O catálogo que um mercado novo, com `seed`, oferece no mês."""
    market = FixedIncomeMarket(1, date(2030, 1, 1), random_seed=seed)
    market.refresh_assets(month)
    return {str(a.asset_uuid): a for a in market.get_available_assets()}


def test_the_month_offers_repeat_with_the_same_seed_ids_included(
    market_economy: None, captured_events
):
    """Duas partidas com a mesma semente veem as mesmas ofertas no mês: taxas, prazos, emissores, oferta rara e ids."""
    assert _month_offers(7) == _month_offers(7)


def test_another_month_or_another_seed_changes_the_offers(
    market_economy: None, captured_events
):
    base = _month_offers(7)
    other_month = _month_offers(7, date(2020, 4, 1))
    other_seed = _month_offers(8)

    def bank_ids(offers: dict[str, FixedIncomeAssetDTO]) -> set[str]:
        return {
            key
            for key, asset in offers.items()
            if asset.investment_type
            in (FixedIncomeType.CDB, FixedIncomeType.LCI, FixedIncomeType.LCA)
            and not asset.daily_liquidity
        }

    assert bank_ids(base)
    assert not bank_ids(base) & bank_ids(other_month)
    assert not bank_ids(base) & bank_ids(other_seed)


def test_the_rare_offer_repeats_with_the_seed(market_economy: None, captured_events):
    """A oferta rara (que só sai em parte dos meses) aparece nos mesmos meses, igual, com a mesma semente."""
    months = [date(2020, month, 1) for month in range(1, 13)]

    def rare_of(seed: int) -> list[FixedIncomeAssetDTO | None]:
        return [
            next(
                (
                    a
                    for a in _month_offers(seed, month).values()
                    if a.player_cap == RARE_OFFER_PLAYER_CAP
                ),
                None,
            )
            for month in months
        ]

    first, again = rare_of(7), rare_of(7)
    assert first == again
    assert any(offer is not None for offer in first)
