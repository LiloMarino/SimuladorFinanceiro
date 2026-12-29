"""
O aviso dos negócios do jogador, o resumo que o menu assina: chega a cada um já montado para ele.

A mudança em gestora, banco ou empresa só marca, e a publicação sai uma vez, ao fechar a
operação mais externa, com o estado final.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from backend.features.simulation.feed_support import guarded, publish_each

if TYPE_CHECKING:
    from backend.features.simulation.simulation import Simulation


class MyVenturesFeed:
    """Os avisos dos negócios de uma partida; todos os métodos rodam com o lock da simulação."""

    def __init__(self, simulation: Simulation):
        self._simulation = simulation
        self._changed = False

    def mark(self) -> None:
        """Quem comanda o quê, ou quem pode fundar, pode ter mudado."""
        self._changed = True

    def flush(self) -> None:
        """Entrega o estado atual a quem assina; sem mudança marcada não sai nada."""
        simulation = self._simulation
        if not self._changed:
            return
        self._changed = False
        guarded(
            lambda: publish_each(
                "my_ventures_update",
                lambda player: [simulation.get_my_ventures(player)],
            ),
            "os negócios do jogador",
        )
