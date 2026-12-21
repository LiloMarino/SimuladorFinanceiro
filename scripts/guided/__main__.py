"""
Grava o roteiro da partida guiada: roda uma partida de verdade, executa as ações do
tutorial e guarda, quadro a quadro, as respostas que as telas leem.

Uso:
    uv run python -m scripts.guided                       # grava no app de teste (8100)
    uv run python -m scripts.guided --url http://localhost:8000
    uv run python -m scripts.guided --stop-active         # encerra a partida ativa antes (só o host dela pode)

O app precisa ter cotações de 2019 (PETR4 e as demais do universo do tutorial) e nenhuma
partida ativa. O arquivo gerado é `frontend/features/guided-match/scripts/first-match.frames.ts`:
os tipos vêm do OpenAPI do front, então o `tsc` acusa quando a API muda e o roteiro fica velho.
"""

import argparse
import json
import sys
import time
from datetime import date
from typing import Any

import httpx2

from backend import config
from backend.core.utils import PROJECT_ROOT

OUTPUT = (
    PROJECT_ROOT
    / "frontend"
    / "features"
    / "guided-match"
    / "scripts"
    / "first-match.frames.ts"
)

# Sem espaços depois de vírgulas e dois-pontos: o arquivo gerado é lido por máquina
COMPACT = (",", ":")

# Quem cria a partida é o host da sala; nos quadros o jogador aparece como DISPLAY_NAME
DISPLAY_NAME = "Você"
MATCH_NAME = "Partida guiada"
TICKER = "PETR4"
ORDER_QUANTITY = 10
INVEST_AMOUNT = "5000"
CDB_NAME = "CDB Nubank Liquidez Diária"
# Pregões que o jogador assiste antes de aplicar no CDB
WATCH_DAYS = 3
START_DATE = "2019-01-01"
END_DATE = "2019-12-31"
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
POLL_SECONDS = 0.05
SETTLE_SECONDS = 0.5

Route = dict[str, Any]


class Recorder:
    def __init__(self, base_url: str, nickname: str) -> None:
        self.nickname = nickname
        # O nome é único no app; nos quadros a partida aparece como MATCH_NAME
        self.match_name = f"Guiada {time.strftime('%d%H%M%S')}"
        self.http = httpx2.Client(base_url=base_url, timeout=180)
        self.simulation_id = 0
        self.cdb_uuid = ""
        self.indicators_request: dict[str, Any] = {}
        self.frames: list[dict[str, Any]] = []
        self.last: dict[str, Any] = {}

    # Sessão e partida

    def call(self, method: str, path: str, body: Any = None) -> Any:
        response = self.http.request(method, path, json=body)
        if response.status_code >= 400:
            raise RuntimeError(
                f"{method} {path}: {response.status_code} {response.text[:300]}"
            )
        return response.json() if response.content else None

    def enter(self) -> None:
        self.http.post("/api/session/init").raise_for_status()
        claimed = self.http.post("/api/user/claim", json={"nickname": self.nickname})
        if claimed.status_code == 404:
            self.call("POST", "/api/user/register", {"nickname": self.nickname})
        elif claimed.status_code == 409:
            sys.exit(f"O apelido {self.nickname} está preso a outro cliente: libere-o.")
        else:
            claimed.raise_for_status()
        self.call("GET", "/api/session/me")

    def leave(self) -> None:
        self.http.post("/api/session/logout")

    def create_match(self, stop_active: bool) -> None:
        status = self.call("GET", "/api/simulation/status")
        if status["active"]:
            if not stop_active:
                sys.exit("Há uma partida ativa: encerre-a ou use --stop-active.")
            self.call("POST", "/api/simulation/stop")
            time.sleep(1)
        rules = self.call("GET", "/api/simulation/settings")["simulation"]
        rules.update(
            name=self.match_name,
            start_date=START_DATE,
            end_date=END_DATE,
            starting_cash="10000",
            monthly_salary="0",
            monthly_expense="0",
            unexpected_per_year=0,
            monthly_contribution="0",
        )
        self.call("POST", "/api/simulation/create", rules)
        self.simulation_id = self.call("GET", "/api/simulation/status")["simulation"][
            "id"
        ]
        offers = self.call("GET", "/api/fixed-income")
        self.cdb_uuid = next(o["asset_uuid"] for o in offers if o["name"] == CDB_NAME)
        indicators = self.call("GET", "/api/settings")["indicators"]
        self.indicators_request = {
            "params": indicators["params"],
            "series": [key for key in indicators["visible"] if key != "volume"],
        }

    # Leitura das telas

    def routes(self) -> list[Route]:
        sim = self.simulation_id
        ids = f"simulation_ids={sim}"
        get = [
            ("/api/simulation/status", "/api/simulation/status"),
            ("/api/settings", "/api/settings"),
            ("/api/session/me", "/api/session/me"),
            ("/api/simulation/players", "/api/simulation/players"),
            ("/api/simulation/settings", "/api/simulation/settings"),
            ("/api/achievements", "/api/achievements"),
            ("/api/strategies/me", "/api/strategies/me"),
            ("/api/pending", "/api/pending"),
            ("/api/get-simulation-state", "/api/get-simulation-state"),
            ("/api/settings/notification-types", "/api/settings/notification-types"),
            ("/api/economic-indicators", "/api/economic-indicators"),
            ("/api/portfolio", "/api/portfolio"),
            ("/api/portfolio/dividends", "/api/portfolio/dividends"),
            ("/api/portfolio/history", "/api/portfolio/history"),
            ("/api/portfolio/{ticker}", f"/api/portfolio/{TICKER}"),
            ("/api/variable-income", "/api/variable-income"),
            ("/api/variable-income/{asset}", f"/api/variable-income/{TICKER}"),
            (
                "/api/variable-income/{asset}/state-company",
                f"/api/variable-income/{TICKER}/state-company",
            ),
            (
                "/api/variable-income/{asset}/corporate-events",
                f"/api/variable-income/{TICKER}/corporate-events",
            ),
            (
                "/api/variable-income/{asset}/orders",
                f"/api/variable-income/{TICKER}/orders",
            ),
            (
                "/api/variable-income/{asset}/news",
                f"/api/variable-income/{TICKER}/news",
            ),
            (
                "/api/variable-income/{asset}/patterns",
                f"/api/variable-income/{TICKER}/patterns",
            ),
            ("/api/fixed-income", "/api/fixed-income"),
            ("/api/fixed-income/{asset_uuid}", f"/api/fixed-income/{self.cdb_uuid}"),
            (
                "/api/fixed-income/{asset_uuid}/projection",
                f"/api/fixed-income/{self.cdb_uuid}/projection?amount=0",
            ),
            (
                "/api/fixed-income/{asset_uuid}/projection",
                f"/api/fixed-income/{self.cdb_uuid}/projection?amount={INVEST_AMOUNT}",
            ),
            ("/api/simulation/{simulation_id}", f"/api/simulation/{sim}"),
            ("/api/statistics/next-update", "/api/statistics/next-update"),
        ]
        get += [
            (f"/api/statistics/{tab}", f"/api/statistics/{tab}?{ids}")
            for tab in STATISTICS_TABS
        ]
        entries: list[Route] = []
        for template, url in get:
            entries.append(
                {
                    "method": "get",
                    "path": template,
                    "url": url,
                    "response": self.trim(template, self.call("GET", url)),
                }
            )
        preview = {
            "type": "market",
            "action": "buy",
            "quantity": str(ORDER_QUANTITY),
            "leveraged": False,
        }
        entries.append(
            {
                "method": "post",
                "path": "/api/variable-income/{asset}/order-preview",
                "url": f"/api/variable-income/{TICKER}/order-preview",
                "response": self.call(
                    "POST", f"/api/variable-income/{TICKER}/order-preview", preview
                ),
            }
        )
        entries.append(
            {
                "method": "post",
                "path": "/api/variable-income/{asset}/indicators",
                "url": f"/api/variable-income/{TICKER}/indicators",
                "response": self.call(
                    "POST",
                    f"/api/variable-income/{TICKER}/indicators",
                    self.indicators_request,
                ),
            }
        )
        return entries

    @staticmethod
    def trim(template: str, data: Any) -> Any:
        """Encurta o que a tela só usa pela ponta: histórico, padrões e livro de ofertas."""
        if template == "/api/variable-income":
            return [item for item in data if item["ticker"] in UNIVERSE]
        if template == "/api/variable-income/{asset}":
            return {**data, "history": data["history"][-HISTORY_CANDLES:]}
        if template == "/api/variable-income/{asset}/patterns":
            return {**data, "patterns": data["patterns"][-PATTERN_LIMIT:]}
        if template == "/api/variable-income/{asset}/orders":
            return data[:ORDER_BOOK_LIMIT]
        return data

    def frame(self, entries: list[Route], label: str) -> int:
        """Guarda o quadro com o que mudou desde o anterior; devolve o índice."""
        # A primeira leitura de cada rota entra sempre, mesmo quando a resposta é nula
        changed = [
            e
            for e in entries
            if self.key(e) not in self.last or self.last[self.key(e)] != e["response"]
        ]
        for entry in entries:
            self.last[self.key(entry)] = entry["response"]
        state = next(
            e["response"] for e in entries if e["path"] == "/api/get-simulation-state"
        )
        self.frames.append(
            {"label": label, "date": state["current_date"], "routes": changed}
        )
        print(f"quadro {len(self.frames) - 1}: {label} {state['current_date']}")
        return len(self.frames) - 1

    @staticmethod
    def key(entry: Route) -> str:
        return f"{entry['method']} {entry['url']}"

    # Passos do roteiro

    def snapshot(self, label: str) -> int:
        return self.frame(self.routes(), label)

    def act(self, method: str, path: str, body: dict[str, Any], label: str) -> int:
        """Executa a ação, lê as telas depois dela e junta a resposta da ação ao quadro."""
        answer = self.call(method, path, body)
        entries = self.routes()
        # A ação que responde sem corpo (a aplicação no CDB) o tutorial responde sozinho
        if answer is not None:
            entries.append(
                {
                    "method": method.lower(),
                    "path": self.template_of(path),
                    "url": path,
                    "response": answer,
                }
            )
        return self.frame(entries, label)

    @staticmethod
    def template_of(path: str) -> str:
        if path.endswith("/orders"):
            return "/api/variable-income/{asset}/orders"
        return "/api/fixed-income/{asset_uuid}/buy"

    def state(self) -> dict[str, Any]:
        return self.call("GET", "/api/get-simulation-state")

    def next_day(self) -> None:
        """Deixa passar um pregão e pausa: o dia em andamento termina antes da pausa."""
        before = self.state()["current_date"]
        self.call("POST", "/api/set-speed", {"speed": 1})
        while self.state()["current_date"] == before:
            time.sleep(POLL_SECONDS)
        self.call("POST", "/api/set-speed", {"speed": 0})
        time.sleep(SETTLE_SECONDS)

    def run(self) -> None:
        self.snapshot("inicio")
        self.act(
            "POST",
            f"/api/variable-income/{TICKER}/orders",
            {
                "type": "market",
                "action": "buy",
                "quantity": str(ORDER_QUANTITY),
                "leveraged": False,
            },
            "compra",
        )
        for day in range(WATCH_DAYS):
            self.next_day()
            self.snapshot(f"pregao-{day + 1}")
        self.act(
            "POST",
            f"/api/fixed-income/{self.cdb_uuid}/buy",
            {"quantity": INVEST_AMOUNT},
            "aplicacao",
        )
        month = date.fromisoformat(self.state()["current_date"]).month
        while date.fromisoformat(self.state()["current_date"]).month == month:
            self.next_day()
            turned = date.fromisoformat(self.state()["current_date"]).month != month
            self.snapshot("virada" if turned else "pregao")

    def rename(self, node: Any) -> Any:
        """Troca o apelido do host e o nome único da partida pelos de exibição."""
        if isinstance(node, dict):
            return {key: self.rename(value) for key, value in node.items()}
        if isinstance(node, list):
            return [self.rename(value) for value in node]
        if node == self.nickname:
            return DISPLAY_NAME
        return MATCH_NAME if node == self.match_name else node

    def write(self) -> None:
        indices = {
            "purchase": next(
                i for i, f in enumerate(self.frames) if f["label"] == "compra"
            ),
            "investment": next(
                i for i, f in enumerate(self.frames) if f["label"] == "aplicacao"
            ),
            "monthTurn": len(self.frames) - 1,
        }
        recording = {
            "simulationId": self.simulation_id,
            "ticker": TICKER,
            "orderQuantity": ORDER_QUANTITY,
            "cdbUuid": self.cdb_uuid,
            "investAmount": INVEST_AMOUNT,
            "frameOf": indices,
        }
        frames = self.rename(
            [{"date": f["date"], "routes": f["routes"]} for f in self.frames]
        )
        body = (
            "// Gerado por `uv run python -m scripts.guided`: não editar à mão.\n"
            'import type { GuidedFrame } from "../lib/script-types";\n\n'
            f"export const recording = {json.dumps(recording, ensure_ascii=False, separators=COMPACT)} as const;\n\n"
            f"export const frames = {json.dumps(frames, ensure_ascii=False, separators=COMPACT)} satisfies GuidedFrame[];\n"
        )
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT.write_text(body, encoding="utf-8")
        print(f"{OUTPUT} ({len(body) // 1024} KB, {len(frames)} quadros)")


def main() -> None:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[1])
    parser.add_argument("--url", default="http://localhost:8100")
    parser.add_argument("--stop-active", action="store_true")
    parser.add_argument(
        "--host",
        default=config.toml.host.nickname,
        help="apelido do host do app (padrão: o do config.toml)",
    )
    args = parser.parse_args()
    recorder = Recorder(args.url, args.host)
    recorder.enter()
    try:
        recorder.create_match(args.stop_active)
        recorder.run()
        recorder.write()
    finally:
        if recorder.simulation_id:
            recorder.call("POST", "/api/simulation/stop")
        recorder.leave()


if __name__ == "__main__":
    main()
