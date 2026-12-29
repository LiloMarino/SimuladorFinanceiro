"""
Os avisos das ofertas públicas: o número do menu e a página chegam a quem os assina, já
montados para ele.

Gestora, banco e empresa vendem na mesma página: a mudança de qualquer um deles só marca, e a
publicação sai uma vez, ao fechar a operação mais externa, com o estado final.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from backend.features.simulation.feed_support import guarded, publish_each

if TYPE_CHECKING:
    from backend.features.simulation.simulation import Simulation


class OffersFeed:
    """Os avisos das ofertas de uma partida; todos os métodos rodam com o lock da simulação."""

    def __init__(self, simulation: Simulation):
        self._simulation = simulation
        self._changed = False

    def mark(self) -> None:
        """Algo que vende cotas ou ações mudou."""
        self._changed = True

    def flush(self) -> None:
        """Entrega o estado atual a quem assina; sem mudança marcada não sai nada."""
        simulation = self._simulation
        if not self._changed:
            return
        self._changed = False
        guarded(
            lambda: publish_each(
                "venture_offers_summary_update",
                lambda player: [simulation.get_venture_offers_summary(player)],
            ),
            "o número de ofertas",
        )
        guarded(
            lambda: publish_each(
                "venture_offers_update",
                lambda player: [simulation.get_venture_offers(player)],
            ),
            "as ofertas públicas",
        )
