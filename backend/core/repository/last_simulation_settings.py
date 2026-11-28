from typing import Any

from sqlalchemy import delete, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from backend.core.decorators.transactional_method import transactional
from backend.core.models.models import LastSimulationSettings


class LastSimulationSettingsRepository:
    """Guarda somente a última regra usada para criar uma nova partida e o preset de onde ela veio."""

    @transactional
    def get(self, session: Session) -> dict[str, Any] | None:
        settings = session.get(LastSimulationSettings, 1)
        return settings.settings if settings is not None else None

    @transactional
    def get_applied_preset_id(self, session: Session) -> int | None:
        settings = session.get(LastSimulationSettings, 1)
        return settings.applied_preset_id if settings is not None else None

    @transactional
    def save(self, session: Session, settings: dict[str, Any]) -> None:
        """Grava as regras e mantém o preset aplicado."""
        statement = insert(LastSimulationSettings).values(id=1, settings=settings)
        session.execute(
            statement.on_conflict_do_update(
                index_elements=["id"], set_={"settings": statement.excluded.settings}
            )
        )

    @transactional
    def save_with_preset(
        self, session: Session, settings: dict[str, Any], preset_id: int
    ) -> None:
        """Grava as regras junto do preset de onde vêm."""
        statement = insert(LastSimulationSettings).values(
            id=1, settings=settings, applied_preset_id=preset_id
        )
        session.execute(
            statement.on_conflict_do_update(
                index_elements=["id"],
                set_={
                    "settings": statement.excluded.settings,
                    "applied_preset_id": statement.excluded.applied_preset_id,
                },
            )
        )

    @transactional
    def forget_preset(self, session: Session) -> None:
        """As regras guardadas deixam de vir de um preset."""
        session.execute(
            update(LastSimulationSettings)
            .where(LastSimulationSettings.id == 1)
            .values(applied_preset_id=None)
        )

    @transactional
    def clear(self, session: Session) -> None:
        session.execute(
            delete(LastSimulationSettings).where(LastSimulationSettings.id == 1)
        )
