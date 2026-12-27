"""
Os avisos dos bancos: a lista da sala chega a todos, o painel ao dono, as ações a quem as tem
abertas e o que resta de cada título vai junto do catálogo de renda fixa.

O pregão e a venda de um título mudam vários desses dados: cada mudança só marca, e a
publicação sai uma vez, ao fechar a operação mais externa, com o estado final.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from backend.core.runtime.realtime import notify, subscribed_clients
from backend.features.realtime.schemas import FixedAssetsUpdateEventDTO
from backend.features.simulation.feed_support import guarded, publish_each

if TYPE_CHECKING:
    from backend.features.simulation.simulation import Simulation

BANK_PANEL_EVENT = "bank_update"
BANK_SHARES_EVENT = "bank_shares_update"


class BanksFeed:
    """Os avisos dos bancos de uma partida; todos os métodos rodam com o lock da simulação."""

    def __init__(self, simulation: Simulation):
        self._simulation = simulation
        self._changed = False

    def mark(self) -> None:
        """Algo nos bancos mudou (balanço, plano ou emissão)."""
        self._changed = True

    def flush(self) -> None:
        """Entrega o estado atual a quem assina; sem mudança marcada não sai nada."""
        simulation = self._simulation
        if not self._changed:
            return
        self._changed = False
        banks = simulation._banks
        if banks is None:
            return
        guarded(
            lambda: publish_each(
                "banks_list_update", lambda player: [simulation.get_banks(player)]
            ),
            "a lista dos bancos",
        )
        for bank in banks.market.ventures.values():
            bank_id, owner = bank.terms.id, bank.terms.manager_player_id
            event = f"{BANK_PANEL_EVENT}:{bank_id}"
            if subscribed_clients(event):
                guarded(
                    lambda event=event, bank_id=bank_id, owner=owner: publish_each(
                        event,
                        lambda player: (
                            [simulation.get_bank(player, bank_id)]
                            if player.id == owner
                            else []
                        ),
                    ),
                    "o painel do banco",
                )
            shares_event = f"{BANK_SHARES_EVENT}:{bank_id}"
            if subscribed_clients(shares_event):
                guarded(
                    lambda event=shares_event, bank_id=bank_id: publish_each(
                        event,
                        lambda player: [simulation.get_bank_shares(player, bank_id)],
                    ),
                    "as ações do banco",
                )
        # O banco que quebrou também avisa: os títulos dele saem do catálogo
        existed = banks.market.ventures or banks.market.closed
        if existed and subscribed_clients("fixed_assets_update"):
            guarded(self._publish_offers, "os títulos de banco")

    def _publish_offers(self) -> None:
        notify(
            "fixed_assets_update",
            FixedAssetsUpdateEventDTO(
                assets=self._simulation.get_fixed_assets(),
                bank_offers=self._simulation.get_bank_offers(),
            ).to_json(),
        )
