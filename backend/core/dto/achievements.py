from datetime import date, datetime
from decimal import Decimal

from backend.core.dto.base import BaseDTO
from backend.core.enum import (
    AchievementCategory,
    AchievementCode,
    AchievementIcon,
    AchievementTerm,
    AchievementUnit,
)


class AchievementProgressDTO(BaseDTO):
    """Onde a conquista com meta numérica está: `current` de `goal`, na unidade `unit`."""

    current: Decimal
    goal: Decimal
    unit: AchievementUnit


class AchievementUnlockDTO(BaseDTO):
    unlocked_at: datetime
    game_date: date
    # Sem partida (simulation_id nulo): o nome vem preenchido quando a partida foi excluída e nulo quando a conquista
    # saiu no desafio da vela ou quando a partida excluída não deixou o nome
    simulation_id: int | None
    simulation_name: str | None
    # Ainda não vista: o jogador não abriu a tela depois que ela saiu
    is_new: bool


class AchievementTermDTO(BaseDTO):
    """Um trecho da descrição que a tela sublinha e explica."""

    text: str
    term: AchievementTerm


class AchievementDTO(BaseDTO):
    code: AchievementCode
    # Secreta e bloqueada: sem nome nem descrição, o servidor não os revela
    name: str | None
    description: str | None
    # Os termos do jogo que a descrição cita; vazio quando ela não cita nenhum ou não é revelada
    terms: list[AchievementTermDTO]
    icon: AchievementIcon
    category: AchievementCategory
    secret: bool
    # Conta o desafio da vela, que se joga no lobby, fora de uma partida
    from_candle_challenge: bool
    unlock: AchievementUnlockDTO | None
    progress: AchievementProgressDTO | None


class UnlockedAchievementDTO(BaseDTO):
    code: AchievementCode
    name: str
    description: str
    icon: AchievementIcon
    category: AchievementCategory
    secret: bool
    # A meta alcançada, só nas conquistas que têm barra de progresso (com unidade)
    goal: Decimal | None
    unit: AchievementUnit | None


class AchievementUnlockedEventDTO(BaseDTO):
    """As conquistas que saíram no último tick, de uma vez, para um toast só."""

    achievements: list[UnlockedAchievementDTO]
