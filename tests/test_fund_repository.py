"""As gestoras no banco: registro, fechamentos do pregão, vela da partida e isolamento do catálogo."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from uuid import uuid4

import pytest

from backend.core import repository
from backend.core.dto.candle import CandleDTO
from backend.core.dto.events.equity import EquityEventDTO
from backend.core.dto.fund import (
    FundAssemblyDTO,
)
from backend.core.dto.venture import (
    FundIssuanceDTO,
    VentureAssemblyVoteDTO,
    VentureDayDTO,
    VentureIssuanceRightDTO,
    VentureOfferSaleDTO,
)
from backend.core.enum import (
    AssetClass,
    EquityEventType,
    FundAssemblyAgenda,
    FundAssemblyStatus,
    PlayerKind,
)
from backend.features.variable_income.price_catalog import PriceCatalog
from tests.fakes import client, open_players, simulation_settings

DAY = date(2020, 1, 6)
TICKER = "AURA11"


class Match:
    def __init__(self, simulation_id: int, user_id: int) -> None:
        self.simulation_id = simulation_id
        self.user_id = user_id
        self.player_id = open_players(simulation_id, [user_id])[user_id]
        stock = repository.venture.claim_stock(
            simulation_id, TICKER, "Aura", AssetClass.FUND
        )
        assert stock is not None
        self.stock_id = stock.id
        self.fund = repository.fund.create(
            simulation_id=simulation_id,
            stock=stock,
            client_id=uuid4(),
            founder_player_id=self.player_id,
            manager_player_id=self.player_id,
            management_fee=Decimal("0.02"),
            performance_fee=Decimal("0.20"),
        )

    def candle(self, day: date, close: float) -> CandleDTO:
        return CandleDTO(
            id=self.stock_id,
            ticker=TICKER,
            name="Aura",
            asset_class=AssetClass.FUND,
            open=close,
            high=close,
            low=close,
            close=close,
            volume=10,
            price_date=day,
            change=0,
            change_pct=0,
        )


def day(when: date, nav: str = "100") -> VentureDayDTO:
    return VentureDayDTO(
        day=when,
        nav=Decimal(nav),
        quotas=Decimal(1000),
        traded_quantity=Decimal(10),
        traded_value=Decimal(1000),
        ranking_price=Decimal(nav),
    )


@pytest.fixture
def match(database: object) -> Match:
    user = repository.user.create_user(client("Ana"), "Ana")
    simulation_id = repository.simulation.create_simulation(simulation_settings())
    return Match(simulation_id, user.id)


def test_fund_is_born_empty_with_a_portfolio_without_owner(match: Match):
    [fund] = repository.fund.of_simulation(match.simulation_id)

    assert fund == match.fund
    assert fund.quotas == 0 and fund.listed_on is None
    # O portfólio da gestora não tem dono: só o jogador da conta aparece
    assert repository.player.ids(match.simulation_id) == {
        match.user_id: match.player_id
    }


def test_save_keeps_every_mutable_column(match: Match):
    saved = match.fund.model_copy(
        update={
            "quotas": Decimal(1200),
            "maker_quotas": Decimal(120),
            "maker_cash": Decimal(-12000),
            "pending_management_fee": Decimal("0.01"),
            "pending_performance_fee": Decimal("0.10"),
            "pending_from": date(2020, 2, 3),
            "high_water_mark": Decimal("100.5"),
            "high_water_mark_on": DAY,
            "last_performance_on": DAY,
        }
    )

    repository.fund.save(saved)

    assert repository.fund.of_simulation(match.simulation_id) == [saved]


def test_days_come_back_oldest_first_and_the_same_day_is_replaced(match: Match):
    fund_id = match.fund.id
    for offset in range(5):
        repository.venture.save_day(fund_id, day(date(2020, 1, 6 + offset)))
    repository.venture.save_day(fund_id, day(date(2020, 1, 10), "130"))

    recent = repository.venture.days(fund_id, date(2020, 1, 11), 3)

    assert [d.day.day for d in recent] == [8, 9, 10]
    assert recent[-1].nav == Decimal("130")


def test_drop_days_from_clears_the_day_and_the_following(match: Match):
    fund_id = match.fund.id
    for offset in range(5):
        repository.venture.save_day(fund_id, day(date(2020, 1, 6 + offset)))

    repository.venture.drop_days_from(fund_id, date(2020, 1, 9))

    assert [
        d.day.day for d in repository.venture.days(fund_id, date(2020, 2, 1), 10)
    ] == [
        6,
        7,
        8,
    ]


def test_quota_candle_is_visible_only_to_its_own_match(match: Match):
    other = repository.simulation.create_simulation(
        simulation_settings().model_copy(update={"name": "Outra"})
    )
    repository.venture.save_candle(match.simulation_id, match.candle(DAY, 101.5))

    assert (
        repository.venture.last_close(match.simulation_id, match.stock_id, DAY) == 101.5
    )
    assert repository.venture.last_close(other, match.stock_id, DAY) is None
    assert (
        repository.venture.last_close(
            match.simulation_id, match.stock_id, date(2020, 1, 3)
        )
        is None
    )


def test_saving_the_candle_again_replaces_it(match: Match):
    repository.venture.save_candle(match.simulation_id, match.candle(DAY, 101.5))
    repository.venture.save_candle(match.simulation_id, match.candle(DAY, 99.0))

    assert (
        repository.venture.last_close(match.simulation_id, match.stock_id, DAY) == 99.0
    )


def test_quota_stays_out_of_the_imported_stock_lists(match: Match):
    repository.venture.save_candle(match.simulation_id, match.candle(DAY, 101.5))

    assert TICKER not in {s.ticker for s in repository.stock.get_stocks()}
    assert TICKER not in {
        c.ticker for c in PriceCatalog(match.simulation_id).candles_on(DAY)
    }


def _quota_trade(match: Match, player_id: int, when: date) -> EquityEventDTO:
    return EquityEventDTO(
        simulation_id=match.simulation_id,
        player_id=player_id,
        event_date=when,
        ticker=TICKER,
        event_type=EquityEventType.BUY,
        quantity=Decimal(10),
        price=Decimal(100),
        impact_factor=Decimal(1),
    )


def test_quota_trades_bring_the_last_ones_of_the_portfolio_oldest_first(match: Match):
    mine = match.player_id
    days = [DAY + timedelta(days=offset) for offset in range(4)]
    repository.event.insert_many(
        [
            *(_quota_trade(match, mine, when) for when in days),
            _quota_trade(match, match.fund.player_id, days[-1]),
        ]
    )

    trades = repository.fund.quota_trades(match.simulation_id, match.stock_id, mine, 3)

    assert [trade.event_date for trade in trades] == days[1:]
    assert {trade.player_id for trade in trades} == {mine}


def _assembly(match: Match, status: FundAssemblyStatus) -> FundAssemblyDTO:
    return FundAssemblyDTO(
        id=0,
        agenda=FundAssemblyAgenda.REPLACE_MANAGER,
        convener_player_id=match.player_id,
        candidate_player_id=match.player_id,
        previous_manager_player_id=match.player_id,
        status=status,
        called_on=DAY,
        started_on=DAY,
        ends_on=date(2020, 1, 10),
        closed_on=None,
        in_favor_quotas=None,
        against_quotas=None,
        abstention_quotas=None,
    )


def test_assembly_keeps_its_result_and_the_votes_change(match: Match):
    created = repository.fund.create_assembly(
        match.fund.id, _assembly(match, FundAssemblyStatus.VOTING)
    )
    closed = created.model_copy(
        update={
            "status": FundAssemblyStatus.REPLACED,
            "closed_on": date(2020, 1, 10),
            "in_favor_quotas": Decimal(500),
            "against_quotas": Decimal(400),
            "abstention_quotas": Decimal(220),
        }
    )

    repository.fund.save_assembly(closed)
    repository.venture.save_assembly_vote(
        created.id,
        VentureAssemblyVoteDTO(player_id=match.player_id, in_favor=True, voted_on=DAY),
    )
    repository.venture.save_assembly_vote(
        created.id,
        VentureAssemblyVoteDTO(
            player_id=match.player_id, in_favor=False, voted_on=date(2020, 1, 7)
        ),
    )

    assert repository.fund.assemblies(match.fund.id) == [closed]
    [vote] = repository.venture.assembly_votes(created.id)
    assert (vote.in_favor, vote.voted_on) == (False, date(2020, 1, 7))


def test_last_removal_counts_only_replaced_assemblies(match: Match):
    kept = repository.fund.create_assembly(
        match.fund.id, _assembly(match, FundAssemblyStatus.VOTING)
    )
    repository.fund.save_assembly(
        kept.model_copy(update={"status": FundAssemblyStatus.KEPT, "closed_on": DAY})
    )
    assert (
        repository.venture.last_removal(
            match.simulation_id, PlayerKind.FUND, match.player_id
        )
        is None
    )

    replaced = repository.fund.create_assembly(
        match.fund.id, _assembly(match, FundAssemblyStatus.VOTING)
    )
    repository.fund.save_assembly(
        replaced.model_copy(
            update={
                "status": FundAssemblyStatus.REPLACED,
                "closed_on": date(2020, 1, 10),
            }
        )
    )

    assert repository.venture.last_removal(
        match.simulation_id, PlayerKind.FUND, match.player_id
    ) == date(2020, 1, 10)


def test_issuance_sold_is_the_sum_of_its_sales_and_save_keeps_the_closing_and_the_rights(
    match: Match,
):
    other_user = repository.user.create_user(client("Bia"), "Bia")
    other = repository.player.create(match.simulation_id, {other_user.id: "chart-2"})[
        other_user.id
    ]
    issuance = repository.venture.create_issuance(
        match.fund.id,
        FundIssuanceDTO(
            id=0,
            announced_on=DAY,
            quotas=Decimal(100),
            price=Decimal(10),
            preference_ends_on=DAY + timedelta(days=5),
            ends_on=DAY + timedelta(days=10),
            sold=Decimal(0),
            closed_on=None,
            book_price=None,
        ),
        [
            VentureIssuanceRightDTO(
                player_id=match.player_id, rights=Decimal(60), bought=Decimal(0)
            ),
            VentureIssuanceRightDTO(
                player_id=other, rights=Decimal(40), bought=Decimal(0)
            ),
        ],
    )

    for buyer, quotas in ((match.player_id, 50), (other, 20)):
        repository.venture.record_offer_sale(
            match.fund.id,
            VentureOfferSaleDTO(
                day=DAY,
                buyer_player_id=buyer,
                quotas=Decimal(quotas),
                price=Decimal(10),
                issuance_id=issuance.id,
            ),
        )
    assert repository.venture.issuances(match.fund.id)[0].sold == Decimal(70)

    repository.venture.save_issuance(
        issuance.model_copy(update={"closed_on": DAY}),
        [
            VentureIssuanceRightDTO(
                player_id=match.player_id, rights=Decimal(60), bought=Decimal(50)
            ),
            VentureIssuanceRightDTO(
                player_id=other, rights=Decimal(40), bought=Decimal(20)
            ),
        ],
    )

    [saved] = repository.venture.issuances(match.fund.id)
    assert (saved.sold, saved.closed_on) == (Decimal(70), DAY)
    rights = repository.venture.issuance_rights(issuance.id)
    assert {r.player_id: r.bought for r in rights} == {
        match.player_id: Decimal(50),
        other: Decimal(20),
    }


def test_opening_offer_lists_the_fund_and_its_balance_is_what_the_sales_left(
    match: Match,
):
    offer_id = repository.venture.open_offer(
        match.fund.id,
        listed_on=DAY,
        quotas=Decimal(100),
        price=Decimal(10),
        ends_on=DAY + timedelta(days=4),
    )
    repository.venture.record_offer_sale(
        match.fund.id,
        VentureOfferSaleDTO(
            day=DAY,
            buyer_player_id=match.player_id,
            quotas=Decimal(30),
            price=Decimal(10),
            issuance_id=offer_id,
        ),
    )

    [fund] = repository.fund.of_simulation(match.simulation_id)
    assert (fund.offer_id, fund.listed_on, fund.offer_remaining) == (
        offer_id,
        DAY,
        Decimal(70),
    )
    assert [s.quotas for s in repository.venture.offer_sales(match.fund.id)] == [30]
    # A abertura fica fora das emissões
    assert repository.venture.issuances(match.fund.id) == []

    repository.venture.close_offer(offer_id, DAY)

    [fund] = repository.fund.of_simulation(match.simulation_id)
    assert (fund.offer_closed_on, fund.offer_remaining) == (DAY, None)


def test_days_of_portfolio_follow_the_fund_that_owns_the_portfolio(match: Match):
    fund_id = match.fund.id
    for offset in range(5):
        repository.venture.save_day(fund_id, day(date(2020, 1, 6 + offset)))
    player_id = match.fund.player_id

    everything = repository.venture.days_of_portfolio(player_id)
    recent = repository.venture.days_of_portfolio(player_id, date(2020, 1, 10), 2)

    assert [d.day.day for d in everything] == [6, 7, 8, 9, 10]
    # Os dois mais recentes antes de 10/01, em ordem de data
    assert [d.day.day for d in recent] == [8, 9]
    assert repository.venture.days_of_portfolio(player_id + 1000) == []


def test_lost_founders_come_with_the_first_removal_day(match: Match):
    for closed_on in (date(2020, 2, 3), date(2020, 1, 20)):
        assembly = repository.fund.create_assembly(
            match.fund.id, _assembly(match, FundAssemblyStatus.VOTING)
        )
        repository.fund.save_assembly(
            assembly.model_copy(
                update={"status": FundAssemblyStatus.REPLACED, "closed_on": closed_on}
            )
        )
    # Uma assembleia que não afastou ninguém não conta
    repository.fund.create_assembly(
        match.fund.id, _assembly(match, FundAssemblyStatus.VOTING)
    )

    founders = repository.fund.lost_founders([match.simulation_id])

    assert founders == [
        (match.simulation_id, match.player_id, "Ana", date(2020, 1, 20))
    ]


def test_team_members_list_only_the_players_with_a_team(match: Match):
    other = repository.user.create_user(client("Bia"), "Bia")
    solo = repository.user.create_user(client("Caio"), "Caio")
    player_ids = repository.player.create(
        match.simulation_id,
        {match.user_id: "chart-1", other.id: "chart-2", solo.id: "chart-3"},
        teams={match.user_id: 1, other.id: 1},
    )

    members = repository.fund.team_members([match.simulation_id])

    assert sorted(members) == [
        (match.simulation_id, player_ids[match.user_id], 1, "Ana"),
        (match.simulation_id, player_ids[other.id], 1, "Bia"),
    ]
