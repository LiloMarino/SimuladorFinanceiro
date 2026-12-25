"""
"Ganhe a eleição": fundar o partido, prometer, fazer campanha, passar ao 2º turno,
contribuir, vencer e chegar à posse.
"""

from typing import Any

from scripts.guided.campaign import EVENT, PARTY, PROMISE, CampaignRecipe
from scripts.guided.recorder import GUIDED_MATCH, Recorder


class Election(CampaignRecipe):
    output = GUIDED_MATCH / "scripts" / "election.frames.ts"

    def run(self, recorder: Recorder) -> None:
        self.campaign(recorder)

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

    def exports(self, recorder: Recorder) -> dict[str, Any]:
        return {
            "party": PARTY,
            "promise": PROMISE,
            "eventGroup": EVENT["group"],
            "contribution": self.contribution,
            "frameOf": self.frame_of,
        }
