from datetime import date

from sqlalchemy import func, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from backend.core.decorators.transactional_method import transactional
from backend.core.dto.user import UserDTO
from backend.core.enum import Profession
from backend.core.models.models import SimulationPlayers, Users
from backend.core.repository.user import user_dto


class SimulationPlayerRepository:
    def __init__(self) -> None:
        # As cores por partida, lidas a cada ordem convertida para a tela; o `save` é quem
        # grava a cor e descarta a partida depois de gravar, e cada troca substitui o dict inteiro
        self._colors: dict[int, dict[int, str]] = {}

    def save(
        self,
        simulation_id: int,
        colors: dict[int, str],
        teams: dict[int, int] | None = None,
        professions: dict[int, Profession] | None = None,
        parties: dict[int, str] | None = None,
    ) -> None:
        """
        Grava a cor de cada jogador na partida; quem já tem linha troca de cor.
        `teams` (user_id -> equipe) só vem em partida em equipes e grava junto com a cor;
        `professions` (user_id -> profissão) só vem no viver de renda com profissões;
        `parties` (user_id -> sigla) é o partido de quem joga de Comissionado.
        """
        self._save(simulation_id, colors, teams, professions, parties)
        self._colors = {
            key: value for key, value in self._colors.items() if key != simulation_id
        }

    @transactional
    def _save(
        self,
        session: Session,
        simulation_id: int,
        colors: dict[int, str],
        teams: dict[int, int] | None = None,
        professions: dict[int, Profession] | None = None,
        parties: dict[int, str] | None = None,
    ) -> None:
        if not colors:
            return
        teams = teams or {}
        professions = professions or {}
        parties = parties or {}
        stmt = insert(SimulationPlayers).values(
            [
                {
                    "simulation_id": simulation_id,
                    "user_id": user_id,
                    "color": color,
                    "team": teams.get(user_id),
                    "profession": (
                        professions[user_id].value if user_id in professions else None
                    ),
                    "party": parties.get(user_id),
                }
                for user_id, color in colors.items()
            ]
        )
        session.execute(
            stmt.on_conflict_do_update(
                index_elements=["simulation_id", "user_id"],
                set_={
                    "color": stmt.excluded.color,
                    "team": stmt.excluded.team,
                    "profession": stmt.excluded.profession,
                    "party": stmt.excluded.party,
                },
            )
        )

    def colors(self, simulation_id: int) -> dict[int, str]:
        """Cor de cada participante da partida, por `user_id`."""
        colors = self._colors.get(simulation_id)
        if colors is None:
            colors = self._load_colors(simulation_id)
            self._colors = {**self._colors, simulation_id: colors}
        return dict(colors)

    def colors_by_simulation(
        self, simulation_ids: list[int]
    ) -> dict[int, dict[int, str]]:
        """Cor de cada participante, por `user_id`, de cada partida pedida: uma consulta só para as que não estão no cache."""
        missing = [
            simulation_id
            for simulation_id in dict.fromkeys(simulation_ids)
            if simulation_id not in self._colors
        ]
        if missing:
            self._colors = {**self._colors, **self._load_colors_of(missing)}
        return {
            simulation_id: dict(self._colors[simulation_id])
            for simulation_id in simulation_ids
        }

    @transactional
    def _load_colors_of(
        self, session: Session, simulation_ids: list[int]
    ) -> dict[int, dict[int, str]]:
        loaded: dict[int, dict[int, str]] = {
            simulation_id: {} for simulation_id in simulation_ids
        }
        rows = session.execute(
            select(
                SimulationPlayers.simulation_id,
                SimulationPlayers.user_id,
                SimulationPlayers.color,
            ).where(SimulationPlayers.simulation_id.in_(simulation_ids))
        ).all()
        for simulation_id, user_id, color in rows:
            loaded[simulation_id][user_id] = color
        return loaded

    @transactional
    def _load_colors(self, session: Session, simulation_id: int) -> dict[int, str]:
        rows = session.execute(
            select(SimulationPlayers.user_id, SimulationPlayers.color).where(
                SimulationPlayers.simulation_id == simulation_id
            )
        ).all()
        return {user_id: color for user_id, color in rows}

    @transactional
    def teams(self, session: Session, simulation_id: int) -> dict[int, int]:
        """Equipe de cada participante da partida, por `user_id`; vazio fora do modo em equipes."""
        rows = session.execute(
            select(SimulationPlayers.user_id, SimulationPlayers.team).where(
                SimulationPlayers.simulation_id == simulation_id,
                SimulationPlayers.team.is_not(None),
            )
        ).all()
        return {user_id: team for user_id, team in rows if team is not None}

    @transactional
    def professions(
        self, session: Session, simulation_id: int
    ) -> dict[int, Profession]:
        """Profissão de cada participante da partida, por `user_id`; vazio fora do modo de profissões."""
        rows = session.execute(
            select(SimulationPlayers.user_id, SimulationPlayers.profession).where(
                SimulationPlayers.simulation_id == simulation_id,
                SimulationPlayers.profession.is_not(None),
            )
        ).all()
        return {
            user_id: Profession(profession)
            for user_id, profession in rows
            if profession is not None
        }

    @transactional
    def parties(self, session: Session, simulation_id: int) -> dict[int, str]:
        """Sigla do partido de cada Comissionado da partida, por `user_id`."""
        rows = session.execute(
            select(SimulationPlayers.user_id, SimulationPlayers.party).where(
                SimulationPlayers.simulation_id == simulation_id,
                SimulationPlayers.party.is_not(None),
            )
        ).all()
        return {user_id: party for user_id, party in rows if party is not None}

    @transactional
    def founding_ban_lifted_on(
        self, session: Session, simulation_id: int, user_id: int
    ) -> date | None:
        """O dia em que a quarentena de fundar gestora foi encerrada à mão; nulo quando nunca foi."""
        return session.execute(
            select(SimulationPlayers.founding_ban_lifted_on).where(
                SimulationPlayers.simulation_id == simulation_id,
                SimulationPlayers.user_id == user_id,
            )
        ).scalar_one_or_none()

    @transactional
    def lift_founding_ban(
        self, session: Session, simulation_id: int, user_id: int, day: date
    ) -> None:
        """Encerra a quarentena de `user_id` em `day`: os afastamentos até esse dia deixam de bloquear."""
        session.execute(
            update(SimulationPlayers)
            .where(
                SimulationPlayers.simulation_id == simulation_id,
                SimulationPlayers.user_id == user_id,
            )
            .values(founding_ban_lifted_on=day)
        )

    @transactional
    def forced_layoffs(
        self, session: Session, simulation_id: int
    ) -> dict[int, tuple[date, ...]]:
        """Os dias de demissão forçada de cada jogador da partida (user_id -> dias em ordem); quem não tem fica de fora."""
        rows = session.execute(
            select(SimulationPlayers.user_id, SimulationPlayers.forced_layoff_days)
            .where(
                SimulationPlayers.simulation_id == simulation_id,
                func.cardinality(SimulationPlayers.forced_layoff_days) > 0,
            )
            .order_by(SimulationPlayers.user_id)
        ).all()
        return {user_id: tuple(sorted(days)) for user_id, days in rows}

    @transactional
    def add_forced_layoff(
        self, session: Session, simulation_id: int, user_id: int, day: date
    ) -> None:
        """Registra a demissão forçada de `user_id` em `day`."""
        session.execute(
            update(SimulationPlayers)
            .where(
                SimulationPlayers.simulation_id == simulation_id,
                SimulationPlayers.user_id == user_id,
            )
            .values(
                forced_layoff_days=func.array_append(
                    SimulationPlayers.forced_layoff_days, day
                )
            )
        )

    @transactional
    def participants(self, session: Session, simulation_id: int) -> list[UserDTO]:
        users = (
            session.execute(
                select(Users)
                .join(SimulationPlayers, SimulationPlayers.user_id == Users.id)
                .where(SimulationPlayers.simulation_id == simulation_id)
                .order_by(Users.id)
            )
            .scalars()
            .all()
        )
        return [user_dto(user) for user in users]

    @transactional
    def bots(
        self, session: Session, simulation_ids: list[int]
    ) -> list[tuple[int, UserDTO]]:
        """Os bots das partidas, como (simulation_id, usuário)."""
        rows = session.execute(
            select(SimulationPlayers.simulation_id, Users)
            .join(Users, Users.id == SimulationPlayers.user_id)
            .where(
                SimulationPlayers.simulation_id.in_(simulation_ids),
                Users.is_bot.is_(True),
            )
            .order_by(SimulationPlayers.simulation_id, Users.id)
        ).all()
        return [(simulation_id, user_dto(user)) for simulation_id, user in rows]
