"""
"Governe o país": da posse, propor o auxílio, negociar a maioria, ver a medida valer e o
efeito dela, prometer obras na campanha seguinte, vencer a reeleição e fechar o mandato.
"""

from datetime import date, timedelta
from typing import Any

from scripts.guided.campaign import PARTY, CampaignRecipe
from scripts.guided.recorder import (
    GUIDED_MATCH,
    FrameStep,
    Read,
    Recorder,
    read,
)

MEASURE_KIND = "WELFARE_SPENDING"
# Cada medida de gasto anda meio ponto do PIB: a promessa de 2,5% leva duas
STEPS = ("0.02", "0.025")
# A bancada com que o roteiro negocia a maioria
ALLY = "ACI"
# O grupo que recebe o auxílio
BENEFICIARIES = "WELFARE"
REELECTION_PROMISE = {"kind": "PUBLIC_WORKS", "target": "0.03"}
# O dia da leitura do efeito, alguns meses depois de o auxílio chegar ao prometido
EFFECT_READING = date(2023, 11, 1)
TERM_END = date(2026, 12, 31)
# Os meses de indicadores que vão no painel econômico
ECONOMY_MONTHS = 24

FAILED = "Nada foi gravado: ajuste o roteiro e grave de novo."


def welfare_queued(panel: dict[str, Any]) -> dict[str, Any]:
    """A medida do auxílio que espera o voto."""
    return next(
        measure
        for measure in panel["queue"]
        if measure["kind"] == MEASURE_KIND and measure["status"] == "QUEUED"
    )


def satisfaction(panel: dict[str, Any]) -> int:
    """A aprovação do grupo que recebe o auxílio."""
    return next(
        group["satisfaction"]
        for group in panel["approval"]["groups"]
        if group["group"] == BENEFICIARIES
    )


class Government(CampaignRecipe):
    output = GUIDED_MATCH / "scripts" / "government.frames.ts"

    def __init__(self) -> None:
        super().__init__()
        self.governing = False
        # O valor digitado no diálogo da medida, cuja prévia se lê antes do envio
        self.measure_draft: str | None = None
        # As bancadas com a prévia do acordo, lidas antes de negociar
        self.deal_drafts: list[int] = []
        self.ally = 0

    def prepare(self, recorder: Recorder) -> None:
        # A campanha até a posse abre o roteiro e fica fora da gravação
        super().prepare(recorder)
        self.campaign(recorder)
        recorder.discard()
        self.frame_of = {}
        self.governing = True

    def reads(self, recorder: Recorder) -> list[Read]:
        screens = super().reads(recorder)
        if not self.governing:
            return screens
        screens += [
            read("/api/government/base"),
            read("/api/government/balances"),
            read("/api/government/budget"),
            read("/api/government/state-companies"),
            read("/api/government/sovereign-fund"),
        ]
        if self.measure_draft:
            body = {"kind": MEASURE_KIND, "value": self.measure_draft}
            screens.append(read("/api/government/measures/preview", body=body))
        screens += [
            read("/api/government/deals/preview", query=f"bloc_key={key}")
            for key in self.deal_drafts
        ]
        return screens

    def trim(self, path: str, data: Any) -> Any:
        """
        Os gráficos do mandato cabem no arquivo com a carteira em um ponto por mês, até hoje,
        e a economia nos dois últimos anos.
        """
        if path == "/api/portfolio/history":
            return [*data[: -1 : FrameStep.MONTH], *data[-1:]]
        if path == "/api/economy":
            return {**data, "points": data["points"][-ECONOMY_MONTHS:]}
        return super().trim(path, data)

    def run(self, recorder: Recorder) -> None:
        self.ask_for_the_aid(recorder)
        self.negotiate(recorder)
        self.wait_for_effect(recorder, "first")
        self.complete_the_aid(recorder)
        self.read_effect(recorder)
        self.run_again(recorder)

    def government(self, recorder: Recorder) -> dict[str, Any]:
        return recorder.call("GET", "/api/government")

    def propose(self, recorder: Recorder, label: str, value: str) -> int:
        self.measure_draft = None
        return recorder.act(
            label,
            "post",
            "/api/government/measures",
            {"kind": MEASURE_KIND, "value": value},
        )

    def ask_for_the_aid(self, recorder: Recorder) -> None:
        blocs = recorder.call("GET", "/api/government/base")["blocs"]
        self.ally = next(bloc["key"] for bloc in blocs if bloc["abbr"] == ALLY)
        self.deal_drafts = [
            bloc["key"]
            for bloc in blocs
            if not bloc["governing"] and bloc["blocker"] is None
        ]
        self.measure_draft = STEPS[0]
        recorder.snapshot("posse")
        self.frame_of["measure"] = self.propose(recorder, "medida", STEPS[0])
        self.check_short(self.government(recorder))

    def negotiate(self, recorder: Recorder) -> None:
        self.deal_drafts = []
        self.frame_of["deal"] = recorder.act(
            "acordo", "post", "/api/government/deals", {"bloc_key": self.ally}
        )
        recorder.next_day()
        self.frame_of["answer"] = recorder.snapshot("resposta")
        self.check_deal(recorder.call("GET", "/api/government/base"))
        self.check_majority(self.government(recorder))

    def wait_for_effect(
        self, recorder: Recorder, step: str, *, monthly_screens: bool = True
    ) -> None:
        """Da medida na fila até ela valer, parando no dia do voto."""
        measure = welfare_queued(self.government(recorder))
        # O Congresso vota na virada do dia de votação: o placar aparece no pregão seguinte
        self.frame_of[f"{step}Vote"] = recorder.fast_forward(
            date.fromisoformat(measure["vote_date"]) + timedelta(days=1),
            monthly_screens=monthly_screens,
        )
        voted = next(
            m for m in self.government(recorder)["queue"] if m["id"] == measure["id"]
        )
        self.check_approved(voted)
        self.frame_of[f"{step}Effect"] = recorder.fast_forward(
            date.fromisoformat(voted["effective"]),
            step=FrameStep.WEEK,
            monthly_screens=monthly_screens,
        )

    def complete_the_aid(self, recorder: Recorder) -> None:
        self.measure_draft = STEPS[1]
        self.frame_of["secondDraft"] = recorder.snapshot("vale")
        self.frame_of["second"] = self.propose(recorder, "segunda", STEPS[1])
        self.check_majority(self.government(recorder))
        self.wait_for_effect(recorder, "second", monthly_screens=False)
        self.check_fulfilled(self.government(recorder))

    def read_effect(self, recorder: Recorder) -> None:
        self.frame_of["reading"] = recorder.fast_forward(
            EFFECT_READING, step=FrameStep.WEEK, monthly_screens=False
        )
        self.check_approval(
            self.government_at(recorder, 0),
            self.government_at(recorder, self.month_before_effect(recorder)),
            self.government(recorder),
        )

    def month_before_effect(self, recorder: Recorder) -> int:
        """
        O último quadro com o painel do governo antes de o auxílio subir: é dele que sai a
        aprovação de comparação.
        """
        first = recorder.frames[self.frame_of["firstEffect"]]["date"]
        self.frame_of["beforeEffect"] = max(
            index
            for index, frame in enumerate(recorder.frames)
            if frame["date"] < first[:7]
            and any(route["url"] == "/api/government" for route in frame["routes"])
        )
        return self.frame_of["beforeEffect"]

    @staticmethod
    def government_at(recorder: Recorder, index: int) -> dict[str, Any]:
        """O painel do governo como o quadro `index` o mostra."""
        return next(
            route["response"]
            for frame in reversed(recorder.frames[: index + 1])
            for route in frame["routes"]
            if route["url"] == "/api/government" and route["method"] == "get"
        )

    def run_again(self, recorder: Recorder) -> None:
        dates = recorder.call("GET", "/api/government/election")["dates"]
        first_round = date.fromisoformat(dates["first_round"])
        self.frame_of["campaign"] = recorder.fast_forward(
            date.fromisoformat(dates["campaign_start"]),
            step=FrameStep.MONTH,
            monthly_screens=False,
        )
        self.promise_draft = REELECTION_PROMISE
        self.frame_of["campaignDraft"] = recorder.snapshot("campanha")
        self.promise_draft = None
        self.frame_of["reelectionPromise"] = recorder.act(
            "obras",
            "put",
            "/api/government/promises",
            {"promises": [REELECTION_PROMISE]},
        )
        self.frame_of["firstRound"] = recorder.fast_forward(
            first_round, step=FrameStep.WEEK, monthly_screens=False
        )
        self.check_runoff(recorder.call("GET", "/api/government/election"))
        runoff = date.fromisoformat(dates["runoff"])
        # O dia seguinte ao 1º turno traz a 1ª pesquisa do 2º
        self.frame_of["runoffPoll"] = recorder.fast_forward(
            first_round + timedelta(days=1), monthly_screens=False
        )
        self.frame_of["runoff"] = recorder.fast_forward(
            runoff, step=FrameStep.WEEK, monthly_screens=False
        )
        self.check_victory(recorder.call("GET", "/api/government/election"))
        self.frame_of["termEnd"] = recorder.fast_forward(
            TERM_END, step=FrameStep.WEEK, monthly_screens=False
        )

    @staticmethod
    def check_short(panel: dict[str, Any]) -> None:
        """O roteiro conta os votos e eles faltam antes do acordo."""
        vote = welfare_queued(panel)["vote"]
        if vote["high"] >= vote["needed"] or vote["pass_chance"] > 0.1:
            raise RuntimeError(f"A medida já passa sem acordo. {FAILED}")

    @staticmethod
    def check_deal(base: dict[str, Any]) -> None:
        """A bancada do roteiro aceita o acordo no pregão seguinte."""
        deal = base["my_deal"] or {}
        if not any(
            item["abbr"] == ALLY and item["status"] == "ACTIVE"
            for item in [deal, *base["deals"]]
            if item
        ):
            raise RuntimeError(f"O {ALLY} não fechou o acordo. {FAILED}")

    @staticmethod
    def check_majority(panel: dict[str, Any]) -> None:
        """Com o acordo, a previsão da medida na fila passa."""
        vote = welfare_queued(panel)["vote"]
        if vote["low"] < vote["needed"] or vote["pass_chance"] < 0.9:
            raise RuntimeError(f"A previsão segue reprovando a medida. {FAILED}")

    @staticmethod
    def check_approved(measure: dict[str, Any]) -> None:
        if measure["status"] != "APPROVED":
            raise RuntimeError(f"O Congresso não aprovou a medida. {FAILED}")

    @staticmethod
    def check_fulfilled(panel: dict[str, Any]) -> None:
        items = (panel["promises"] or {}).get("items", [])
        if not any(
            item["promise"]["kind"] == MEASURE_KIND and item["state"] == "FULFILLED"
            for item in items
        ):
            raise RuntimeError(f"A promessa não consta como cumprida. {FAILED}")

    @staticmethod
    def check_approval(
        inauguration: dict[str, Any],
        before: dict[str, Any],
        after: dict[str, Any],
    ) -> None:
        """
        Quem recebe o auxílio aprovava menos no mês anterior ao efeito do que na posse, e
        passa a aprovar mais do que nos dois momentos.
        """
        start, low, end = (satisfaction(p) for p in (inauguration, before, after))
        if not (low < start < end):
            raise RuntimeError(
                f"A aprovação de quem recebe foi {start}, {low} e {end}: "
                f"o roteiro pede queda e depois alta. {FAILED}"
            )

    def exports(self, recorder: Recorder) -> dict[str, Any]:
        return {
            "party": PARTY,
            "kind": MEASURE_KIND,
            "steps": STEPS,
            "ally": {"key": self.ally, "abbr": ALLY},
            "beneficiaries": BENEFICIARIES,
            "reelectionPromise": REELECTION_PROMISE,
            "frameOf": self.frame_of,
        }
