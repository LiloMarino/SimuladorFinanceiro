"""
"Primeira partida": comprar uma ação, assistir uns pregões, aplicar num CDB, virar o mês.

O app precisa ter as cotações de 2019 da PETR4 e das demais do universo do tutorial.
"""

from typing import Any

from scripts.guided.recorder import (
    GUIDED_MATCH,
    NewMatch,
    Read,
    Recipe,
    Recorder,
    read,
)

TICKER = "PETR4"
ORDER_QUANTITY = 10
INVEST_AMOUNT = "5000"
CDB_NAME = "CDB Nubank Liquidez Diária"
# Pregões que o jogador assiste antes de aplicar no CDB
WATCH_DAYS = 3
UNIVERSE = [
    "PETR4",
    "VALE3",
    "ITUB4",
    "BBDC4",
    "ABEV3",
    "BBAS3",
    "WEGE3",
    "MGLU3",
    "B3SA3",
    "LREN3",
]
HISTORY_CANDLES = 90
PATTERN_LIMIT = 30
ORDER_BOOK_LIMIT = 8
STATISTICS_TABS = [
    "overview",
    "highlights",
    "returns",
    "risk",
    "composition",
    "operations",
    "score-history",
]
ORDER = {
    "type": "market",
    "action": "buy",
    "quantity": str(ORDER_QUANTITY),
    "leveraged": False,
}


class FirstMatch(Recipe):
    output = GUIDED_MATCH / "scripts" / "first-match.frames.ts"
    origin = NewMatch(
        {
            "game_type": "CLASSIC",
            "start_date": "2019-01-01",
            "end_date": "2019-12-31",
            "starting_cash": "10000",
            "monthly_salary": "0",
            "monthly_expense": "0",
            "unexpected_per_year": 0,
            "monthly_contribution": "0",
        }
    )

    def __init__(self) -> None:
        self.cdb_uuid = ""
        self.indicators_request: dict[str, Any] = {}

    def prepare(self, recorder: Recorder) -> None:
        offers = recorder.call("GET", "/api/fixed-income")
        self.cdb_uuid = next(o["asset_uuid"] for o in offers if o["name"] == CDB_NAME)
        indicators = recorder.call("GET", "/api/settings")["indicators"]
        self.indicators_request = {
            "params": indicators["params"],
            "series": [key for key in indicators["visible"] if key != "volume"],
        }

    def reads(self, recorder: Recorder) -> list[Read]:
        sim = recorder.simulation_id
        cdb = self.cdb_uuid
        asset = "/api/variable-income/{asset}"
        projection = "/api/fixed-income/{asset_uuid}/projection"
        return [
            read("/api/simulation/status"),
            read("/api/settings"),
            read("/api/session/me"),
            read("/api/simulation/players"),
            read("/api/simulation/settings"),
            read("/api/achievements"),
            read("/api/strategies/me"),
            read("/api/pending"),
            read("/api/get-simulation-state"),
            read("/api/settings/notification-types"),
            read("/api/economic-indicators"),
            read("/api/portfolio"),
            read("/api/portfolio/held-tickers"),
            read("/api/portfolio/dividends"),
            read("/api/portfolio/history"),
            read("/api/portfolio/{ticker}", ticker=TICKER),
            read("/api/variable-income"),
            read(asset, asset=TICKER),
            read(f"{asset}/state-company", asset=TICKER),
            read(f"{asset}/corporate-events", asset=TICKER),
            read(f"{asset}/orders", asset=TICKER),
            read(f"{asset}/news", asset=TICKER),
            read(f"{asset}/patterns", asset=TICKER),
            read("/api/fixed-income"),
            read("/api/fixed-income/{asset_uuid}", asset_uuid=cdb),
            read(projection, query="amount=0", asset_uuid=cdb),
            read(projection, query=f"amount={INVEST_AMOUNT}", asset_uuid=cdb),
            read("/api/simulation/{simulation_id}", simulation_id=sim),
            read("/api/statistics/next-update"),
            *(
                read(f"/api/statistics/{tab}", query=f"simulation_ids={sim}")
                for tab in STATISTICS_TABS
            ),
            read(f"{asset}/order-preview", body=ORDER, asset=TICKER),
            read(f"{asset}/indicators", body=self.indicators_request, asset=TICKER),
        ]

    def trim(self, path: str, data: Any) -> Any:
        """Histórico, padrões e livro de ofertas ficam só com a ponta que a tela mostra."""
        if path == "/api/variable-income":
            return [item for item in data if item["ticker"] in UNIVERSE]
        if path == "/api/variable-income/{asset}":
            return {**data, "history": data["history"][-HISTORY_CANDLES:]}
        if path == "/api/variable-income/{asset}/patterns":
            return {**data, "patterns": data["patterns"][-PATTERN_LIMIT:]}
        if path == "/api/variable-income/{asset}/orders":
            return data[:ORDER_BOOK_LIMIT]
        return data

    def run(self, recorder: Recorder) -> None:
        recorder.snapshot("inicio")
        recorder.act(
            "compra",
            "post",
            "/api/variable-income/{asset}/orders",
            ORDER,
            asset=TICKER,
        )
        for day in range(WATCH_DAYS):
            recorder.next_day()
            recorder.snapshot(f"pregao-{day + 1}")
        recorder.act(
            "aplicacao",
            "post",
            "/api/fixed-income/{asset_uuid}/buy",
            {"quantity": INVEST_AMOUNT},
            asset_uuid=self.cdb_uuid,
        )
        month = recorder.today().month
        while recorder.today().month == month:
            recorder.next_day()
            turned = recorder.today().month != month
            recorder.snapshot("virada" if turned else "pregao")

    def exports(self, recorder: Recorder) -> dict[str, Any]:
        return {
            "ticker": TICKER,
            "orderQuantity": ORDER_QUANTITY,
            "cdbUuid": self.cdb_uuid,
            "investAmount": INVEST_AMOUNT,
            "frameOf": {
                "purchase": recorder.index_of("compra"),
                "investment": recorder.index_of("aplicacao"),
                "monthTurn": len(recorder.frames) - 1,
            },
        }
