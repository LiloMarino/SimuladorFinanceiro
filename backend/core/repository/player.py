import uuid
from datetime import UTC, date, datetime
from decimal import Decimal

from sqlalchemy import func, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from backend.core.decorators.transactional_method import transactional
from backend.core.dto.player import PlayerDTO
from backend.core.dto.user import UserDTO
from backend.core.enum import (
    PLAYER_KINDS_WITH_USER,
    CashflowEventType,
    PlayerKind,
)
from backend.core.models.models import EventCashflow, Players, Users
from backend.core.repository.user import user_dto

_KINDS_WITH_USER = tuple(kind.value for kind in PLAYER_KINDS_WITH_USER)


def player_ids(session: Session, simulation_id: int) -> dict[int, int]:
    """Os jogadores com usuário da partida (pessoa e bot): user_id -> player_id."""
    rows = session.execute(
        select(Players.user_id, Players.id).where(
            Players.simulation_id == simulation_id,
            Players.kind.in_(_KINDS_WITH_USER),
        )
    )
    return {user_id: player_id for user_id, player_id in rows if user_id is not None}


def add_account_player(
    session: Session, simulation_id: int, kind: PlayerKind, client_id: uuid.UUID
) -> Players:
    """O jogador de uma conta própria do motor, sem usuário: a gestora ou o Fundo Soberano. Nasce com capital inicial zero."""
    player = Players(
        simulation_id=simulation_id,
        kind=kind.value,
        client_id=client_id,
        starting_cash=Decimal(0),
    )
    session.add(player)
    session.flush()
    return player


class PlayerRepository:
    def __init__(self) -> None:
        # As cores por partida, lidas a cada ordem convertida para a tela; `create` é quem
        # grava a cor e descarta a partida depois de gravar, e cada troca substitui o dict inteiro
        self._colors: dict[int, dict[int, str]] = {}
        # O mesmo cache chaveado pelo id do jogador, que a partida em andamento consulta
        self._player_colors: dict[int, dict[int, str]] = {}

    def create(
        self,
        simulation_id: int,
        colors: dict[int, str],
        starting_cash: Decimal | dict[int, Decimal] = Decimal(0),
        teams: dict[int, int] | None = None,
        parties: dict[int, str] | None = None,
    ) -> dict[int, int]:
        """
        Abre o jogador de cada usuário na partida, com a cor (user_id -> cor) e o capital
        inicial (um valor para todos ou user_id -> valor), sem movimentar o caixa. Quem já
        tem linha troca de cor, equipe e partido e mantém o capital.
        `teams` (user_id -> equipe) só vem em partida em equipes; `parties` (user_id -> sigla)
        é o partido de quem joga de Comissionado. Devolve user_id -> player_id.
        """
        player_ids_by_user = self._create(
            simulation_id, colors, starting_cash, teams, parties
        )
        self._colors = {
            key: value for key, value in self._colors.items() if key != simulation_id
        }
        self._player_colors = {
            key: value
            for key, value in self._player_colors.items()
            if key != simulation_id
        }
        return player_ids_by_user

    @transactional
    def _create(
        self,
        session: Session,
        simulation_id: int,
        colors: dict[int, str],
        starting_cash: Decimal | dict[int, Decimal],
        teams: dict[int, int] | None,
        parties: dict[int, str] | None,
    ) -> dict[int, int]:
        if not colors:
            return {}
        teams = teams or {}
        parties = parties or {}
        accounts = {
            user_id: (client_id, is_bot)
            for user_id, client_id, is_bot in session.execute(
                select(Users.id, Users.client_id, Users.is_bot).where(
                    Users.id.in_(colors)
                )
            )
        }
        stmt = insert(Players).values(
            [
                {
                    "simulation_id": simulation_id,
                    "kind": (
                        PlayerKind.BOT if accounts[user_id][1] else PlayerKind.HUMAN
                    ).value,
                    "user_id": user_id,
                    # A conta do jogador no motor é a do usuário
                    "client_id": accounts[user_id][0],
                    "color": color,
                    "team": teams.get(user_id),
                    "party": parties.get(user_id),
                    "starting_cash": (
                        starting_cash
                        if isinstance(starting_cash, Decimal)
                        else starting_cash[user_id]
                    ),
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
                    "party": stmt.excluded.party,
                },
            )
        )
        ids = player_ids(session, simulation_id)
        return {user_id: ids[user_id] for user_id in colors}

    def open(
        self,
        simulation_id: int,
        colors: dict[int, str],
        event_date: date,
        starting_cash: Decimal,
        cash_by_user: dict[int, Decimal] | None = None,
        teams: dict[int, int] | None = None,
        parties: dict[int, str] | None = None,
    ) -> dict[int, int]:
        """
        Abre o jogador de cada usuário com o depósito inicial: o `starting_cash` da sala ou,
        onde `cash_by_user` traz o usuário, o dele (caixa zero não gera depósito). O capital
        inicial fica gravado no jogador. Devolve user_id -> player_id.
        """
        cash_by_user = cash_by_user or {}
        amounts = {
            user_id: cash_by_user.get(user_id, starting_cash) for user_id in colors
        }
        players = self.create(simulation_id, colors, amounts, teams, parties)
        self._deposit(simulation_id, event_date, players, amounts)
        return players

    @transactional
    def _deposit(
        self,
        session: Session,
        simulation_id: int,
        event_date: date,
        players: dict[int, int],
        amounts: dict[int, Decimal],
    ) -> None:
        now = datetime.now(UTC)
        session.add_all(
            EventCashflow(
                simulation_id=simulation_id,
                player_id=player_id,
                event_type=CashflowEventType.INITIAL_DEPOSIT.value,
                amount=amounts[user_id],
                event_date=event_date,
                created_at=now,
            )
            for user_id, player_id in players.items()
            if amounts[user_id] > 0
        )

    @transactional
    def starting_cash(
        self, session: Session, player_ids: list[int]
    ) -> dict[int, Decimal]:
        """O capital inicial de cada jogador: player_id -> valor."""
        rows = session.execute(
            select(Players.id, Players.starting_cash).where(Players.id.in_(player_ids))
        )
        return {player_id: Decimal(cash) for player_id, cash in rows}

    @transactional
    def ids(self, session: Session, simulation_id: int) -> dict[int, int]:
        """Os jogadores com usuário da partida: user_id -> player_id."""
        return player_ids(session, simulation_id)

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
            select(Players.simulation_id, Players.user_id, Players.color).where(
                Players.simulation_id.in_(simulation_ids),
                Players.user_id.is_not(None),
            )
        ).all()
        for simulation_id, user_id, color in rows:
            if user_id is not None and color is not None:
                loaded[simulation_id][user_id] = color
        return loaded

    @transactional
    def _load_colors(self, session: Session, simulation_id: int) -> dict[int, str]:
        rows = session.execute(
            select(Players.user_id, Players.color).where(
                Players.simulation_id == simulation_id,
                Players.user_id.is_not(None),
            )
        ).all()
        return {
            user_id: color
            for user_id, color in rows
            if user_id is not None and color is not None
        }

    def player_colors(self, simulation_id: int) -> dict[int, str]:
        """Cor de cada jogador da partida, por `player_id`."""
        colors = self._player_colors.get(simulation_id)
        if colors is None:
            colors = self._load_player_colors(simulation_id)
            self._player_colors = {**self._player_colors, simulation_id: colors}
        return dict(colors)

    @transactional
    def _load_player_colors(
        self, session: Session, simulation_id: int
    ) -> dict[int, str]:
        rows = session.execute(
            select(Players.id, Players.color).where(
                Players.simulation_id == simulation_id,
                Players.color.is_not(None),
            )
        ).all()
        return {player_id: color for player_id, color in rows if color is not None}

    @transactional
    def player_teams(self, session: Session, simulation_id: int) -> dict[int, int]:
        """Equipe de cada jogador da partida, por `player_id`; vazio fora do modo em equipes."""
        rows = session.execute(
            select(Players.id, Players.team).where(
                Players.simulation_id == simulation_id,
                Players.team.is_not(None),
            )
        ).all()
        return {player_id: team for player_id, team in rows if team is not None}

    @transactional
    def player_parties(self, session: Session, simulation_id: int) -> dict[int, str]:
        """Sigla do partido de cada Comissionado da partida, por `player_id`."""
        rows = session.execute(
            select(Players.id, Players.party).where(
                Players.simulation_id == simulation_id,
                Players.party.is_not(None),
            )
        ).all()
        return {player_id: party for player_id, party in rows if party is not None}

    @transactional
    def teams(self, session: Session, simulation_id: int) -> dict[int, int]:
        """Equipe de cada participante da partida, por `user_id`; vazio fora do modo em equipes."""
        rows = session.execute(
            select(Players.user_id, Players.team).where(
                Players.simulation_id == simulation_id,
                Players.team.is_not(None),
            )
        ).all()
        return {
            user_id: team
            for user_id, team in rows
            if user_id is not None and team is not None
        }

    @transactional
    def parties(self, session: Session, simulation_id: int) -> dict[int, str]:
        """Sigla do partido de cada Comissionado da partida, por `user_id`."""
        rows = session.execute(
            select(Players.user_id, Players.party).where(
                Players.simulation_id == simulation_id,
                Players.party.is_not(None),
            )
        ).all()
        return {
            user_id: party
            for user_id, party in rows
            if user_id is not None and party is not None
        }

    @transactional
    def founding_ban_lifted_on(
        self, session: Session, simulation_id: int, player_id: int
    ) -> date | None:
        """O dia em que a quarentena de fundar gestora foi encerrada à mão; nulo quando nunca foi."""
        return session.execute(
            select(Players.founding_ban_lifted_on).where(
                Players.simulation_id == simulation_id,
                Players.id == player_id,
            )
        ).scalar_one_or_none()

    @transactional
    def lift_founding_ban(
        self, session: Session, simulation_id: int, player_id: int, day: date
    ) -> None:
        """Encerra a quarentena de `player_id` em `day`: os afastamentos até esse dia deixam de bloquear."""
        session.execute(
            update(Players)
            .where(
                Players.simulation_id == simulation_id,
                Players.id == player_id,
            )
            .values(founding_ban_lifted_on=day)
        )

    @transactional
    def forced_layoffs(
        self, session: Session, simulation_id: int
    ) -> dict[int, tuple[date, ...]]:
        """Os dias de demissão forçada de cada jogador da partida (player_id -> dias em ordem); quem não tem fica de fora."""
        rows = session.execute(
            select(Players.id, Players.forced_layoff_days)
            .where(
                Players.simulation_id == simulation_id,
                func.cardinality(Players.forced_layoff_days) > 0,
            )
            .order_by(Players.id)
        ).all()
        return {player_id: tuple(sorted(days)) for player_id, days in rows}

    @transactional
    def add_forced_layoff(
        self, session: Session, simulation_id: int, player_id: int, day: date
    ) -> None:
        """Registra a demissão forçada de `player_id` em `day`."""
        session.execute(
            update(Players)
            .where(
                Players.simulation_id == simulation_id,
                Players.id == player_id,
            )
            .values(
                forced_layoff_days=func.array_append(Players.forced_layoff_days, day)
            )
        )

    @transactional
    def participants(self, session: Session, simulation_id: int) -> list[PlayerDTO]:
        """Os jogadores da partida com pessoa ou bot, pelo id de `players`."""
        rows = session.execute(
            select(Players.id, Users)
            .join(Users, Users.id == Players.user_id)
            .where(Players.simulation_id == simulation_id)
            .order_by(Users.id)
        ).all()
        return [
            PlayerDTO(
                id=player_id,
                user_id=user.id,
                client_id=user.client_id,
                nickname=user.nickname,
                is_bot=user.is_bot,
            )
            for player_id, user in rows
        ]

    @transactional
    def users(self, session: Session, simulation_id: int) -> list[UserDTO]:
        """As contas que jogam a partida, pelo id do usuário: a leitura da partida gravada."""
        users = (
            session.execute(
                select(Users)
                .join(Players, Players.user_id == Users.id)
                .where(Players.simulation_id == simulation_id)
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
            select(Players.simulation_id, Users)
            .join(Users, Users.id == Players.user_id)
            .where(
                Players.simulation_id.in_(simulation_ids),
                Players.kind == PlayerKind.BOT.value,
            )
            .order_by(Players.simulation_id, Users.id)
        ).all()
        return [(simulation_id, user_dto(user)) for simulation_id, user in rows]
