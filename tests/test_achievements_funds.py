"""As leituras de gestoras das conquistas: fundar, cotistas, patrimônio, oferta esgotada, fusão e destituição."""

from __future__ import annotations

# A gestora e a partida vêm do módulo dos testes de gestoras e entram como fixture
# ruff: noqa: F401, F811
from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest

from backend.core import repository
from backend.core.dto.venture import (
    FundIssuanceDTO,
    VentureAssemblyVoteDTO,
    VentureIssuanceRightDTO,
    VentureOfferSaleDTO,
)
from backend.core.enum import AssetClass, FundAssemblyAgenda, FundAssemblyStatus
from tests.fakes import client
from tests.test_fund_repository import (
    DAY,
    Match,
    _assembly,
    _quota_trade,
    day,
    match,
)

stats = repository.achievements


def second_player(match: Match) -> int:
    user = repository.user.create_user(client("Bia"), "Bia")
    return repository.player.create(match.simulation_id, {user.id: "chart-2"})[user.id]


def test_founding_counts_for_the_founder_only(match: Match):
    other = second_player(match)

    assert stats.founded_funds(match.simulation_id, match.player_id) == 1
    assert stats.founded_funds(match.simulation_id, other) == 0


def test_holders_leave_out_the_manager_and_who_sold_everything(match: Match):
    other = second_player(match)
    repository.event.insert_many(
        [
            _quota_trade(match, match.player_id, DAY),
            _quota_trade(match, other, DAY),
        ]
    )

    assert stats.fund_holder_counts(match.simulation_id, match.player_id) == [1]
    assert stats.fund_holder_counts(match.simulation_id, other) == []


def test_net_assets_is_the_biggest_close_of_the_fund(match: Match):
    repository.venture.save_day(match.fund.id, day(DAY, nav="100"))
    repository.venture.save_day(match.fund.id, day(date(2020, 1, 7), nav="250"))

    assert stats.fund_net_assets(match.simulation_id, match.player_id) == Decimal(
        250_000
    )
    assert stats.fund_net_assets(match.simulation_id, second_player(match)) == 0


def _issuance(match: Match, buyers: list[int | None]) -> None:
    issuance = repository.venture.create_issuance(
        match.fund.id,
        FundIssuanceDTO(
            id=0,
            announced_on=DAY,
            quotas=Decimal(100),
            price=Decimal(10),
            preference_ends_on=DAY,
            ends_on=DAY,
            sold=Decimal(0),
            closed_on=None,
            book_price=None,
        ),
        [
            VentureIssuanceRightDTO(
                player_id=match.player_id, rights=Decimal(100), bought=Decimal(0)
            )
        ],
    )
    for buyer in buyers:
        repository.venture.record_offer_sale(
            match.fund.id,
            VentureOfferSaleDTO(
                day=DAY,
                buyer_player_id=buyer,
                quotas=Decimal(50),
                price=Decimal(10),
                issuance_id=issuance.id,
            ),
        )


def test_offer_sold_out_to_players_counts(match: Match):
    _issuance(match, [match.player_id, second_player(match)])

    assert stats.sold_out_offers(match.simulation_id, match.player_id) == 1


def test_offer_the_market_took_part_of_does_not_count(match: Match):
    _issuance(match, [match.player_id, None])

    assert stats.sold_out_offers(match.simulation_id, match.player_id) == 0


def _closed_assembly(
    match: Match, agenda: FundAssemblyAgenda, status: FundAssemblyStatus, convener: int
):
    is_swap = agenda is FundAssemblyAgenda.REPLACE_MANAGER
    partner = None
    if agenda is FundAssemblyAgenda.MERGE:
        stock = repository.venture.claim_stock(
            match.simulation_id, "ZETA11", "Zeta", AssetClass.FUND
        )
        assert stock is not None
        partner = repository.fund.create(
            simulation_id=match.simulation_id,
            stock=stock,
            client_id=uuid4(),
            founder_player_id=convener,
            manager_player_id=convener,
            management_fee=Decimal("0.02"),
            performance_fee=Decimal("0.20"),
        ).id
    created = repository.fund.create_assembly(
        match.fund.id,
        _assembly(match, FundAssemblyStatus.VOTING).model_copy(
            update={
                "agenda": agenda,
                "convener_player_id": convener,
                "candidate_player_id": convener if is_swap else None,
                "partner_fund_id": partner,
            }
        ),
    )
    repository.fund.save_assembly(
        created.model_copy(update={"status": status, "closed_on": DAY})
    )
    return created


def test_only_the_deposed_manager_is_deposed(match: Match):
    proposer = second_player(match)
    _closed_assembly(
        match,
        FundAssemblyAgenda.REPLACE_MANAGER,
        FundAssemblyStatus.REPLACED,
        proposer,
    )

    assert stats.deposed_as_manager(match.simulation_id, match.player_id) == 1
    assert stats.deposed_as_manager(match.simulation_id, proposer) == 0


def test_a_kept_manager_was_not_deposed(match: Match):
    _closed_assembly(
        match,
        FundAssemblyAgenda.REPLACE_MANAGER,
        FundAssemblyStatus.KEPT,
        second_player(match),
    )

    assert stats.deposed_as_manager(match.simulation_id, match.player_id) == 0


def _vote(match: Match, assembly_id: int, player_id: int, in_favor: bool) -> None:
    repository.venture.save_assembly_vote(
        assembly_id,
        VentureAssemblyVoteDTO(player_id=player_id, in_favor=in_favor, voted_on=DAY),
    )


def test_merger_counts_the_in_favor_votes_of_an_approved_merge(match: Match):
    proposer = second_player(match)
    merge = _closed_assembly(
        match, FundAssemblyAgenda.MERGE, FundAssemblyStatus.APPROVED, proposer
    )
    _vote(match, merge.id, match.player_id, True)
    _vote(match, merge.id, proposer, False)

    assert stats.approved_merger_votes(match.simulation_id, match.player_id) == 1
    assert stats.approved_merger_votes(match.simulation_id, proposer) == 0


def test_a_rejected_merge_gives_nothing(match: Match):
    merge = _closed_assembly(
        match,
        FundAssemblyAgenda.MERGE,
        FundAssemblyStatus.REJECTED,
        second_player(match),
    )
    _vote(match, merge.id, match.player_id, True)

    assert stats.approved_merger_votes(match.simulation_id, match.player_id) == 0
