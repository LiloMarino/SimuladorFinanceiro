"""
"Ganhe a eleição": fundar o partido, prometer, fazer campanha, passar ao 2º turno,
contribuir, vencer e chegar à posse.
"""

from datetime import date, timedelta
from typing import Any

from scripts.guided.recorder import (
    GUIDED_MATCH,
    FrameStep,
    NewMatch,
    Read,
    Recipe,
    Recorder,
    read,
)

PARTY = {
    "name": "Partido da Praça",
    "abbr": "PRA",
    # A cor que o formulário traz marcada para quem tem a 1ª cor de jogador
    "color": "#2350D8",
    "flags": ["SOCIAL_JUSTICE", "STABILITY", "DEVELOPMENT"],
}
PLAYER_COLOR = "chart-1"
PROMISE = {"kind": "WELFARE_SPENDING", "target": "0.025"}
EVENT = {"action": "EVENT", "group": "WELFARE", "rival_id": None}
# O dia em que o fundo público chega ao caixa do partido e sai a 1ª pesquisa
FIRST_FUND = date(2022, 7, 1)
# A pesquisa que já traz o efeito do evento de julho
POLL_AFTER_EVENT = date(2022, 8, 1)


class Election(Recipe):
    output = GUIDED_MATCH / "scripts" / "election.frames.ts"
    origin = NewMatch(
        {
            "start_date": "2022-06-27",
            "end_date": "2027-12-31",
            "government_enabled": True,
            "first_election": "2022-10-02",
            "computer_difficulty": "EASY",
            "starting_cash": "80000",
            "monthly_salary": "0",
            "monthly_expense": "0",
            "unexpected_per_year": 0,
            "monthly_contribution": "0",
        }
    )

    def __init__(self) -> None:
        self.founded = False
        # A prévia das promessas é lida com o diálogo ainda por usar: entre a fundação e o anúncio
        self.previewing = False
        self.contribution = ""
        self.frame_of: dict[str, int] = {}

    def prepare(self, recorder: Recorder) -> None:
        # A partida nasce pausada pela abertura da campanha; no roteiro a pausa é do host
        recorder.call("POST", "/api/set-speed", {"speed": 0})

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
            read("/api/portfolio/dividends"),
            read("/api/portfolio/history"),
            read(
                "/api/simulation/{simulation_id}", simulation_id=recorder.simulation_id
            ),
            read("/api/statistics/next-update"),
            read("/api/economy"),
            read("/api/government"),
            read("/api/government/status"),
            read("/api/government/election"),
            read("/api/government/map"),
            read("/api/funds/accounts"),
        ]
        # A campanha e as promessas respondem a quem já tem partido
        member = [
            read("/api/government/campaign"),
            read("/api/government/campaign/history"),
            read("/api/government/promises"),
        ]
        if self.previewing:
            body = {"promises": [PROMISE]}
            member.append(read("/api/government/promises/preview", body=body))
        if not self.founded:
            return screens
        return [*screens, *member, *self.federation_preview(recorder)]

    @staticmethod
    def federation_preview(recorder: Recorder) -> list[Read]:
        """
        O diálogo de federação fica montado na Eleição e pede a prévia com o 1º parceiro
        livre e o partido do jogador na cabeça da chapa.
        """
        panel = recorder.call("GET", "/api/government/election")
        partner = next(
            (
                o["party_id"]
                for o in panel["federation_options"]
                if o["blocked"] is None
            ),
            None,
        )
        if partner is None:
            return []
        body = {
            "partner_id": partner,
            "candidate_party_id": panel["my_party"]["party_id"],
        }
        return [read("/api/government/federations/preview", body=body)]

    def trim(self, path: str, data: Any) -> Any:
        """O jogador dos quadros tem a 1ª cor de jogador, a que o formulário do partido traz."""
        if path == "/api/simulation/players":
            return [{**player, "color": PLAYER_COLOR} for player in data]
        return data

    def run(self, recorder: Recorder) -> None:
        recorder.snapshot("inicio")
        self.founded = self.previewing = True
        self.frame_of["founding"] = recorder.act(
            "fundacao",
            "post",
            "/api/government/parties",
            {**PARTY, "contribution": "0", "congress": "0"},
        )
        self.previewing = False
        self.frame_of["promise"] = recorder.act(
            "promessa", "put", "/api/government/promises", {"promises": [PROMISE]}
        )
        dates = recorder.call("GET", "/api/government/election")["dates"]
        first_round = date.fromisoformat(dates["first_round"])
        self.frame_of["firstFund"] = recorder.fast_forward(FIRST_FUND)
        self.frame_of["event"] = recorder.act(
            "evento", "post", "/api/government/campaign/actions", EVENT
        )
        self.check_event(recorder.frames[-1]["routes"][-1]["response"])
        self.frame_of["augustPoll"] = recorder.fast_forward(
            POLL_AFTER_EVENT, step=FrameStep.WEEK
        )
        self.check_poll(recorder.call("GET", "/api/government/election"))
        # A 1ª pesquisa do 2º turno sai no pregão seguinte à apuração do 1º
        self.frame_of["runoffPoll"] = recorder.fast_forward(
            first_round + timedelta(days=1), step=FrameStep.WEEK
        )
        self.frame_of["firstRound"] = self.frame_on(recorder, first_round)
        self.check_runoff(recorder.call("GET", "/api/government/election"))
        self.contribution = (
            f"{float(recorder.call('GET', '/api/portfolio')['cash']):.2f}"
        )
        self.frame_of["contribution"] = recorder.act(
            "contribuicao",
            "post",
            "/api/government/runoff/contribution",
            {"amount": self.contribution},
        )
        runoff = date.fromisoformat(dates["runoff"])
        recorder.fast_forward(runoff, step=FrameStep.WEEK)
        self.frame_of["runoff"] = len(recorder.frames) - 1
        self.check_victory(recorder.call("GET", "/api/government/election"))
        self.frame_of["inauguration"] = recorder.fast_forward(
            date.fromisoformat(dates["inauguration"]), step=FrameStep.WEEK
        )

    @staticmethod
    def frame_on(recorder: Recorder, day: date) -> int:
        return next(
            index
            for index, frame in enumerate(recorder.frames)
            if frame["date"] == day.isoformat()
        )

    @staticmethod
    def check_event(roll: dict[str, Any]) -> None:
        """O roteiro mostra um evento que deu certo: dado na faixa normal ou acima."""
        if roll["entry"]["band"] not in ("NORMAL", "GOOD", "VIRAL"):
            raise RuntimeError(
                "O dado do evento foi fraco: nada foi gravado, grave de novo."
            )

    @staticmethod
    def check_poll(panel: dict[str, Any]) -> None:
        """
        A pesquisa conta a história do evento: o partido sobe no grupo dele e não cai
        no eleitorado, pelos números inteiros que a tela mostra.
        """
        mine = panel["my_party"]["party_id"]

        def points(entries: list[dict[str, Any]]) -> int:
            return next(
                round(float(entry["points"]))
                for entry in entries
                if entry["party_id"] == mine
            )

        before, after = panel["polls"][-2:]
        group_before, group_after = (
            next(
                points(group["entries"])
                for group in poll["groups"]
                if group["group"] == EVENT["group"]
            )
            for poll in (before, after)
        )
        if group_after < group_before + 2 or points(after["entries"]) < points(
            before["entries"]
        ):
            raise RuntimeError(
                "A pesquisa não mostra alta no grupo do evento: "
                "nada foi gravado, grave de novo."
            )

    @staticmethod
    def check_runoff(panel: dict[str, Any]) -> None:
        """O roteiro pede um 2º turno com o partido do jogador entre os finalistas."""
        race = panel["runoff_race"]
        mine = panel["my_party"]["party_id"]
        if race is None or mine not in race["finalists"]:
            raise RuntimeError(
                "O partido do jogador não está num 2º turno: nada foi gravado. "
                "Ajuste as regras de partida ou os gastos do roteiro e grave de novo."
            )

    @staticmethod
    def check_victory(panel: dict[str, Any]) -> None:
        """O resultado fica na gravação: ela só vale com o jogador eleito no 2º turno."""
        result = panel["last_result"]
        mine = panel["my_party"]["party_id"]
        if result["round"] != 2 or result["winner"] != mine:
            raise RuntimeError(
                "O partido do jogador não venceu o 2º turno: nada foi gravado. "
                "Ajuste as regras de partida ou os gastos do roteiro e grave de novo."
            )

    def exports(self, recorder: Recorder) -> dict[str, Any]:
        return {
            "party": PARTY,
            "promise": PROMISE,
            "eventGroup": EVENT["group"],
            "contribution": self.contribution,
            "frameOf": self.frame_of,
        }
