from decimal import Decimal

from pydantic import Field, model_validator

from backend.core.dto.base import BaseDTO
from backend.core.dto.simulation import SimulationSettingsDTO
from backend.core.enum import MedalConditionKind, MedalTier

# As condições que medem ganho: a perda máxima só vale ao lado de uma delas
GAIN_CONDITIONS = frozenset(
    {MedalConditionKind.NETWORTH_ABOVE, MedalConditionKind.BEATS_CDI}
)
# As condições que pedem um valor (o patrimônio ou a fração da queda)
VALUED_CONDITIONS = frozenset(
    {MedalConditionKind.NETWORTH_ABOVE, MedalConditionKind.MAX_DRAWDOWN_BELOW}
)
MEDAL_ORDER = (MedalTier.BRONZE, MedalTier.SILVER, MedalTier.GOLD)


class MedalConditionDTO(BaseDTO):
    kind: MedalConditionKind
    # O patrimônio em reais, ou a queda máxima em fração (0,20 é 20%); nulo em "acima do CDI"
    value: Decimal | None = None

    @model_validator(mode="after")
    def _value_matches_kind(self) -> "MedalConditionDTO":
        if self.kind in VALUED_CONDITIONS and self.value is None:
            raise ValueError(f"A condição {self.kind.value} precisa de um valor.")
        if self.kind not in VALUED_CONDITIONS and self.value is not None:
            raise ValueError(f"A condição {self.kind.value} não leva valor.")
        if (
            self.kind is MedalConditionKind.MAX_DRAWDOWN_BELOW
            and self.value is not None
            and not 0 < self.value < 1
        ):
            raise ValueError("A perda máxima é uma fração entre 0 e 1.")
        return self


class MedalTierDTO(BaseDTO):
    """Um degrau de medalha: o jogador precisa cumprir todas as condições dele."""

    tier: MedalTier
    conditions: list[MedalConditionDTO] = Field(min_length=1)

    @model_validator(mode="after")
    def _drawdown_needs_gain(self) -> "MedalTierDTO":
        # Ficar parado no caixa nunca cai: a perda máxima sozinha daria a medalha a quem não jogou
        kinds = {condition.kind for condition in self.conditions}
        if MedalConditionKind.MAX_DRAWDOWN_BELOW in kinds and not (
            kinds & GAIN_CONDITIONS
        ):
            raise ValueError(
                "O degrau com perda máxima precisa também de uma condição de ganho."
            )
        return self


def validate_medals(medals: list[MedalTierDTO]) -> list[MedalTierDTO]:
    """Os três degraus, um de cada, do bronze ao ouro."""
    if tuple(medal.tier for medal in medals) != MEDAL_ORDER:
        raise ValueError("O cenário tem um degrau de bronze, um de prata e um de ouro.")
    return medals


class ScenarioDTO(BaseDTO):
    id: int
    name: str
    # Posição na lista, da mais fácil para a mais difícil
    difficulty: int
    # O texto que abre a partida
    opening: str
    # As regras no formato do preset; o que faltar vem do padrão
    config: dict[str, object]
    medals: list[MedalTierDTO]

    @model_validator(mode="after")
    def _three_tiers(self) -> "ScenarioDTO":
        validate_medals(self.medals)
        return self


class ScenarioSummaryDTO(ScenarioDTO):
    # A melhor medalha que quem pede a lista já conquistou neste cenário
    best_medal: MedalTier | None


class ScenarioLoadResponse(BaseDTO):
    settings: SimulationSettingsDTO
    scenario: ScenarioDTO
