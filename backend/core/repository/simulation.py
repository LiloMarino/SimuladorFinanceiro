import random
import re
from datetime import UTC, date, datetime
from typing import Any

from sqlalchemy import delete, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.core.decorators.transactional_method import transactional
from backend.core.dto.simulation import (
    SimulationResultDTO,
    SimulationSettingsDTO,
    SimulationSummaryDTO,
)
from backend.core.exceptions.http_exceptions import ConflictError
from backend.core.models.models import SimulationResults, Simulations

_DEFAULT_NAME_PREFIX = "Simulação #"
_DEFAULT_NAME_PATTERN = re.compile(r"^Simulação #(\d+)$")


def encode_rules(settings: SimulationSettingsDTO) -> dict[str, Any]:
    """As regras como `Simulations.rules` as guarda: as configurações sem o nome."""
    return settings.model_dump(mode="json", exclude={"name"})


def decode_settings(name: str, rules: dict[str, Any]) -> SimulationSettingsDTO:
    """As configurações da partida, lidas de `Simulations.rules`; é a única porta de leitura."""
    return SimulationSettingsDTO.model_validate({**rules, "name": name})


class SimulationRepository:
    @transactional
    def create_simulation(
        self,
        session: Session,
        settings: SimulationSettingsDTO,
        *,
        is_backtest: bool = False,
        is_draft: bool = False,
        random_seed: int | None = None,
    ) -> int:
        now = datetime.now(UTC)
        simulation = Simulations(
            name=settings.name,
            rules=encode_rules(settings),
            random_seed=(
                random.SystemRandom().randrange(2**31)
                if random_seed is None
                else random_seed
            ),
            is_backtest=is_backtest,
            is_draft=is_draft,
            created_at=now,
            last_simulated_at=now,
        )
        session.add(simulation)
        try:
            session.flush()
        except IntegrityError as exc:
            raise ConflictError(
                f"Já existe uma simulação com o nome '{settings.name}'."
            ) from exc
        return simulation.id

    @transactional
    def get_simulation(
        self, session: Session, simulation_id: int
    ) -> SimulationSummaryDTO | None:
        simulation = session.get(Simulations, simulation_id)
        if simulation is None:
            return None
        return self._to_summary(simulation)

    @transactional
    def existing_ids(self, session: Session, simulation_ids: list[int]) -> set[int]:
        """Quais das partidas pedidas existem, rascunhos inclusive."""
        return set(
            session.scalars(
                select(Simulations.id).where(Simulations.id.in_(simulation_ids))
            )
        )

    @transactional
    def list_simulations(
        self, session: Session, search: str | None = None
    ) -> list[SimulationSummaryDTO]:
        stmt = (
            select(Simulations)
            .where(Simulations.is_draft.is_(False))
            .order_by(Simulations.last_simulated_at.desc())
        )
        if search:
            stmt = stmt.where(Simulations.name.ilike(f"%{search}%"))
        simulations = session.scalars(stmt).all()
        return [self._to_summary(s) for s in simulations]

    @transactional
    def get_results(
        self, session: Session, simulation_ids: list[int]
    ) -> dict[int, tuple[date | None, SimulationResultDTO]]:
        """A classificação guardada e o último dia gravado que ela cobre, por partida; a partida sem linha fica de fora."""
        rows = session.scalars(
            select(SimulationResults).where(
                SimulationResults.simulation_id.in_(simulation_ids)
            )
        ).all()
        return {
            row.simulation_id: (
                row.as_of,
                SimulationResultDTO(
                    leader_reached_goal=row.leader_reached_goal,
                    players_count=row.players_count,
                    leader_name=row.leader_name,
                    positions=row.positions,
                    last_standing=row.last_standing,
                ),
            )
            for row in rows
        }

    def get_result(
        self, simulation_id: int
    ) -> tuple[date | None, SimulationResultDTO] | None:
        """A classificação guardada da partida e o último dia gravado que ela cobre; None numa partida sem linha."""
        return self.get_results([simulation_id]).get(simulation_id)

    @transactional
    def save_result(
        self,
        session: Session,
        simulation_id: int,
        as_of: date | None,
        result: SimulationResultDTO,
    ) -> None:
        """Grava a classificação da partida, no lugar da que havia; roda na transação aberta, junto dos snapshots do dia."""
        values = {
            "as_of": as_of,
            "leader_reached_goal": result.leader_reached_goal,
            "players_count": result.players_count,
            "leader_name": result.leader_name,
            "positions": result.positions,
            "last_standing": result.last_standing,
        }
        session.execute(
            insert(SimulationResults)
            .values(simulation_id=simulation_id, **values)
            .on_conflict_do_update(
                index_elements=[SimulationResults.simulation_id], set_=values
            )
        )

    @transactional
    def get_random_seed(self, session: Session, simulation_id: int) -> int:
        return session.execute(
            select(Simulations.random_seed).where(Simulations.id == simulation_id)
        ).scalar_one()

    @transactional
    def touch_last_simulated(self, session: Session, simulation_id: int) -> None:
        session.execute(
            update(Simulations)
            .where(Simulations.id == simulation_id)
            .values(last_simulated_at=datetime.now(UTC))
        )

    @transactional
    def generate_default_name(self, session: Session) -> str:
        # Calcula o maior N entre os nomes no padrão "Simulação #N" e retorna N+1.
        names = session.scalars(
            select(Simulations.name).where(
                Simulations.name.op("~")(r"^Simulação #\d+$")
            )
        ).all()
        max_index = 0
        for name in names:
            match = _DEFAULT_NAME_PATTERN.match(name)
            if match:
                max_index = max(max_index, int(match.group(1)))
        return f"{_DEFAULT_NAME_PREFIX}{max_index + 1}"

    @transactional
    def rename(
        self, session: Session, simulation_id: int, name: str
    ) -> SimulationSummaryDTO:
        simulation = session.get(Simulations, simulation_id)
        if simulation is None:
            raise ConflictError("Simulação não encontrada.")
        simulation.name = name
        try:
            session.flush()
        except IntegrityError as exc:
            raise ConflictError(
                f"Já existe uma simulação com o nome '{name}'."
            ) from exc
        return self._to_summary(simulation)

    @transactional
    def delete(self, session: Session, simulation_id: int) -> bool:
        # Jogadores, eventos, snapshots, a cópia congelada das séries e as ações que a partida
        # criou (com o preço, os eventos corporativos e a gestora delas) saem em cascata pelas
        # chaves estrangeiras.
        deleted_id = session.scalar(
            delete(Simulations)
            .where(Simulations.id == simulation_id)
            .returning(Simulations.id)
        )
        return deleted_id is not None

    @transactional
    def delete_drafts(self, session: Session) -> list[int]:
        """Apaga os rascunhos que um processo encerrado deixou, com a série da cópia deles; devolve os ids."""
        return list(
            session.scalars(
                delete(Simulations)
                .where(Simulations.is_draft.is_(True))
                .returning(Simulations.id)
            )
        )

    @staticmethod
    def _to_summary(simulation: Simulations) -> SimulationSummaryDTO:
        return SimulationSummaryDTO(
            **decode_settings(simulation.name, simulation.rules).model_dump(),
            id=simulation.id,
            is_backtest=simulation.is_backtest,
            created_at=simulation.created_at,
            last_simulated_at=simulation.last_simulated_at,
        )
