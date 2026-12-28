"""O que os bots que fundam banco e empresa têm em comum: o sorteio de quem funda e a ordem
dos nomes da partida."""

from __future__ import annotations

import random
from collections.abc import Sequence
from functools import cache

from backend.core.dto.player import PlayerDTO


@cache
def _draw(seed: int, salt: str, nickname: str) -> float:
    return random.Random(f"{seed}:{salt}:{nickname}").random()


def drawn(seed: int, salt: str, bots: Sequence[PlayerDTO]) -> list[PlayerDTO]:
    """Os bots na ordem do sorteio de `salt`: ela sai da semente e do apelido, então o bot
    que entra depois não muda a ordem dos que já estavam."""
    return sorted(bots, key=lambda bot: _draw(seed, salt, bot.nickname))


def shuffled[T](seed: int, salt: str, items: Sequence[T]) -> list[T]:
    """`items` na ordem que a partida usa, sorteada da semente."""
    return random.Random(f"{seed}:{salt}").sample(list(items), len(items))
