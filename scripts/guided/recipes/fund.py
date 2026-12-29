"""
"Abra a sua gestora": fundar, levar o capital, escolher o que distribuir, montar a carteira
pela conta da gestora, abrir a oferta, assistir ao primeiro ano e emitir cotas.

O app precisa ter as cotações de 2022 a 2025 do XPML11 e dos demais do universo do tutorial.
"""

from collections.abc import Mapping
from datetime import date
from typing import Any

from scripts.guided.recorder import (
    GUIDED_MATCH,
    STATE_PATH,
    FrameStep,
    NewMatch,
    Read,
    Recipe,
    Recorder,
    Route,
    read,
)

FUND_NAME = "Aurora Gestão"
TICKER = "AURA11"
# O que o jogador leva da carteira para a gestora
CONTRIBUTION = "100000.00"
# As taxas e a parte do lucro distribuída, em fração
MANAGEMENT_FEE = "0.0120"
PERFORMANCE_FEE = "0.1000"
DISTRIBUTION_RATE = "0.8000"
# Um fundo imobiliário que paga todo mês
STOCK = "XPML11"
STOCK_QUANTITY = 880
CDB_NAME = "CDB Nubank Liquidez Diária"
INVEST_AMOUNT = "10000"
OFFER_QUOTAS = 200
ISSUANCE_QUOTAS = 600
# O que o campo mostra a cada tecla: cada trecho pede a própria prévia
ISSUANCE_TYPED = [int(str(ISSUANCE_QUOTAS)[: n + 1]) for n in range(3)]
# O dia da emissão, um ano depois da oferta
ISSUANCE_DATE = date(2023, 12, 4)
# Os meses com rendimento que sustentam a leitura do primeiro ano
MIN_PAID_MONTHS = 6
UNIVERSE = [
    "XPML11",
    "HGLG11",
    "KNRI11",
    "MXRF11",
    "PETR4",
    "VALE3",
    "ITUB4",
    "BBAS3",
    "WEGE3",
    "BBDC4",
]
HISTORY_CANDLES = 90
PATTERN_LIMIT = 30
ORDER_BOOK_LIMIT = 8
ORDER = {
    "type": "market",
    "action": "buy",
    "quantity": str(STOCK_QUANTITY),
    "leveraged": False,
}

FAILED = "Nada foi gravado: ajuste o roteiro e grave de novo."

ASSET = "/api/variable-income/{asset}"
PROJECTION = "/api/fixed-income/{asset_uuid}/projection"
REDEMPTION = "/api/fixed-income/{asset_uuid}/redemption"


def founder_share(fund: Mapping[str, Any]) -> float:
    """A parte das cotas da gestora que está com o jogador."""
    return float(fund["my_quotas"]) / float(fund["quotas"])


class Fund(Recipe):
    output = GUIDED_MATCH / "scripts" / "fund.frames.ts"
    origin = NewMatch(
        {
            "game_type": "CLASSIC",
            "start_date": "2022-12-01",
            "end_date": "2025-12-30",
            "starting_cash": "200000",
            "monthly_salary": "0",
            "monthly_expense": "0",
            "unexpected_per_year": 0,
            "monthly_contribution": "0",
            "funds_enabled": True,
            "fund_investor_pool_enabled": True,
            "government_enabled": False,
            "life_enabled": False,
            "derivatives_enabled": False,
            "rumors_enabled": False,
        }
    )

    def __init__(self) -> None:
        self.cdb_uuid = ""
        self.indicators_request: dict[str, Any] = {}
        self.fund_id = 0
        self.holds_cdb = False
        self.has_capital = False
        # A janela da emissão está ao alcance do jogador: as prévias entram nas telas
        self.previewing = False
        self.account_last: dict[str, Any] = {}
        self.frame_of: dict[str, int] = {}

    def prepare(self, recorder: Recorder) -> None:
        offers = recorder.call("GET", "/api/fixed-income")
        self.cdb_uuid = next(o["asset_uuid"] for o in offers if o["name"] == CDB_NAME)
        indicators = recorder.call("GET", "/api/settings")["indicators"]
        self.indicators_request = {
            "params": indicators["params"],
            "series": [key for key in indicators["visible"] if key != "volume"],
        }

    def reads(self, recorder: Recorder) -> list[Read]:
        screens = [
            read("/api/simulation/status"),
            read("/api/settings"),
            read("/api/session/me"),
            read("/api/simulation/players"),
            read("/api/simulation/settings"),
            read("/api/achievements"),
            read("/api/strategies/me"),
            read("/api/pending"),
            read("/api/settings/notification-types"),
            read("/api/economic-indicators"),
            read("/api/portfolio"),
            read("/api/portfolio/held-tickers"),
            read("/api/portfolio/dividends"),
            read("/api/portfolio/history"),
            read("/api/portfolio/{ticker}", ticker=STOCK),
            read(
                "/api/simulation/{simulation_id}", simulation_id=recorder.simulation_id
            ),
            read("/api/statistics/next-update"),
            read("/api/variable-income"),
            read(ASSET, asset=STOCK),
            read(f"{ASSET}/state-company", asset=STOCK),
            read(f"{ASSET}/corporate-events", asset=STOCK),
            read(f"{ASSET}/orders", asset=STOCK),
            read(f"{ASSET}/news", asset=STOCK),
            read(f"{ASSET}/patterns", asset=STOCK),
            read("/api/fixed-income"),
            read("/api/fixed-income/{asset_uuid}", asset_uuid=self.cdb_uuid),
            read(PROJECTION, query="amount=0", asset_uuid=self.cdb_uuid),
            read(
                PROJECTION,
                query=f"amount={INVEST_AMOUNT}",
                asset_uuid=self.cdb_uuid,
            ),
            read(f"{ASSET}/order-preview", body=ORDER, asset=STOCK),
            read(f"{ASSET}/indicators", body=self.indicators_request, asset=STOCK),
            read("/api/funds/ticker-check", query=f"ticker={TICKER}"),
            read("/api/funds/leverage-rules"),
            *self.fund_reads(),
        ]
        if self.previewing:
            screens += [
                read(
                    "/api/funds/{fund_id}/issuance/preview",
                    query=f"quotas={quotas}",
                    fund_id=self.fund_id,
                )
                for quotas in ISSUANCE_TYPED
            ]
        return screens

    def fund_reads(self) -> list[Read]:
        """A lista das gestoras e, depois de fundada, a página da gestora."""
        screens = [
            read("/api/funds"),
            read("/api/funds/accounts"),
            read("/api/funds/closed"),
            read("/api/ventures/offers"),
            read("/api/ventures/offers/summary"),
            read("/api/ventures/mine"),
        ]
        if not self.fund_id:
            return screens
        fund = "/api/funds/{fund_id}"
        screens += [
            read(fund, fund_id=self.fund_id),
            read(f"{fund}/returns", fund_id=self.fund_id),
            read(f"{fund}/months", fund_id=self.fund_id),
            read(f"{fund}/strategy", fund_id=self.fund_id),
            read("/api/strategies", query="fund=true"),
        ]
        # A prévia da emissão dirigida parte do patrimônio por cota
        if self.has_capital:
            screens.append(
                read(
                    f"{fund}/directed-issuance/preview",
                    query="quotas=1",
                    fund_id=self.fund_id,
                )
            )
        return screens

    def account_reads(self) -> list[Read]:
        """As rotas que respondem pela conta em uso, lidas pela conta da gestora."""
        screens = [
            read("/api/portfolio"),
            read("/api/portfolio/{ticker}", ticker=STOCK),
            read("/api/treasury/positions"),
            read("/api/credit"),
            read(f"{ASSET}/order-preview", body=ORDER, asset=STOCK),
            read(PROJECTION, query="amount=0", asset_uuid=self.cdb_uuid),
            read(
                PROJECTION,
                query=f"amount={INVEST_AMOUNT}",
                asset_uuid=self.cdb_uuid,
            ),
        ]
        # A cotação do resgate existe para quem tem o título
        if self.holds_cdb:
            screens.append(read(REDEMPTION, asset_uuid=self.cdb_uuid))
        return screens

    def trim(self, path: str, data: Any) -> Any:
        """Histórico, padrões e livro de ofertas ficam só com a ponta que a tela mostra."""
        # A gestora opera no manual: a lista de estratégias só daria nome à ligada
        if path == "/api/strategies":
            return []
        if path == "/api/variable-income":
            return [item for item in data if item["ticker"] in UNIVERSE]
        if path == ASSET:
            return {**data, "history": data["history"][-HISTORY_CANDLES:]}
        if path == f"{ASSET}/patterns":
            return {**data, "patterns": data["patterns"][-PATTERN_LIMIT:]}
        if path == f"{ASSET}/orders":
            return data[:ORDER_BOOK_LIMIT]
        # O gráfico do patrimônio em um ponto por mês, até hoje
        if path == "/api/portfolio/history":
            return [*data[: -1 : FrameStep.MONTH], *data[-1:]]
        # O gráfico da cota em um ponto por semana, até hoje
        if path == "/api/funds/{fund_id}":
            series = data["series"]
            return {**data, "series": [*series[: -1 : FrameStep.WEEK], *series[-1:]]}
        return data

    # A conta da gestora

    def as_fund(
        self, recorder: Recorder, method: str, url: str, body: Any = None
    ) -> Any:
        """A chamada pela conta da gestora, como o jogador a faz depois de trocar de conta."""
        response = recorder.http.request(
            method, url, json=body, headers={"X-Account": str(self.fund_id)}
        )
        if response.status_code >= 400:
            raise RuntimeError(
                f"{method} {url}: {response.status_code} {response.text[:300]}"
            )
        return response

    def account_answers(self, recorder: Recorder) -> list[Route]:
        """As leituras pela conta da gestora que mudaram desde a última vez."""
        answers: list[Route] = []
        for item in self.account_reads():
            data = self.as_fund(
                recorder, item.method.upper(), item.url, item.body
            ).json()
            key = f"{item.method} {item.url}"
            if key in self.account_last and self.account_last[key] == data:
                continue
            self.account_last[key] = data
            answers.append(
                {
                    "method": item.method,
                    "path": item.path,
                    "url": item.url,
                    "response": data,
                    "account": self.fund_id,
                }
            )
        return answers

    # Passos

    def snapshot(self, recorder: Recorder, label: str, *posted: Route) -> int:
        answers = [*posted, *(self.account_answers(recorder) if self.fund_id else [])]
        self.frame_of[label] = recorder.frame(
            recorder.screens(), label, answers=answers
        )
        return self.frame_of[label]

    def act(
        self,
        recorder: Recorder,
        label: str,
        method: str,
        path: str,
        body: Any,
        *,
        account: bool = False,
        **params: object,
    ) -> int:
        """A ação do jogador, pela conta pessoal ou pela da gestora, e as telas depois dela."""
        url = path.format(**params)
        send = (
            self.as_fund(recorder, method.upper(), url, body)
            if account
            else recorder.send(method.upper(), url, body)
        )
        answer: Route = {
            "method": method,
            "path": path,
            "url": url,
            "status": send.status_code,
        }
        if send.content:
            answer["response"] = send.json()
        if account:
            answer["account"] = self.fund_id
        if not self.fund_id:
            self.fund_id = answer["response"]["id"]
        return self.snapshot(recorder, label, answer)

    def fund_page(self, recorder: Recorder) -> dict[str, Any]:
        return recorder.call("GET", f"/api/funds/{self.fund_id}")

    def run(self, recorder: Recorder) -> None:
        self.found(recorder)
        self.build_portfolio(recorder)
        self.open_offer(recorder)
        self.first_year(recorder)
        self.issue(recorder)

    def found(self, recorder: Recorder) -> None:
        recorder.snapshot("inicio")
        self.act(
            recorder,
            "founded",
            "post",
            "/api/funds",
            {
                "name": FUND_NAME,
                "ticker": TICKER,
                "management_fee": MANAGEMENT_FEE,
                "performance_fee": PERFORMANCE_FEE,
                "risk_type": "CONSERVATIVE",
            },
        )
        self.has_capital = True
        self.act(
            recorder,
            "contributed",
            "post",
            "/api/funds/{fund_id}/contributions",
            {"cash": CONTRIBUTION, "stocks": []},
            fund_id=self.fund_id,
        )
        self.act(
            recorder,
            "distribution",
            "put",
            "/api/funds/{fund_id}/distribution",
            {"distribution_rate": DISTRIBUTION_RATE},
            fund_id=self.fund_id,
        )

    def build_portfolio(self, recorder: Recorder) -> None:
        self.act(
            recorder,
            "purchase",
            "post",
            f"{ASSET}/orders",
            ORDER,
            account=True,
            asset=STOCK,
        )
        self.holds_cdb = True
        self.act(
            recorder,
            "investment",
            "post",
            "/api/fixed-income/{asset_uuid}/buy",
            {"quantity": INVEST_AMOUNT},
            account=True,
            asset_uuid=self.cdb_uuid,
        )

    def open_offer(self, recorder: Recorder) -> None:
        self.act(
            recorder,
            "offer",
            "post",
            "/api/funds/{fund_id}/offer",
            {"quotas": OFFER_QUOTAS},
            fund_id=self.fund_id,
        )
        self.check_offer(self.fund_page(recorder))

    def first_year(self, recorder: Recorder) -> None:
        recorder.fast_forward(
            ISSUANCE_DATE,
            step=FrameStep.WEEK,
            extra=self.fund_reads(),
            monthly_screens=False,
        )
        self.previewing = True
        self.snapshot(recorder, "year")
        self.check_year(
            recorder.call("GET", f"/api/funds/{self.fund_id}/returns"),
            recorder.call("GET", f"/api/funds/{self.fund_id}/months"),
            self.fund_page(recorder),
        )

    def issue(self, recorder: Recorder) -> None:
        before = self.fund_page(recorder)
        self.act(
            recorder,
            "issuance",
            "post",
            "/api/funds/{fund_id}/issuance",
            {"quotas": ISSUANCE_QUOTAS},
            fund_id=self.fund_id,
        )
        self.previewing = False
        # Os pregões da preferência e da sobra, um quadro por dia
        while True:
            recorder.next_day()
            if self.fund_page(recorder)["issuance"] is None:
                break
            light = [read(STATE_PATH), read("/api/portfolio"), *self.fund_reads()]
            recorder.frame(
                recorder.read_all(light),
                "pregao",
                answers=self.account_answers(recorder),
            )
        self.snapshot(recorder, "end")
        self.check_issuance(before, self.fund_page(recorder))

    # O que o texto do roteiro afirma

    @staticmethod
    def check_offer(fund: Mapping[str, Any]) -> None:
        """Os investidores compram cotas na abertura da oferta."""
        if float(fund["maker_quotas"]) <= 0:
            raise RuntimeError(f"Os investidores não compraram na oferta. {FAILED}")

    @staticmethod
    def check_year(
        returns: Mapping[str, Any],
        year: Mapping[str, Any],
        fund: Mapping[str, Any],
    ) -> None:
        """A gestora rende acima do CDI, paga rendimento em vários meses e atrai quem busca crescimento."""
        period = returns["since_listing"]
        if float(period["fund_return"]) <= float(period["cdi_return"]):
            raise RuntimeError(f"A gestora não rendeu acima do CDI. {FAILED}")
        paid = sum(float(month["paid"]) > 0 for month in year["months"])
        if paid < MIN_PAID_MONTHS:
            raise RuntimeError(f"A gestora pagou rendimento em {paid} meses. {FAILED}")
        if fund["audiences"]["attracts"] != ["growth"]:
            raise RuntimeError(f"A gestora não atrai quem busca crescimento. {FAILED}")

    @staticmethod
    def check_issuance(before: Mapping[str, Any], after: Mapping[str, Any]) -> None:
        """A emissão vende mais da metade e sobra cota, a parte do fundador cai e a taxa do mês sobe."""
        sold = float(after["quotas"]) - float(before["quotas"])
        if sold * 2 <= ISSUANCE_QUOTAS:
            raise RuntimeError(f"A emissão vendeu metade ou menos. {FAILED}")
        if sold >= ISSUANCE_QUOTAS:
            raise RuntimeError(f"A emissão vendeu tudo, sem sobra. {FAILED}")
        if founder_share(after) >= founder_share(before):
            raise RuntimeError(f"A parte do fundador não caiu. {FAILED}")
        monthly = "management_monthly_estimate"
        if float(after["fees"][monthly]) <= float(before["fees"][monthly]):
            raise RuntimeError(f"A taxa do mês não subiu. {FAILED}")

    def exports(self, recorder: Recorder) -> dict[str, Any]:
        return {
            "fundId": self.fund_id,
            "fundName": FUND_NAME,
            "fundTicker": TICKER,
            "contribution": CONTRIBUTION,
            "managementFee": MANAGEMENT_FEE,
            "performanceFee": PERFORMANCE_FEE,
            "distributionRate": DISTRIBUTION_RATE,
            "stock": STOCK,
            "stockQuantity": STOCK_QUANTITY,
            "cdbUuid": self.cdb_uuid,
            "investAmount": INVEST_AMOUNT,
            "offerQuotas": OFFER_QUOTAS,
            "issuanceQuotas": ISSUANCE_QUOTAS,
            "frameOf": self.frame_of,
        }
