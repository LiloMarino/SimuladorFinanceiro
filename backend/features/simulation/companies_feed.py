"""
Os avisos das empresas: a lista da sala chega a todos, o painel e os contratos ao dono, e as
ações a quem as tem abertas.

Uma operação muda vários desses dados: cada mudança só marca, e a publicação sai uma vez,
ao fechar a operação mais externa, com o estado final.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

from backend.core.dto.base import BaseDTO
from backend.core.dto.player import PlayerDTO
from backend.core.runtime.realtime import subscribed_clients
from backend.features.simulation.feed_support import guarded, publish_each

if TYPE_CHECKING:
    from backend.features.simulation.simulation import Simulation

COMPANY_PANEL_EVENT = "company_update"
COMPANY_CONTRACTS_EVENT = "company_contracts_update"
COMPANY_SHARES_EVENT = "company_shares_update"


class CompaniesFeed:
    """Os avisos das empresas de uma partida; todos os métodos rodam com o lock da simulação."""

    def __init__(self, simulation: Simulation):
        self._simulation = simulation
        self._changed = False

    def mark(self) -> None:
        """Algo nas empresas mudou (balanço, plano ou fábrica)."""
        self._changed = True

    def flush(self) -> None:
        """Entrega o estado atual a quem assina; sem mudança marcada não sai nada."""
        simulation = self._simulation
        if not self._changed:
            return
        self._changed = False
        companies = simulation._companies
        if companies is None:
            return
        guarded(
            lambda: publish_each(
                "companies_list_update",
                lambda player: [simulation.get_companies(player)],
            ),
            "a lista das empresas",
        )
        for company in companies.market.ventures.values():
            company_id, owner = company.terms.id, company.terms.manager_player_id
            for channel, read, label in (
                (COMPANY_PANEL_EVENT, simulation.get_company, "o painel da empresa"),
                (
                    COMPANY_CONTRACTS_EVENT,
                    simulation.get_company_contracts,
                    "os contratos da empresa",
                ),
            ):
                self._publish_to_owner(
                    f"{channel}:{company_id}", company_id, owner, read, label
                )
            shares_event = f"{COMPANY_SHARES_EVENT}:{company_id}"
            if subscribed_clients(shares_event):
                guarded(
                    lambda event=shares_event, company_id=company_id: publish_each(
                        event,
                        lambda player: [
                            simulation.get_company_shares(player, company_id)
                        ],
                    ),
                    "as ações da empresa",
                )

    def _publish_to_owner(
        self,
        event: str,
        company_id: int,
        owner: int,
        read: Callable[[PlayerDTO, int], BaseDTO],
        label: str,
    ) -> None:
        if subscribed_clients(event):
            guarded(
                lambda: publish_each(
                    event,
                    lambda player: (
                        [read(player, company_id)] if player.id == owner else []
                    ),
                ),
                label,
            )
