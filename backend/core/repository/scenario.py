from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from backend.core.decorators.transactional_method import transactional
from backend.core.dto.scenario import MEDAL_ORDER, ScenarioDTO
from backend.core.enum import MedalTier
from backend.core.models.models import Scenario, ScenarioMedal


class ScenarioRepository:
    """Os cenários que vêm com o app e a melhor medalha de cada jogador em cada um."""

    @transactional
    def list(self, session: Session) -> list[ScenarioDTO]:
        statement = select(Scenario).order_by(Scenario.difficulty, Scenario.id)
        return [ScenarioDTO.model_validate(s) for s in session.scalars(statement)]

    @transactional
    def get(self, session: Session, scenario_id: int) -> ScenarioDTO | None:
        scenario = session.get(Scenario, scenario_id)
        return ScenarioDTO.model_validate(scenario) if scenario is not None else None

    @transactional
    def best_medals(self, session: Session, user_id: int) -> dict[int, MedalTier]:
        """A melhor medalha do jogador em cada cenário, pelo id do cenário."""
        rows = session.execute(
            select(ScenarioMedal.scenario_id, ScenarioMedal.tier).where(
                ScenarioMedal.user_id == user_id
            )
        ).all()
        return {scenario_id: MedalTier(tier) for scenario_id, tier in rows}

    @transactional
    def save_medal(
        self,
        session: Session,
        user_id: int,
        scenario_id: int,
        tier: MedalTier,
        simulation_id: int,
    ) -> bool:
        """Grava a medalha; a que já existe só é trocada por uma de degrau maior. Devolve se gravou."""
        current = session.get(ScenarioMedal, (user_id, scenario_id))
        if current is not None and MEDAL_ORDER.index(
            MedalTier(current.tier)
        ) >= MEDAL_ORDER.index(tier):
            return False
        statement = insert(ScenarioMedal).values(
            user_id=user_id,
            scenario_id=scenario_id,
            tier=tier.value,
            simulation_id=simulation_id,
            earned_at=datetime.now(UTC),
        )
        session.execute(
            statement.on_conflict_do_update(
                index_elements=["user_id", "scenario_id"],
                set_={
                    "tier": statement.excluded.tier,
                    "simulation_id": statement.excluded.simulation_id,
                    "earned_at": statement.excluded.earned_at,
                },
            )
        )
        return True
