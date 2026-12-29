"""Os acordos de apoio por emenda: preço da cadeira, resposta do computador, grupos atingidos e prazo."""

from datetime import date
from decimal import Decimal

from backend.core.enum import DealStatus, VoterGroup, VoterValue
from backend.features.government import deals

STABILITY, DEVELOPMENT, PUBLIC_SERVICE = (
    VoterValue.STABILITY,
    VoterValue.DEVELOPMENT,
    VoterValue.PUBLIC_SERVICE,
)


def make_deal(**fields) -> deals.Deal:
    base = dict(
        id=1,
        bloc_key=-1,
        party_id=None,
        abbr="ACI",
        seats=10,
        ratio=Decimal("0.0005"),
        proposed=date(2022, 3, 1),
        proposer_id=1,
    )
    return deals.Deal(**{**base, **fields})


def test_a_seat_costs_five_thousandths_of_a_percent_of_gdp_a_year():
    assert deals.price("ACI", 10) == Decimal("0.0005")
    assert deals.price("ACI", 0) == 0


def test_the_centrao_charges_one_and_a_half_times():
    assert deals.price(deals.CENTRAO, 10) == Decimal("0.00075")


def test_the_centrao_always_accepts_and_the_others_need_two_shared_flags():
    government = (STABILITY, DEVELOPMENT, PUBLIC_SERVICE)
    assert deals.computer_accepts(deals.CENTRAO, (), government)
    assert deals.computer_accepts("MNV", (DEVELOPMENT, PUBLIC_SERVICE), government)
    assert not deals.computer_accepts("ACI", (STABILITY,), government)
    assert not deals.computer_accepts("ACI", None, government)


def test_the_strongest_group_takes_the_full_weight_and_the_others_a_share():
    mix = {g: Decimal(0) for g in VoterGroup}
    mix[VoterGroup.RETIREES] = Decimal("0.4")
    mix[VoterGroup.PUBLIC_SERVANTS] = Decimal("0.2")

    weights = deals.group_weights(mix)

    assert weights[VoterGroup.RETIREES] == 1
    assert weights[VoterGroup.PUBLIC_SERVANTS] == Decimal("0.5")
    assert weights[VoterGroup.INVESTORS] == 0
    assert deals.strongest_groups(mix) == [
        VoterGroup.RETIREES,
        VoterGroup.PUBLIC_SERVANTS,
    ]
    assert deals.break_rejection(mix)[VoterGroup.RETIREES] == deals.BREAK_REJECTION
    assert deals.month_support(mix)[VoterGroup.PUBLIC_SERVANTS] == Decimal("0.5")


def test_a_bloc_without_a_mix_weighs_every_group_the_same():
    weights = deals.group_weights({})

    assert set(weights.values()) == {Decimal(1)}


def test_the_demand_adds_half_on_top_of_the_current_price():
    ratio = Decimal("0.0010")

    first = deals.demanded(ratio)

    assert first == Decimal("0.0015")
    assert deals.demanded(first) == Decimal("0.00225")


def test_the_government_is_weak_only_below_the_limit_the_caller_passes():
    assert deals.is_weak(34, 35)
    assert not deals.is_weak(35, 35)
    assert deals.is_weak(40, 45)


def test_the_approval_recovers_only_above_forty_five():
    assert not deals.has_recovered(45)
    assert deals.has_recovered(46)


def test_a_declined_proposal_waits_thirty_days():
    assert deals.retry_from(date(2022, 3, 1)) == date(2022, 3, 31)


def test_the_deal_covers_its_term_and_only_the_active_one_is_in_force():
    deal = make_deal(
        status=DealStatus.ACTIVE, start=date(2022, 3, 2), end=date(2022, 9, 1)
    )

    assert deal.covers(date(2022, 3, 2)) and deal.covers(date(2022, 9, 1))
    assert not deal.covers(date(2022, 9, 2))
    assert deal.in_force(date(2022, 5, 1))

    deal.status = DealStatus.BROKEN
    assert deal.covers(date(2022, 5, 1))
    assert not deal.in_force(date(2022, 5, 1))


def test_a_proposal_that_was_not_answered_pays_nothing():
    pending = make_deal()

    assert not pending.covers(date(2022, 4, 1))
    assert deals.amendments([pending], date(2022, 4, 1)) == 0


def test_amendments_add_up_the_deals_that_covered_the_reference_day():
    first = make_deal(
        status=DealStatus.ACTIVE, start=date(2022, 3, 2), end=date(2022, 9, 1)
    )
    second = make_deal(
        id=2,
        ratio=Decimal("0.001"),
        status=DealStatus.ACTIVE,
        start=date(2022, 5, 1),
        end=date(2022, 10, 31),
    )

    assert deals.amendments([first, second], date(2022, 4, 1)) == Decimal("0.0005")
    assert deals.amendments([first, second], date(2022, 6, 1)) == Decimal("0.0015")
    assert deals.amendments([first, second], date(2022, 12, 1)) == 0


def test_a_deal_with_no_answer_deadline_is_the_computers():
    assert make_deal().is_computer
    assert not make_deal(answer_by=date(2022, 3, 16)).is_computer


def test_dismissing_a_minister_rejects_half_of_what_a_break_does():
    mix = {g: Decimal(0) for g in VoterGroup}
    mix[VoterGroup.RETIREES] = Decimal("0.4")
    mix[VoterGroup.PUBLIC_SERVANTS] = Decimal("0.2")

    rejection = deals.dismissal_rejection(mix)

    assert rejection[VoterGroup.RETIREES] == 4
    assert rejection[VoterGroup.PUBLIC_SERVANTS] == 2
    assert rejection[VoterGroup.INVESTORS] == 0
