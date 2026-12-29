"""As prévias entregues pelo tempo real, com o broker de verdade e uma simulação de mentira."""

from __future__ import annotations

import asyncio
from decimal import Decimal
from types import SimpleNamespace
from typing import Any, cast
from uuid import UUID, uuid4

import pytest
from fastapi import HTTPException
from socketio import AsyncServer

from backend.core.exceptions.http_exceptions import NotFoundError
from backend.core.runtime.realtime_broker_manager import RealtimeBrokerManager
from backend.core.runtime.user_manager import UserManager
from backend.features.realtime import ws_broker
from backend.features.realtime.ws_broker import SocketBroker
from backend.features.simulation import (
    bank_preview_kinds,
    company_preview_kinds,
    credit_preview_kinds,
    fixed_income_preview_kinds,
    fund_preview_kinds,
    strategy_preview_kinds,
)
from backend.features.simulation.bank_preview_kinds import (
    BANK_BUYBACK,
    BANK_ISSUANCE,
    BANK_OFFER,
    BANK_SUBSCRIPTION,
)
from backend.features.simulation.company_preview_kinds import (
    COMPANY_BUYBACK,
    COMPANY_DEBT,
    COMPANY_ISSUANCE,
    COMPANY_OFFER,
    COMPANY_PLAN,
    COMPANY_SUBSCRIPTION,
)
from backend.features.simulation.credit_preview_kinds import (
    LOAN_QUOTE,
    PAYROLL_QUOTE,
    PREPAYMENT,
)
from backend.features.simulation.fixed_income_preview_kinds import (
    DEBENTURE_SALE,
    REDEMPTION_QUOTE,
    TREASURY_SALE,
    redemption_subject,
)
from backend.features.simulation.fund_preview_kinds import (
    AUDIENCES,
    BUYBACK,
    DIRECTED,
    ISSUANCE,
    MERGE,
    SUBSCRIPTION,
)
from backend.features.simulation.preview_feed import PreviewFeed
from backend.features.simulation.strategy_preview_kinds import (
    STRATEGY_SIGNAL,
    STRATEGY_VIEW,
    signal_subject,
)

# A gestora, o banco e a empresa têm o mesmo número: cada conta é de um deles
FUND = 7
BANK = 7
COMPANY = 7
LOAN = uuid4()
TITLE = uuid4()
DEBENTURE = uuid4()

EVENT_DTOS = {
    fund_preview_kinds: (
        "FundIssuancePreviewEventDTO",
        "FundSubscriptionPreviewEventDTO",
        "FundDirectedPreviewEventDTO",
        "FundMergePreviewEventDTO",
        "FundBuybackPreviewEventDTO",
        "FundAudiencesPreviewEventDTO",
    ),
    bank_preview_kinds: (
        "BankOfferPreviewEventDTO",
        "BankIssuancePreviewEventDTO",
        "FundSubscriptionPreviewEventDTO",
        "BankBuybackPreviewEventDTO",
    ),
    company_preview_kinds: (
        "CompanyPlanPreviewEventDTO",
        "CompanyDebtPreviewEventDTO",
        "CompanyOfferPreviewEventDTO",
        "CompanyIssuancePreviewEventDTO",
        "FundSubscriptionPreviewEventDTO",
        "CompanyBuybackPreviewEventDTO",
    ),
    credit_preview_kinds: (
        "LoanQuotePreviewEventDTO",
        "PayrollQuotePreviewEventDTO",
        "PrepaymentPreviewEventDTO",
    ),
    fixed_income_preview_kinds: (
        "RedemptionQuotePreviewEventDTO",
        "TreasurySalePreviewEventDTO",
        "DebentureSalePreviewEventDTO",
    ),
    strategy_preview_kinds: (
        "StrategySignalPreviewEventDTO",
        "StrategyViewPreviewEventDTO",
    ),
}


class RecordingServer:
    def __init__(self) -> None:
        self.sent: list[tuple[str, str, Any]] = []
        self.broker: SocketBroker | None = None

    async def emit(self, event: str, payload: Any, to: str) -> None:
        self.sent.append((event, to, payload))

    def of(self, event: str) -> list[tuple[str, Any]]:
        return [(sid, payload) for name, sid, payload in self.sent if name == event]


class Payload:
    """Um DTO de mentira: o feed só pede o JSON dele."""

    def __init__(self, data: Any) -> None:
        self.data = data

    def to_json(self) -> Any:
        return self.data


class FakeSimulation:
    """O que o feed lê da partida: cada prévia devolve o que estiver programado, ou recusa."""

    def __init__(self) -> None:
        self.result: Any = "a"
        self.refusal: str | None = None
        self.calls: list[tuple[UUID, tuple]] = []

    def _ensure_funds(self) -> None:
        """A partida tem a expansão ligada."""

    def _ensure_banks(self) -> None:
        """A partida tem a expansão ligada."""

    def _ensure_companies(self) -> None:
        """A partida tem a expansão ligada."""

    def _answer(self, user: Any, *params: Any) -> Any:
        self.calls.append((user.client_id, params))
        if self.refusal is not None:
            raise HTTPException(409, self.refusal)
        return self.result

    def preview_fund_issuance(self, user: Any, _fund: int, quotas: Any) -> Any:
        return self._answer(user, quotas)

    def preview_fund_subscription(self, user: Any, _fund: int, quotas: Any) -> Any:
        return self._answer(user, quotas)

    def preview_fund_directed(self, user: Any, _fund: int, quotas: Any) -> Any:
        return self._answer(user, quotas)

    def preview_fund_merge(self, user: Any, _fund: int, daughter: Any) -> Any:
        return self._answer(user, daughter)

    def preview_fund_buyback(
        self, user: Any, _fund: int, quantity: Any, price: Any
    ) -> Any:
        return self._answer(user, quantity, price)

    def preview_fund_audiences(self, user: Any, _fund: int, rate: Any) -> Any:
        return self._answer(user, rate)

    def preview_bank_offer(self, user: Any, _bank: int, quotas: Any) -> Any:
        return self._answer(user, quotas)

    def preview_bank_issuance(self, user: Any, _bank: int, quotas: Any) -> Any:
        return self._answer(user, quotas)

    def preview_bank_subscription(self, user: Any, _bank: int, quotas: Any) -> Any:
        return self._answer(user, quotas)

    def preview_bank_buyback(
        self, user: Any, _bank: int, quantity: Any, price: Any
    ) -> Any:
        return self._answer(user, quantity, price)

    def preview_company_plan(self, user: Any, _company: int, plan: Any) -> Any:
        return self._answer(user, plan)

    def preview_company_debt(self, user: Any, _company: int, volume: Any) -> Any:
        return self._answer(user, volume)

    def preview_company_offer(self, user: Any, _company: int, quotas: Any) -> Any:
        return self._answer(user, quotas)

    def preview_company_issuance(self, user: Any, _company: int, quotas: Any) -> Any:
        return self._answer(user, quotas)

    def preview_company_subscription(
        self, user: Any, _company: int, quotas: Any
    ) -> Any:
        return self._answer(user, quotas)

    def preview_company_buyback(
        self, user: Any, _company: int, quantity: Any, price: Any
    ) -> Any:
        return self._answer(user, quantity, price)

    def get_strategy_signal(self, *params: Any) -> Any:
        # O sinal é do mercado: a partida não recebe o jogador
        return self._answer_account(None, *params)

    def get_strategy_view(self, user: Any, *params: Any) -> Any:
        return self._answer(user, "personal", *params)

    def get_fund_strategy_view(self, user: Any, *params: Any) -> Any:
        return self._answer(user, *params)

    def acting_client(self, client_id: UUID, account: int | None) -> Any:
        return client_id if account is None else ("gestora", account)

    def quote_loan(self, user: Any, acting: Any, *params: Any) -> Any:
        return self._answer(user, acting, *params)

    def quote_payroll(self, user: Any, acting: Any, *params: Any) -> Any:
        return self._answer(user, acting, *params)

    def preview_prepayment(self, user: Any, acting: Any, *params: Any) -> Any:
        return self._answer(user, acting, *params)

    def _answer_account(self, acting: Any, *params: Any) -> Any:
        return self._answer(SimpleNamespace(client_id=acting), *params)

    def get_fixed_asset(self, _acting: Any, asset_uuid: str) -> Any:
        return asset_uuid

    def quote_fixed_redemption(self, acting: Any, *params: Any) -> Any:
        return self._answer_account(acting, *params)

    def quote_treasury_sale(self, acting: Any, *params: Any) -> Any:
        return self._answer_account(acting, *params)

    def preview_debenture_sale(self, acting: Any, *params: Any) -> Any:
        return self._answer_account(acting, *params)


@pytest.fixture
def server(monkeypatch: pytest.MonkeyPatch) -> RecordingServer:
    recording = RecordingServer()
    broker = SocketBroker(cast(AsyncServer, recording))
    broker.bind_event_loop(cast(asyncio.AbstractEventLoop, object()))
    monkeypatch.setattr(
        ws_broker.asyncio,
        "run_coroutine_threadsafe",
        lambda coro, _loop: asyncio.run(coro),
    )
    monkeypatch.setattr(RealtimeBrokerManager, "get_broker", lambda: broker)
    monkeypatch.setattr(
        UserManager,
        "get_player",
        lambda client_id: SimpleNamespace(client_id=client_id, id=1),
    )
    # Os eventos reais têm a prévia inteira: o feed só repassa o que recebeu
    for module, names in EVENT_DTOS.items():
        for name in names:
            monkeypatch.setattr(
                module,
                name,
                lambda preview, refused, **params: Payload(
                    {
                        "params": tuple(params.values()),
                        "preview": preview,
                        "refused": refused,
                    }
                ),
            )
    recording.broker = broker
    return recording


def open_tab(server: RecordingServer, sid: str, events: list[str]) -> UUID:
    assert server.broker is not None
    client = uuid4()
    server.broker.register_client(client, sid)
    server.broker.update_subscription(sid, events)
    return client


@pytest.fixture
def sim() -> FakeSimulation:
    return FakeSimulation()


@pytest.fixture
def feed(sim: FakeSimulation) -> PreviewFeed:
    return PreviewFeed(cast(Any, sim))


def user_of(client: UUID) -> Any:
    return SimpleNamespace(client_id=client, id=1)


# Os pedidos das empresas
COMPANY_PARAMS: dict[Any, tuple] = {
    COMPANY_PLAN: ("plano",),
    COMPANY_DEBT: (Decimal(1000),),
    COMPANY_OFFER: (10,),
    COMPANY_ISSUANCE: (10,),
    COMPANY_SUBSCRIPTION: (10,),
    COMPANY_BUYBACK: (5, 12),
}

# Os pedidos das gestoras, dos bancos e das empresas: o aviso devolve os parâmetros como vieram
PARAMS: dict[Any, tuple] = {
    ISSUANCE: (10,),
    SUBSCRIPTION: (10,),
    DIRECTED: (10,),
    MERGE: (3,),
    BUYBACK: (5, 12),
    AUDIENCES: (0.5,),
    BANK_OFFER: (10,),
    BANK_ISSUANCE: (10,),
    BANK_SUBSCRIPTION: (10,),
    BANK_BUYBACK: (5, 12),
    **COMPANY_PARAMS,
}

SUBJECTS: dict[Any, str] = {
    **dict.fromkeys(PARAMS, str(FUND)),
    LOAN_QUOTE: "common",
    PAYROLL_QUOTE: "personal",
    PREPAYMENT: str(LOAN),
    REDEMPTION_QUOTE: redemption_subject("cdb", Decimal(100)),
    TREASURY_SALE: str(TITLE),
    DEBENTURE_SALE: str(DEBENTURE),
    STRATEGY_SIGNAL: signal_subject("rsi", "PETR4", False),
    STRATEGY_VIEW: "rsi",
}

CREDIT_PARAMS: dict[Any, tuple] = {
    LOAN_QUOTE: (Decimal(1000), 12, None),
    PAYROLL_QUOTE: (Decimal(1000), 12),
    PREPAYMENT: (LOAN, Decimal(100)),
}

# Os pedidos sobre uma posição: o Tesouro sem valor é o título inteiro
POSITION_PARAMS: dict[Any, tuple] = {
    REDEMPTION_QUOTE: ("cdb", Decimal(100)),
    TREASURY_SALE: (TITLE, None),
    DEBENTURE_SALE: (DEBENTURE, Decimal(100)),
}

# Os pedidos das estratégias: a estratégia, os parâmetros e, no sinal, o ativo
STRATEGY_PARAMS: dict[Any, tuple] = {
    STRATEGY_SIGNAL: ("rsi", {"period": 14}, "PETR4"),
    STRATEGY_VIEW: ("rsi", {"period": 14}),
}

REQUEST_PARAMS = PARAMS | CREDIT_PARAMS | POSITION_PARAMS | STRATEGY_PARAMS


def event_of(kind: Any) -> str:
    return f"{kind.prefix}:{SUBJECTS[kind]}"


def watch(
    feed: PreviewFeed,
    kind: Any,
    client: UUID,
    params: tuple | None = None,
    account: int | None = None,
) -> Any:
    """O pedido do cliente no assunto de sempre do tipo."""
    if params is None:
        params = REQUEST_PARAMS[kind]
    return feed.watch(kind, user_of(client), SUBJECTS[kind], params, account)


def test_the_request_answers_now_and_nothing_goes_out_until_something_changes(
    server: RecordingServer, sim: FakeSimulation, feed: PreviewFeed
) -> None:
    client = open_tab(server, "a", [event_of(ISSUANCE)])

    assert watch(feed, ISSUANCE, client) == "a"
    feed.flush()

    assert server.sent == []


@pytest.mark.parametrize("kind", list(PARAMS))
def test_each_preview_is_recalculated_with_the_request_params_for_who_subscribes(
    kind: Any, server: RecordingServer, sim: FakeSimulation, feed: PreviewFeed
) -> None:
    mine = open_tab(server, "a", [event_of(kind)])
    open_tab(server, "b", [event_of(kind)])
    watch(feed, kind, mine)
    sim.result = "b"

    feed.ventures_changed()
    feed.flush()

    [(sid, payload)] = server.of(event_of(kind))
    assert sid == "a"
    assert payload == {"params": PARAMS[kind], "preview": "b", "refused": None}


def test_a_preview_equal_to_the_last_one_is_not_sent_again(
    server: RecordingServer, sim: FakeSimulation, feed: PreviewFeed
) -> None:
    client = open_tab(server, "a", [event_of(ISSUANCE)])
    watch(feed, ISSUANCE, client)

    feed.ventures_changed()
    feed.flush()

    assert server.of(event_of(ISSUANCE)) == []


def test_a_refused_request_sends_the_reason_once(
    server: RecordingServer, sim: FakeSimulation, feed: PreviewFeed
) -> None:
    client = open_tab(server, "a", [event_of(SUBSCRIPTION)])
    watch(feed, SUBSCRIPTION, client)
    sim.refusal = "Oferta encerrada"

    feed.ventures_changed()
    feed.flush()
    feed.ventures_changed()
    feed.flush()

    [(_, payload)] = server.of(event_of(SUBSCRIPTION))
    assert payload == {
        "params": (10,),
        "preview": None,
        "refused": "Oferta encerrada",
    }


def test_a_request_refused_at_first_is_kept_and_the_preview_comes_when_it_fits(
    server: RecordingServer, sim: FakeSimulation, feed: PreviewFeed
) -> None:
    client = open_tab(server, "a", [event_of(DIRECTED)])
    sim.refusal = "Caixa insuficiente"
    with pytest.raises(HTTPException):
        watch(feed, DIRECTED, client)
    sim.refusal = None

    feed.ventures_changed()
    feed.flush()

    [(_, payload)] = server.of(event_of(DIRECTED))
    assert payload["preview"] == "a"


def test_a_request_without_permission_is_not_registered(
    server: RecordingServer, sim: FakeSimulation, feed: PreviewFeed
) -> None:
    client = open_tab(server, "a", [event_of(DIRECTED)])
    sim.refusal = "Só quem gere a gestora consulta"

    def forbid(*_: Any) -> Any:
        raise HTTPException(403, "Só quem gere a gestora consulta")

    sim.preview_fund_directed = forbid  # type: ignore[method-assign]
    with pytest.raises(HTTPException):
        watch(feed, DIRECTED, client)

    feed.ventures_changed()
    feed.flush()

    assert server.of(event_of(DIRECTED)) == []


def test_a_status_that_is_not_a_rule_refusal_does_not_go_out_as_refused(
    server: RecordingServer, sim: FakeSimulation, feed: PreviewFeed
) -> None:
    client = open_tab(server, "a", [event_of(DIRECTED)])
    watch(feed, DIRECTED, client)

    def fail(*_: Any) -> Any:
        raise HTTPException(500, "Falha do servidor")

    sim.preview_fund_directed = fail  # type: ignore[method-assign]
    feed.ventures_changed()
    feed.flush()

    assert server.of(event_of(DIRECTED)) == []


def test_the_personal_cash_of_who_asked_recalculates_only_the_previews_that_read_it(
    server: RecordingServer, sim: FakeSimulation, feed: PreviewFeed
) -> None:
    client = open_tab(
        server,
        "a",
        [event_of(SUBSCRIPTION), event_of(ISSUANCE), event_of(DIRECTED)],
    )
    for kind in cast("tuple[Any, ...]", (SUBSCRIPTION, ISSUANCE, DIRECTED)):
        watch(feed, kind, client)
    sim.result = "b"

    feed.cash_moved((client,), None)
    feed.flush()

    assert [sid for sid, _ in server.of(event_of(SUBSCRIPTION))] == ["a"]
    assert [sid for sid, _ in server.of(event_of(DIRECTED))] == ["a"]
    assert server.of(event_of(ISSUANCE)) == []


def test_the_cash_of_another_player_does_not_recalculate_the_personal_previews(
    server: RecordingServer, sim: FakeSimulation, feed: PreviewFeed
) -> None:
    client = open_tab(server, "a", [event_of(SUBSCRIPTION)])
    watch(feed, SUBSCRIPTION, client)
    sim.result = "b"

    feed.cash_moved((uuid4(),), None)
    feed.flush()

    assert server.sent == []


def test_the_fund_cash_recalculates_the_previews_that_read_it_for_every_subscriber(
    server: RecordingServer, sim: FakeSimulation, feed: PreviewFeed
) -> None:
    client = open_tab(
        server, "a", [event_of(BUYBACK), event_of(DIRECTED), event_of(MERGE)]
    )
    for kind in cast("tuple[Any, ...]", (BUYBACK, DIRECTED, MERGE)):
        watch(feed, kind, client)
    sim.result = "b"

    feed.cash_moved((uuid4(),), FUND)
    feed.flush()

    assert [sid for sid, _ in server.of(event_of(BUYBACK))] == ["a"]
    assert [sid for sid, _ in server.of(event_of(DIRECTED))] == ["a"]
    assert server.of(event_of(MERGE)) == []


def test_the_close_of_the_day_recalculates_every_preview(
    server: RecordingServer, sim: FakeSimulation, feed: PreviewFeed
) -> None:
    client = open_tab(server, "a", [event_of(kind) for kind in SUBJECTS])
    for kind in SUBJECTS:
        watch(feed, kind, client)
    sim.result = "b"

    feed.day_passed()
    feed.flush()

    assert sorted(event for event, _, _ in server.sent) == sorted(
        event_of(kind) for kind in SUBJECTS
    )


def test_a_closed_dialog_is_no_longer_recalculated(
    server: RecordingServer, sim: FakeSimulation, feed: PreviewFeed
) -> None:
    client = open_tab(server, "a", [event_of(ISSUANCE)])
    watch(feed, ISSUANCE, client)
    assert server.broker is not None
    server.broker.update_subscription("a", [])
    calls = len(sim.calls)

    feed.day_passed()
    feed.flush()

    assert server.sent == []
    assert len(sim.calls) == calls


def test_a_failure_in_one_preview_does_not_stop_the_others(
    server: RecordingServer,
    sim: FakeSimulation,
    feed: PreviewFeed,
) -> None:
    first = open_tab(server, "a", [event_of(ISSUANCE)])
    second = open_tab(server, "b", [event_of(MERGE)])
    watch(feed, ISSUANCE, first)
    watch(feed, MERGE, second)
    sim.result = "b"

    def broken(*_args: Any) -> Any:
        raise RuntimeError("falhou")

    sim.preview_fund_issuance = broken  # type: ignore[method-assign]
    feed.day_passed()
    feed.flush()

    assert [sid for sid, _ in server.of(event_of(MERGE))] == ["b"]


@pytest.mark.parametrize("kind", [BANK_BUYBACK, COMPANY_BUYBACK])
def test_the_cash_of_the_fund_with_the_same_number_does_not_recalculate_the_venture(
    kind: Any, server: RecordingServer, sim: FakeSimulation, feed: PreviewFeed
) -> None:
    client = open_tab(server, "a", [event_of(kind)])
    watch(feed, kind, client)
    calls = len(sim.calls)

    feed.cash_moved((uuid4(),), BANK)
    feed.flush()

    assert len(sim.calls) == calls


def test_the_market_quote_and_the_chosen_bank_quote_are_both_kept(
    server: RecordingServer, sim: FakeSimulation, feed: PreviewFeed
) -> None:
    common, chosen = "loan_quote_preview:common", "loan_quote_preview:3"
    client = open_tab(server, "a", [common, chosen])
    for subject, bank_id in (("common", None), ("3", 3)):
        params = (Decimal(1000), 12, bank_id)
        feed.watch(LOAN_QUOTE, user_of(client), subject, params)
    sim.result = "b"

    feed.day_passed()
    feed.flush()

    [(_, market)] = server.of(common)
    [(_, detail)] = server.of(chosen)
    assert market["params"] == (Decimal(1000), 12, None, None)
    assert detail["params"] == (Decimal(1000), 12, 3, None)


@pytest.mark.parametrize("kind", list(CREDIT_PARAMS))
def test_the_cash_and_the_credit_of_the_operating_account_recalculate_the_credit(
    kind: Any, server: RecordingServer, sim: FakeSimulation, feed: PreviewFeed
) -> None:
    client = open_tab(server, "a", [event_of(kind)])
    watch(feed, kind, client, account=FUND)
    # A conta pessoal de quem pediu é outra conta
    feed.cash_moved((client,), None)
    feed.credit_changed((client,), None)
    feed.flush()
    assert server.sent == []

    sim.result = "b"
    feed.cash_moved((client,), FUND)
    feed.flush()
    sim.result = "c"
    feed.credit_changed((client,), FUND)
    feed.flush()

    assert [payload["preview"] for _, payload in server.of(event_of(kind))] == [
        "b",
        "c",
    ]


def test_the_account_of_the_last_request_is_the_one_recalculated(
    server: RecordingServer, sim: FakeSimulation, feed: PreviewFeed
) -> None:
    client = open_tab(server, "a", [event_of(LOAN_QUOTE)])
    watch(feed, LOAN_QUOTE, client)
    watch(feed, LOAN_QUOTE, client, account=FUND)
    sim.result = "b"

    feed.day_passed()
    feed.flush()

    [(_, payload)] = server.of(event_of(LOAN_QUOTE))
    assert payload["params"] == (Decimal(1000), 12, None, FUND)
    assert sim.calls[-1][1][0] == ("gestora", FUND)


def test_a_loan_paid_off_with_the_dialog_open_goes_out_as_refused(
    server: RecordingServer, sim: FakeSimulation, feed: PreviewFeed
) -> None:
    client = open_tab(server, "a", [event_of(PREPAYMENT)])
    watch(feed, PREPAYMENT, client)

    def gone(*_: Any) -> Any:
        raise NotFoundError("Esse empréstimo não existe ou já foi quitado.")

    sim.preview_prepayment = gone  # type: ignore[method-assign]
    feed.credit_changed((client,), None)
    feed.flush()

    [(_, payload)] = server.of(event_of(PREPAYMENT))
    assert payload["preview"] is None
    assert payload["refused"] == "Esse empréstimo não existe ou já foi quitado."


@pytest.mark.parametrize("kind", list(POSITION_PARAMS))
def test_each_position_preview_goes_out_on_every_trading_day_to_who_asked(
    kind: Any, server: RecordingServer, sim: FakeSimulation, feed: PreviewFeed
) -> None:
    mine = open_tab(server, "a", [event_of(kind)])
    open_tab(server, "b", [event_of(kind)])
    watch(feed, kind, mine)

    for day in ("b", "c"):
        sim.result = day
        feed.day_passed()
        feed.flush()

    sent = server.of(event_of(kind))
    assert [sid for sid, _ in sent] == ["a", "a"]
    assert [payload["preview"] for _, payload in sent] == ["b", "c"]
    assert sent[-1][1]["params"] == (POSITION_PARAMS[kind][1], None)


@pytest.mark.parametrize("kind", list(POSITION_PARAMS))
def test_the_cash_of_the_operating_account_recalculates_the_position_previews(
    kind: Any, server: RecordingServer, sim: FakeSimulation, feed: PreviewFeed
) -> None:
    client = open_tab(server, "a", [event_of(kind)])
    watch(feed, kind, client)
    sim.result = "b"

    feed.cash_moved((client,), None)
    feed.flush()

    assert [sid for sid, _ in server.of(event_of(kind))] == ["a"]


def test_the_whole_and_the_typed_redemption_are_both_kept(
    server: RecordingServer, sim: FakeSimulation, feed: PreviewFeed
) -> None:
    amounts = (None, Decimal(100))
    events = [
        f"{REDEMPTION_QUOTE.prefix}:{redemption_subject('cdb', amount)}"
        for amount in amounts
    ]
    client = open_tab(server, "a", events)
    for amount in amounts:
        subject = redemption_subject("cdb", amount)
        feed.watch(REDEMPTION_QUOTE, user_of(client), subject, ("cdb", amount))
    sim.result = "b"

    feed.day_passed()
    feed.flush()

    received = [server.of(event)[0][1]["params"][0] for event in events]
    assert received == list(amounts)


@pytest.mark.parametrize(
    ("kind", "method"),
    [
        (REDEMPTION_QUOTE, "quote_fixed_redemption"),
        (TREASURY_SALE, "quote_treasury_sale"),
        (DEBENTURE_SALE, "preview_debenture_sale"),
    ],
)
def test_a_position_that_left_with_the_dialog_open_goes_out_as_refused(
    kind: Any,
    method: str,
    server: RecordingServer,
    sim: FakeSimulation,
    feed: PreviewFeed,
) -> None:
    client = open_tab(server, "a", [event_of(kind)])
    watch(feed, kind, client)

    def gone(*_: Any) -> Any:
        raise NotFoundError("Você não tem essa posição.")

    setattr(sim, method, gone)
    feed.cash_moved((client,), None)
    feed.flush()

    [(_, payload)] = server.of(event_of(kind))
    assert payload["preview"] is None
    assert payload["refused"] == "Você não tem essa posição."


@pytest.mark.parametrize("kind", list(COMPANY_PARAMS))
def test_each_company_preview_goes_out_on_every_day_and_a_refusal_comes_back(
    kind: Any, server: RecordingServer, sim: FakeSimulation, feed: PreviewFeed
) -> None:
    mine = open_tab(server, "a", [event_of(kind)])
    open_tab(server, "b", [event_of(kind)])
    watch(feed, kind, mine)

    for result, refusal in (("b", None), ("b", "Recusado"), ("c", None)):
        sim.result, sim.refusal = result, refusal
        feed.day_passed()
        feed.flush()

    sent = server.of(event_of(kind))
    assert [sid for sid, _ in sent] == ["a", "a", "a"]
    assert [(p["preview"], p["refused"]) for _, p in sent] == [
        ("b", None),
        (None, "Recusado"),
        ("c", None),
    ]
    assert sent[-1][1]["params"] == COMPANY_PARAMS[kind]


@pytest.mark.parametrize("kind", list(STRATEGY_PARAMS))
def test_each_strategy_preview_goes_out_on_every_day_and_a_refusal_comes_back(
    kind: Any, server: RecordingServer, sim: FakeSimulation, feed: PreviewFeed
) -> None:
    mine = open_tab(server, "a", [event_of(kind)])
    open_tab(server, "b", [event_of(kind)])
    watch(feed, kind, mine)

    for result, refusal in (("b", None), ("b", "Recusado"), ("c", None)):
        sim.result, sim.refusal = result, refusal
        feed.day_passed()
        feed.flush()

    sent = server.of(event_of(kind))
    assert [sid for sid, _ in sent] == ["a", "a", "a"]
    assert [(p["preview"], p["refused"]) for _, p in sent] == [
        ("b", None),
        (None, "Recusado"),
        ("c", None),
    ]
    assert {"period": 14} in sent[-1][1]["params"]


def test_the_signal_of_the_draft_and_of_the_saved_config_are_both_kept(
    server: RecordingServer, sim: FakeSimulation, feed: PreviewFeed
) -> None:
    requests = {False: {"period": 10}, True: {"period": 14}}
    events = {
        saved: f"{STRATEGY_SIGNAL.prefix}:{signal_subject('rsi', 'PETR4', saved)}"
        for saved in requests
    }
    client = open_tab(server, "a", list(events.values()))
    for saved, params in requests.items():
        subject = signal_subject("rsi", "PETR4", saved)
        feed.watch(STRATEGY_SIGNAL, user_of(client), subject, ("rsi", params, "PETR4"))
    sim.result = "b"

    feed.day_passed()
    feed.flush()

    for saved, params in requests.items():
        [(_, payload)] = server.of(events[saved])
        assert payload["params"] == (params,)


def test_the_strategy_view_is_recalculated_for_the_account_of_the_last_request(
    server: RecordingServer, sim: FakeSimulation, feed: PreviewFeed
) -> None:
    client = open_tab(server, "a", [event_of(STRATEGY_VIEW)])
    key, params = STRATEGY_PARAMS[STRATEGY_VIEW]
    watch(feed, STRATEGY_VIEW, client)
    watch(feed, STRATEGY_VIEW, client, account=FUND)

    # A carteira pessoal é outra conta
    feed.cash_moved((client,), None)
    feed.flush()
    assert server.sent == []

    sim.result = "b"
    feed.cash_moved((client,), FUND)
    feed.flush()
    assert sim.calls[-1][1] == (FUND, key, params)

    watch(feed, STRATEGY_VIEW, client)
    sim.result = "c"
    feed.cash_moved((client,), None)
    feed.flush()
    assert sim.calls[-1][1] == ("personal", key, params)

    sent = [payload for _, payload in server.of(event_of(STRATEGY_VIEW))]
    assert [(p["params"][0], p["preview"]) for p in sent] == [(FUND, "b"), (None, "c")]


@pytest.mark.parametrize(
    ("kind", "method", "reason"),
    [
        (COMPANY_PLAN, "preview_company_plan", "Essa empresa não existe mais."),
        (BANK_OFFER, "preview_bank_offer", "Esse banco não existe mais."),
    ],
)
def test_a_venture_gone_with_the_preview_open_goes_out_as_refused_once(
    kind: Any,
    method: str,
    reason: str,
    server: RecordingServer,
    sim: FakeSimulation,
    feed: PreviewFeed,
) -> None:
    client = open_tab(server, "a", [event_of(kind)])
    watch(feed, kind, client)

    def gone(*_: Any) -> Any:
        raise NotFoundError(reason)

    setattr(sim, method, gone)
    for _ in range(2):
        feed.ventures_changed()
        feed.flush()

    [(_, payload)] = server.of(event_of(kind))
    assert (payload["preview"], payload["refused"]) == (None, reason)


def test_asking_for_what_does_not_exist_is_not_registered(
    server: RecordingServer, sim: FakeSimulation, feed: PreviewFeed
) -> None:
    client = open_tab(server, "a", [event_of(COMPANY_PLAN)])

    def gone(*_: Any) -> Any:
        raise NotFoundError("Essa empresa não existe.")

    sim.preview_company_plan = gone  # type: ignore[method-assign]
    with pytest.raises(NotFoundError):
        watch(feed, COMPANY_PLAN, client)

    feed.day_passed()
    feed.flush()

    assert server.sent == []
