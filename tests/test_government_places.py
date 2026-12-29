from datetime import date
from decimal import Decimal

import pytest

from backend.core.enum import BrazilState, Region, VoterGroup
from backend.features.government import places, poll_panel, voters
from backend.features.government.voters import GroupVote, Vote

# As fatias das regiões no eleitorado dos 27 estados (TSE 2022), em pontos percentuais
REGION_SHARES = {
    Region.NORTH: 8.06,
    Region.NORTHEAST: 27.22,
    Region.MIDWEST: 7.41,
    Region.SOUTHEAST: 42.83,
    Region.SOUTH: 14.48,
}
SEED = 7
DAY = date(2021, 6, 30)


def national_vote() -> Vote:
    """Um país em que cada grupo vota de um jeito: o partido 1 puxa os pobres, o 2 os ricos."""
    groups = {
        VoterGroup.WELFARE: {1: Decimal(70), 2: Decimal(10)},
        VoterGroup.RETIREES: {1: Decimal(45), 2: Decimal(35)},
        VoterGroup.FORMAL_WORKERS: {1: Decimal(40), 2: Decimal(40)},
        VoterGroup.PUBLIC_SERVANTS: {1: Decimal(35), 2: Decimal(45)},
        VoterGroup.ENTREPRENEURS: {1: Decimal(20), 2: Decimal(65)},
        VoterGroup.INVESTORS: {1: Decimal(10), 2: Decimal(80)},
    }
    return voters.combine(
        {
            g: GroupVote(shares=t, undecided=Decimal(100) - sum(t.values()))
            for g, t in groups.items()
        }
    )


def test_every_state_mixture_adds_up_to_one():
    for state in BrazilState:
        assert float(sum(places.MIXTURES[state].values())) == pytest.approx(
            1, abs=1e-12
        )


def test_weighted_mixtures_close_the_national_weights():
    for group in VoterGroup:
        total = sum(places.share(s) * places.MIXTURES[s][group] for s in BrazilState)
        assert float(total) == pytest.approx(float(voters.WEIGHTS[group]), abs=1e-9)


def test_region_shares_follow_the_electorate():
    for region, expected in REGION_SHARES.items():
        assert float(places.share(region)) * 100 == pytest.approx(expected, abs=0.01)
    assert float(sum(places.share(r) for r in Region)) == pytest.approx(1)


def test_region_mixture_is_the_electorate_weighted_average_of_its_states():
    region = Region.NORTHEAST
    mixture = places.mixture(region)
    assert float(sum(mixture.values())) == pytest.approx(1, abs=1e-12)
    low = min(places.MIXTURES[s][VoterGroup.WELFARE] for s in places.states_of(region))
    high = max(places.MIXTURES[s][VoterGroup.WELFARE] for s in places.states_of(region))
    assert low <= mixture[VoterGroup.WELFARE] <= high


def test_poorer_states_hold_more_welfare_than_richer_ones():
    welfare = {s: places.MIXTURES[s][VoterGroup.WELFARE] for s in BrazilState}
    assert welfare[BrazilState.PI] > welfare[BrazilState.SP]
    assert welfare[BrazilState.BA] > welfare[BrazilState.SC]


def test_margin_follows_the_size_of_the_state():
    assert places.margin(BrazilState.SP) == 3
    assert places.margin(BrazilState.BA) == 5
    assert places.margin(BrazilState.AC) == 12
    assert places.margin(Region.SOUTH) == 4
    assert places.margin(Region.NORTH) == 5
    assert places.margin(Region.MIDWEST) == 5


def test_tab_order_runs_from_the_biggest_electorate_to_the_smallest():
    assert places.TAB_ORDER[0] is BrazilState.SP
    assert len(places.TAB_ORDER) == len(BrazilState)
    sizes = [places.ELECTORATE[s] for s in places.TAB_ORDER]
    assert sizes == sorted(sizes, reverse=True)


def test_every_state_belongs_to_one_region():
    assert set(places.REGION_OF) == set(BrazilState)
    assert sum(len(places.states_of(r)) for r in Region) == len(BrazilState)


def vote_of(shares: dict[int, int]) -> Vote:
    """Um país com a intenção dada, inclinada para lados diferentes em cada grupo."""
    groups = {}
    for i, group in enumerate(VoterGroup):
        tilted = {
            pid: Decimal(value) * (1 + Decimal((pid + i) % 3 - 1) / 10)
            for pid, value in shares.items()
        }
        undecided = Decimal(100) - sum(tilted.values())
        groups[group] = GroupVote(shares=tilted, undecided=undecided)
    return voters.combine(groups)


RACES = {
    "segundo turno": {1: 44, 2: 43},
    "três partidos": {1: 33, 2: 31, 3: 20},
    "com nanicos": {1: 40, 2: 36, 3: 12, 4: 2, 5: 1, 6: 0},
    "nove partidos": {1: 22, 2: 20, 3: 14, 4: 10, 5: 8, 6: 6, 7: 4, 8: 2, 9: 1},
}


@pytest.mark.parametrize("shares", RACES.values(), ids=list(RACES))
def test_the_states_add_up_to_the_poll_of_the_country(shares):
    exact = vote_of(shares)
    for seed in range(40):
        country = poll_panel.publish(exact, DAY, seed, True)
        whole = sum(country.total.values()) + country.undecided
        votes = poll_panel.places_vote(exact, DAY, seed, True)
        states = {s: votes[s] for s in BrazilState}
        for pid, wanted in country.total.items():
            mean = sum(places.share(s) * v.total[pid] for s, v in states.items())
            assert abs(mean - wanted) < Decimal("0.01")
        mean = sum(places.share(s) * v.undecided for s, v in states.items())
        assert abs(mean - country.undecided) < Decimal("0.01")
        for vote in states.values():
            assert min(*vote.total.values(), vote.undecided) >= 0
            added = sum(vote.total.values()) + vote.undecided
            assert abs(added - whole) < Decimal("0.001")


def test_few_state_numbers_leave_the_margin():
    outside = numbers = 0
    for shares in RACES.values():
        exact = vote_of(shares)
        truth = poll_panel.places_vote(exact, DAY, SEED, False)
        for seed in range(40):
            votes = poll_panel.places_vote(exact, DAY, seed, True)
            for state in BrazilState:
                for pid, value in votes[state].total.items():
                    numbers += 1
                    gap = abs(value - truth[state].total[pid])
                    outside += gap > places.margin(state)
    assert outside / numbers < 0.1


def test_the_region_is_the_average_of_its_states():
    votes = poll_panel.places_vote(national_vote(), DAY, SEED, True)
    for region in Region:
        states = places.states_of(region)
        whole = places.electorate(region)
        for pid, value in votes[region].total.items():
            mean = sum(places.ELECTORATE[s] * votes[s].total[pid] for s in states)
            assert float(value) == pytest.approx(float(mean / whole))


def test_places_vote_repeats_for_the_same_seed():
    exact = national_vote()
    first = poll_panel.places_vote(exact, DAY, SEED, True)
    again = poll_panel.places_vote(exact, DAY, SEED, True)
    assert set(first) == set(places.all_places())
    assert all(first[p].total == again[p].total for p in first)


def test_places_vote_without_margin_is_the_exact_mixture():
    exact = national_vote()
    local = poll_panel.places_vote(exact, DAY, SEED, False)[BrazilState.PI]
    assert (
        local.total
        == voters.combine(exact.groups, weights=places.MIXTURES[BrazilState.PI]).total
    )


def test_poorer_state_leans_to_the_party_of_the_poor():
    votes = poll_panel.places_vote(national_vote(), DAY, SEED, False)
    poor, rich = votes[BrazilState.PI], votes[BrazilState.SP]
    assert poor.total[1] > rich.total[1]
    assert poor.total[2] < rich.total[2]
