import datetime

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import distinct_on, insert
from sqlalchemy.orm import Session

from backend.core.decorators.transactional_method import transactional
from backend.core.dto.profession import (
    MechanicState,
    ProfessionPeriodDTO,
    initial_state,
    state_from_json,
)
from backend.core.enum import Profession
from backend.core.models.models import (
    Players,
    ProfessionPeriods,
    ProfessionStates,
)


def _upsert_state(
    session: Session, simulation_id: int, player_id: int, state: MechanicState
) -> None:
    values = {
        "simulation_id": simulation_id,
        "player_id": player_id,
        "state": state.to_json(),
    }
    statement = insert(ProfessionStates).values(values)
    session.execute(
        statement.on_conflict_do_update(
            index_elements=["simulation_id", "player_id"],
            set_={"state": statement.excluded.state},
        )
    )


def _upsert_period(
    session: Session,
    simulation_id: int,
    player_id: int,
    profession: Profession,
    start: datetime.date,
) -> None:
    values = {
        "simulation_id": simulation_id,
        "player_id": player_id,
        "start_date": start,
        "profession": profession.value,
    }
    statement = insert(ProfessionPeriods).values(values)
    session.execute(
        statement.on_conflict_do_update(
            index_elements=["simulation_id", "player_id", "start_date"],
            set_={"profession": statement.excluded.profession},
        )
    )


def current_professions(session: Session, simulation_id: int) -> dict[int, Profession]:
    """A profissão atual de cada jogador da partida, por `player_id`: a do período de maior `start_date`."""
    rows = session.execute(
        select(Players.id, ProfessionPeriods.profession)
        .join(
            ProfessionPeriods,
            (ProfessionPeriods.simulation_id == Players.simulation_id)
            & (ProfessionPeriods.player_id == Players.id),
        )
        .where(Players.simulation_id == simulation_id)
        .ext(distinct_on(Players.id))
        .order_by(Players.id, ProfessionPeriods.start_date.desc())
    ).all()
    return {player_id: Profession(profession) for player_id, profession in rows}


class ProfessionRepository:
    @transactional
    def open(
        self,
        session: Session,
        simulation_id: int,
        professions: dict[int, Profession],
        start: datetime.date,
    ) -> None:
        """
        Abre a profissão de quem entra na partida (player_id -> profissão): o estado inicial
        e o primeiro período, desde `start`. Quem já tem estado e período os mantém.
        """
        if not professions:
            return
        states = insert(ProfessionStates).values(
            [
                {
                    "simulation_id": simulation_id,
                    "player_id": player_id,
                    "state": initial_state(profession).to_json(),
                }
                for player_id, profession in professions.items()
            ]
        )
        session.execute(
            states.on_conflict_do_nothing(index_elements=["simulation_id", "player_id"])
        )
        periods = insert(ProfessionPeriods).values(
            [
                {
                    "simulation_id": simulation_id,
                    "player_id": player_id,
                    "start_date": start,
                    "profession": profession.value,
                }
                for player_id, profession in professions.items()
            ]
        )
        session.execute(
            periods.on_conflict_do_nothing(
                index_elements=["simulation_id", "player_id", "start_date"]
            )
        )

    @transactional
    def current(self, session: Session, simulation_id: int) -> dict[int, Profession]:
        """A profissão atual de cada jogador da partida, por `player_id`: a do último período."""
        return current_professions(session, simulation_id)

    @transactional
    def current_by_user(
        self, session: Session, simulation_id: int
    ) -> dict[int, Profession]:
        """A profissão atual de cada conta da partida gravada, por `user_id`: a do último período."""
        rows = session.execute(
            select(Players.user_id, ProfessionPeriods.profession)
            .join(
                ProfessionPeriods,
                (ProfessionPeriods.simulation_id == Players.simulation_id)
                & (ProfessionPeriods.player_id == Players.id),
            )
            .where(Players.simulation_id == simulation_id)
            .ext(distinct_on(Players.user_id))
            .order_by(Players.user_id, ProfessionPeriods.start_date.desc())
        ).all()
        return {
            user_id: Profession(profession)
            for user_id, profession in rows
            if user_id is not None
        }

    @transactional
    def states(self, session: Session, simulation_id: int) -> dict[int, MechanicState]:
        """O estado de cada jogador da partida, no tipo da profissão atual dele."""
        rows = session.execute(
            select(Players.id, ProfessionStates.state)
            .join(
                ProfessionStates,
                (ProfessionStates.simulation_id == Players.simulation_id)
                & (ProfessionStates.player_id == Players.id),
            )
            .where(Players.simulation_id == simulation_id)
        ).all()
        professions = current_professions(session, simulation_id)
        return {
            player_id: state_from_json(professions[player_id], data)
            for player_id, data in rows
        }

    @transactional
    def save_state(
        self,
        session: Session,
        simulation_id: int,
        player_id: int,
        state: MechanicState,
    ) -> None:
        _upsert_state(session, simulation_id, player_id, state)

    @transactional
    def periods(
        self, session: Session, simulation_id: int
    ) -> dict[int, list[ProfessionPeriodDTO]]:
        """Os períodos de profissão de cada jogador, do mais antigo ao mais novo."""
        rows = session.execute(
            select(
                Players.id,
                ProfessionPeriods.profession,
                ProfessionPeriods.start_date,
            )
            .join(
                ProfessionPeriods,
                (ProfessionPeriods.simulation_id == Players.simulation_id)
                & (ProfessionPeriods.player_id == Players.id),
            )
            .where(Players.simulation_id == simulation_id)
            .order_by(Players.id, ProfessionPeriods.start_date)
        ).all()
        periods: dict[int, list[ProfessionPeriodDTO]] = {}
        for player_id, profession, start in rows:
            periods.setdefault(player_id, []).append(
                ProfessionPeriodDTO(profession=Profession(profession), start=start)
            )
        return periods

    @transactional
    def switch(
        self,
        session: Session,
        simulation_id: int,
        player_id: int,
        profession: Profession,
        day: datetime.date,
        state: MechanicState,
    ) -> None:
        """A troca no meio da partida, numa transação só: o período que abre em `day` e o estado inicial da nova profissão."""
        _upsert_period(session, simulation_id, player_id, profession, day)
        _upsert_state(session, simulation_id, player_id, state)
