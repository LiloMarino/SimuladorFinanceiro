from datetime import date, timedelta
from pathlib import Path
from typing import Any

import httpx2
import pytest

from scripts.guided import recorder as recorder_module
from scripts.guided.recipes.election import Election
from scripts.guided.recipes.fund import Fund
from scripts.guided.recipes.government import Government
from scripts.guided.recorder import (
    SCRIPT_TYPES,
    FrameStep,
    NewMatch,
    Read,
    Recipe,
    Recorder,
    read,
)


class CreditRecipe(Recipe):
    origin = NewMatch({})
    output = SCRIPT_TYPES.parent / "fixtures" / "fake.frames.ts"

    def reads(self, recorder: Recorder) -> list[Read]:
        return [read("/api/credit"), read("/api/settings")]

    def run(self, recorder: Recorder) -> None:
        pass


class FakeApp(Recorder):
    """O gravador com um app de mentira no lugar do HTTP: um pregão por play."""

    def __init__(self, pause_on: date | None = None) -> None:
        super().__init__("http://app", "ana", CreditRecipe())
        self.day = date(2019, 1, 28)
        self.pause_on = pause_on
        self.pause_reason: str | None = "HOST"
        self.speeds: list[int] = []
        self.debt = "0"
        # Pregões que passam entre o gravador ver o dia virar e a pausa valer
        self.days_until_pause = 0

    def call(self, method: str, path: str, body: Any = None) -> Any:
        if path == "/api/set-speed":
            self.speeds.append(body["speed"])
            if body["speed"]:
                self.day += timedelta(days=1)
                paused = self.day == self.pause_on
                self.pause_reason = "CAMPAIGN_OPENED" if paused else None
            else:
                self.day += timedelta(days=self.days_until_pause)
                self.pause_reason = "HOST"
            return None
        if path == "/api/get-simulation-state":
            return {
                "current_date": self.day.isoformat(),
                "pause_reason": self.pause_reason,
            }
        if path == "/api/portfolio":
            return {"day": self.day.isoformat()}
        if path == "/api/settings":
            return {"debug": True}
        return {"debt": self.debt, "nickname": "ana"}

    def send(self, method: str, path: str, body: Any = None) -> httpx2.Response:
        self.debt = body["amount"]
        return httpx2.Response(204)


@pytest.fixture(autouse=True)
def no_waiting(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(recorder_module.time, "sleep", lambda _: None)


def paths(frame: dict[str, Any]) -> list[str]:
    return [route["path"] for route in frame["routes"]]


def test_the_frame_keeps_only_what_changed() -> None:
    app = FakeApp()
    app.snapshot("inicio")
    app.snapshot("igual")

    assert paths(app.frames[0]) == [
        "/api/credit",
        "/api/settings",
        "/api/get-simulation-state",
    ]
    assert paths(app.frames[1]) == []
    assert app.frames[0]["routes"][1]["response"] == {"debug": False}


def test_the_action_answer_is_recorded_every_time_even_without_body() -> None:
    app = FakeApp()
    app.act("primeiro", "post", "/api/credit/loans", {"amount": "10"})
    app.act("segundo", "post", "/api/credit/loans", {"amount": "10"})

    answer = {
        "method": "post",
        "path": "/api/credit/loans",
        "url": "/api/credit/loans",
        "status": 204,
    }
    assert app.frames[0]["routes"][-1] == answer
    assert app.frames[1]["routes"] == [answer]


def test_fast_forward_reads_the_screens_at_month_turn_and_at_the_end() -> None:
    app = FakeApp()
    app.snapshot("inicio")
    app.debt = "5"
    app.fast_forward(date(2019, 2, 2))

    passage = app.frames[1:]
    assert [frame["date"] for frame in passage] == [
        "2019-01-29",
        "2019-01-30",
        "2019-01-31",
        "2019-02-01",
        "2019-02-02",
    ]
    assert all(frame["passage"] for frame in passage)
    # A dívida mudou antes da passagem: ela aparece no quadro que relê as telas
    assert ["/api/credit" in paths(frame) for frame in passage] == [
        False,
        False,
        False,
        True,
        False,
    ]
    assert all("/api/portfolio" in paths(frame) for frame in passage)


def test_fast_forward_by_week_makes_one_frame_every_five_days() -> None:
    app = FakeApp()
    app.fast_forward(date(2019, 2, 9), step=FrameStep.WEEK)

    assert [frame["date"] for frame in app.frames] == [
        "2019-02-02",
        "2019-02-07",
        "2019-02-09",
    ]


def test_fast_forward_without_monthly_screens_reads_them_only_at_the_end() -> None:
    app = FakeApp()
    app.fast_forward(date(2019, 2, 2), monthly_screens=False)

    assert ["/api/credit" in paths(frame) for frame in app.frames] == [
        False,
        False,
        False,
        False,
        True,
    ]


def test_discard_makes_the_recording_start_at_the_next_frame() -> None:
    app = FakeApp()
    app.snapshot("antes")
    app.discard()
    app.snapshot("inicio")

    assert len(app.frames) == 1
    # A 1ª leitura depois do descarte volta a trazer todas as telas
    assert "/api/credit" in paths(app.frames[0])


def test_the_match_pause_gets_its_own_frame_and_keeps_its_reason() -> None:
    app = FakeApp(pause_on=date(2019, 1, 30))
    app.fast_forward(date(2019, 2, 5), step=FrameStep.WEEK)

    paused = app.frames[0]
    assert paused["date"] == "2019-01-30"
    state = next(r for r in paused["routes"] if r["path"].endswith("state"))
    assert state["response"]["pause_reason"] == "CAMPAIGN_OPENED"
    assert "/api/credit" in paths(paused)
    # No dia da pausa o gravador não manda a velocidade 0
    assert [speed > 0 for speed in app.speeds[:4]] == [True, False, True, True]


def test_a_day_that_slips_past_the_pause_stops_the_recording() -> None:
    app = FakeApp()
    app.days_until_pause = 1

    with pytest.raises(RuntimeError, match="A pausa chegou tarde"):
        app.next_day()


def test_the_module_shows_display_names_and_declares_its_routes() -> None:
    app = FakeApp()
    app.match_name = "Guiada 01020304"
    app.simulation_id = 7
    app.act("emprestimo", "post", "/api/credit/loans", {"amount": "10"})

    body = app.render("fake")

    assert '"nickname":"Você"' in body
    assert '"nickname":"ana"' not in body
    assert 'import type { GuidedFrame } from "../script-types";' in body
    assert 'export const recording = {"simulationId":7} as const;' in body
    assert body.endswith(
        'satisfies GuidedFrame<"/api/credit" | "/api/get-simulation-state"'
        ' | "/api/settings", "/api/credit/loans">[];\n'
    )


def test_a_module_without_actions_declares_no_send_route() -> None:
    app = FakeApp()
    app.recipe.output = Path(SCRIPT_TYPES.parent.parent, "scripts", "fake.frames.ts")
    app.snapshot("inicio")

    body = app.render("fake")

    assert 'from "../lib/script-types";' in body
    assert body.endswith('"/api/settings", never>[];\n')


def test_the_nickname_inside_a_sentence_also_becomes_the_display_name() -> None:
    app = FakeApp()

    renamed = app.rename({"title": "ana (PRA) vence", "place": "Goiana"})

    assert renamed == {"title": "Você (PRA) vence", "place": "Goiana"}


def election_panel(
    *, finalists: list[int] | None = None, winner: int = 4, round_number: int = 2
) -> dict[str, Any]:
    return {
        "my_party": {"party_id": 4},
        "runoff_race": {"finalists": finalists} if finalists else None,
        "last_result": {"round": round_number, "winner": winner},
    }


def poll(group: int, overall: int) -> dict[str, Any]:
    def entries(points: int) -> list[dict[str, Any]]:
        return [{"party_id": 4, "points": f"{points}.20"}]

    return {
        "entries": entries(overall),
        "groups": [{"group": "WELFARE", "entries": entries(group)}],
    }


def test_the_election_recording_needs_a_runoff_won_by_the_player() -> None:
    panel = election_panel(finalists=[1, 4])

    Election.check_runoff(panel)
    Election.check_victory(panel)


@pytest.mark.parametrize("finalists", [None, [1, 2]])
def test_the_election_recording_refuses_a_match_without_the_player_in_the_runoff(
    finalists: list[int] | None,
) -> None:
    with pytest.raises(RuntimeError, match="nada foi gravado"):
        Election.check_runoff(election_panel(finalists=finalists))


@pytest.mark.parametrize(("winner", "round_number"), [(1, 2), (4, 1)])
def test_the_election_recording_refuses_a_runoff_the_player_did_not_win(
    winner: int, round_number: int
) -> None:
    panel = election_panel(winner=winner, round_number=round_number)

    with pytest.raises(RuntimeError, match="não venceu o 2º turno"):
        Election.check_victory(panel)


def test_the_election_recording_needs_an_event_that_worked() -> None:
    Election.check_event({"entry": {"band": "NORMAL"}})

    with pytest.raises(RuntimeError, match="dado do evento foi fraco"):
        Election.check_event({"entry": {"band": "WEAK"}})


def test_the_election_recording_needs_a_poll_that_shows_the_event() -> None:
    def panel(after: dict[str, Any]) -> dict[str, Any]:
        return {"my_party": {"party_id": 4}, "polls": [poll(30, 21), after]}

    Election.check_poll(panel(poll(32, 21)))

    for flat_group_or_falling_overall in (poll(31, 22), poll(36, 20)):
        with pytest.raises(RuntimeError, match="não mostra alta"):
            Election.check_poll(panel(flat_group_or_falling_overall))


def government_panel(
    *,
    low: int = 53,
    high: int = 53,
    chance: float = 1,
    state: str = "FULFILLED",
    welfare: int = 60,
) -> dict[str, Any]:
    vote = {"low": low, "high": high, "needed": 51, "pass_chance": chance}
    return {
        "queue": [{"kind": "WELFARE_SPENDING", "status": "QUEUED", "vote": vote}],
        "promises": {
            "items": [{"promise": {"kind": "WELFARE_SPENDING"}, "state": state}]
        },
        "approval": {"groups": [{"group": "WELFARE", "satisfaction": welfare}]},
    }


def test_the_government_recording_needs_votes_missing_before_the_deal() -> None:
    Government.check_short(government_panel(low=27, high=27, chance=0))

    for panel in (government_panel(), government_panel(low=40, high=52, chance=0)):
        with pytest.raises(RuntimeError, match="já passa sem acordo"):
            Government.check_short(panel)


def test_the_government_recording_needs_the_deal_to_be_accepted() -> None:
    def base(status: str) -> dict[str, Any]:
        return {"my_deal": None, "deals": [{"abbr": "ACI", "status": status}]}

    Government.check_deal(base("ACTIVE"))

    with pytest.raises(RuntimeError, match="não fechou o acordo"):
        Government.check_deal(base("PENDING"))


def test_the_government_recording_needs_a_majority_after_the_deal() -> None:
    Government.check_majority(government_panel())

    with pytest.raises(RuntimeError, match="segue reprovando"):
        Government.check_majority(government_panel(low=27, high=27, chance=0))


def test_the_government_recording_needs_the_measure_approved() -> None:
    Government.check_approved({"status": "APPROVED"})

    with pytest.raises(RuntimeError, match="não aprovou a medida"):
        Government.check_approved({"status": "REJECTED"})


def test_the_government_recording_needs_the_promise_fulfilled() -> None:
    Government.check_fulfilled(government_panel())

    with pytest.raises(RuntimeError, match="não consta como cumprida"):
        Government.check_fulfilled(government_panel(state="PENDING"))


@pytest.mark.parametrize(("before", "after"), [(60, 67), (52, 58), (62, 67)])
def test_the_government_recording_needs_a_fall_and_then_a_rise_in_approval(
    before: int, after: int
) -> None:
    Government.check_approval(
        government_panel(welfare=60),
        government_panel(welfare=52),
        government_panel(welfare=67),
    )

    with pytest.raises(RuntimeError, match="queda e depois alta"):
        Government.check_approval(
            government_panel(welfare=60),
            government_panel(welfare=before),
            government_panel(welfare=after),
        )


def test_the_government_recording_keeps_the_charts_short() -> None:
    recipe = Government()
    days = list(range(1, 51))
    points = list(range(30))

    history = recipe.trim("/api/portfolio/history", days)
    economy = recipe.trim("/api/economy", {"points": points})

    assert history == [1, 22, 43, 50]
    assert economy == {"points": points[-24:]}


def fund_page(
    quotas: int = 1120,
    maker: int = 120,
    monthly: str = "112.67",
    attracts: tuple[str, ...] = ("growth",),
) -> dict[str, Any]:
    return {
        "quotas": str(quotas),
        "my_quotas": "1000",
        "maker_quotas": str(maker),
        "fees": {"management_monthly_estimate": monthly},
        "audiences": {"attracts": list(attracts)},
    }


def first_year(
    fund_return: str = "0.16", paid_months: int = 12, **page: Any
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    """O retorno, os meses e a página da gestora no fim do primeiro ano."""
    months = [{"paid": "100" if n < paid_months else "0"} for n in range(12)]
    returns = {"since_listing": {"fund_return": fund_return, "cdi_return": "0.13"}}
    return returns, {"months": months}, fund_page(**page)


def test_the_fund_recording_accepts_the_match_the_text_tells() -> None:
    Fund.check_offer(fund_page())
    Fund.check_year(*first_year())
    Fund.check_issuance(fund_page(), fund_page(quotas=1483, monthly="171.73"))


def test_the_fund_recording_needs_investors_in_the_offer() -> None:
    with pytest.raises(RuntimeError, match="Nada foi gravado"):
        Fund.check_offer(fund_page(maker=0))


@pytest.mark.parametrize(
    "year",
    [
        first_year(fund_return="0.13"),
        first_year(paid_months=5),
        first_year(attracts=("income",)),
    ],
    ids=["abaixo do CDI", "poucos meses com rendimento", "outro público"],
)
def test_the_fund_recording_needs_the_first_year_the_text_reads(
    year: tuple[dict[str, Any], dict[str, Any], dict[str, Any]],
) -> None:
    with pytest.raises(RuntimeError, match="Nada foi gravado"):
        Fund.check_year(*year)


@pytest.mark.parametrize(
    "after",
    [
        fund_page(quotas=1420, monthly="171.73"),
        fund_page(quotas=1720, monthly="171.73"),
        fund_page(quotas=1483, monthly="112.67"),
    ],
    ids=["metade ou menos", "sem sobra", "taxa parada"],
)
def test_the_fund_recording_needs_the_issuance_the_text_tells(
    after: dict[str, Any],
) -> None:
    with pytest.raises(RuntimeError, match="Nada foi gravado"):
        Fund.check_issuance(fund_page(), after)


def test_the_fund_recording_needs_the_founder_to_be_diluted() -> None:
    after = {**fund_page(quotas=1483, monthly="171.73"), "my_quotas": "1400"}
    with pytest.raises(RuntimeError, match="parte do fundador"):
        Fund.check_issuance(fund_page(), after)
