from collections.abc import Sequence
from datetime import date
from decimal import Decimal
from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from backend.core.decorators.transactional_method import transactional
from backend.core.dto.player import BotSeatDTO, PlayerDTO
from backend.core.enum import (
    CashflowEventType,
    PlayerKind,
)
from backend.core.models.models import EventCashflow, Players, Users
from backend.core.repository.player_nickname import HAS_NICKNAME, PLAYER_NICKNAME


def player_ids(session: Session, simulation_id: int) -> dict[int, int]:
    """As pessoas da partida: user_id -> player_id."""
    rows = session.execute(
        select(Players.user_id, Players.id).where(
            Players.simulation_id == simulation_id,
            Players.kind == PlayerKind.HUMAN.value,
        )
    )
    return {user_id: player_id for user_id, player_id in rows if user_id is not None}


def player_dto(
    player_id: int,
    user_id: int | None,
    client_id: UUID,
    nickname: str,
    kind: str,
) -> PlayerDTO:
    return PlayerDTO(
        id=player_id,
        user_id=user_id,
        client_id=client_id,
        nickname=nickname,
        kind=PlayerKind(kind),
    )


def add_account_player(
    session: Session, simulation_id: int, kind: PlayerKind, client_id: UUID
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
        # As cores por partida (client_id -> cor), lidas a cada ordem convertida para a tela;
        # `create` é quem grava a cor e descarta a partida depois de gravar, e cada troca
        # substitui o dict inteiro
        self._colors: dict[int, dict[UUID, str]] = {}
        # O mesmo cache chaveado pelo id do jogador, que a partida em andamento consulta
        self._player_colors: dict[int, dict[int, str]] = {}

    def create(
        self,
        simulation_id: int,
        colors: dict[int, str],
        starting_cash: Decimal | dict[int, Decimal] = Decimal(0),
        teams: dict[int, int] | None = None,
        parties: dict[int, str] | None = None,
        bots: Sequence[BotSeatDTO] = (),
    ) -> dict[int, int]:
        """
        Abre o jogador de cada pessoa na partida, com a cor (user_id -> cor) e o capital
        inicial (um valor para todas ou user_id -> valor), sem movimentar o caixa, e o de
        cada bot de `bots`, que já traz a cor e o capital. Quem já tem linha troca de cor,
        equipe e partido e mantém o capital.
        `teams` (user_id -> equipe) só vem em partida em equipes; `parties` (user_id -> sigla)
        é o partido de quem joga de Comissionado. Devolve user_id -> player_id das pessoas.
        """
        player_ids_by_user = self._create(
            simulation_id, colors, starting_cash, teams, parties, bots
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
        bots: Sequence[BotSeatDTO],
    ) -> dict[int, int]:
        teams = teams or {}
        parties = parties or {}
        ids: dict[int, int] = {}
        if colors:
            accounts = {
                user_id: client_id
                for user_id, client_id in session.execute(
                    select(Users.id, Users.client_id).where(Users.id.in_(colors))
                )
            }
            stmt = insert(Players).values(
                [
                    {
                        "simulation_id": simulation_id,
                        "kind": PlayerKind.HUMAN.value,
                        "user_id": user_id,
                        # A conta do jogador no motor é a do usuário
                        "client_id": accounts[user_id],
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
        if bots:
            session.add_all(
                Players(
                    simulation_id=simulation_id,
                    kind=PlayerKind.BOT.value,
                    nickname=bot.nickname,
                    client_id=bot.client_id,
                    color=bot.color,
                    team=bot.team,
                    starting_cash=bot.starting_cash,
                )
                for bot in bots
            )
            session.flush()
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
        bots: Sequence[BotSeatDTO] = (),
    ) -> dict[int, int]:
        """
        Abre o jogador de cada pessoa com o depósito inicial: o `starting_cash` da sala ou,
        onde `cash_by_user` traz o usuário, o dele (caixa zero não gera depósito); o de cada
        bot entra com o capital da vaga. O capital inicial fica gravado no jogador.
        Devolve user_id -> player_id das pessoas.
        """
        cash_by_user = cash_by_user or {}
        amounts = {
            user_id: cash_by_user.get(user_id, starting_cash) for user_id in colors
        }
        players = self.create(simulation_id, colors, amounts, teams, parties, bots)
        deposits = {players[user_id]: amount for user_id, amount in amounts.items()}
        if bots:
            by_client = self.bot_player_ids(simulation_id)
            deposits |= {by_client[bot.client_id]: bot.starting_cash for bot in bots}
        self._deposit(simulation_id, event_date, deposits)
        return players

    @transactional
    def bot_player_ids(self, session: Session, simulation_id: int) -> dict[UUID, int]:
        """Os bots da partida: client_id -> player_id."""
        rows = session.execute(
            select(Players.client_id, Players.id).where(
                Players.simulation_id == simulation_id,
                Players.kind == PlayerKind.BOT.value,
            )
        )
        return {client_id: player_id for client_id, player_id in rows}

    @transactional
    def _deposit(
        self,
        session: Session,
        simulation_id: int,
        event_date: date,
        amounts: dict[int, Decimal],
    ) -> None:
        """O depósito inicial de cada jogador (player_id -> valor)."""
        session.add_all(
            EventCashflow(
                simulation_id=simulation_id,
                player_id=player_id,
                event_type=CashflowEventType.INITIAL_DEPOSIT.value,
                amount=amount,
                event_date=event_date,
            )
            for player_id, amount in amounts.items()
            if amount > 0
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

    def forget_simulation(self, simulation_id: int) -> None:
        """Descarta as cores da partida apagada, por `client_id` e por `player_id`."""
        self._colors = {
            key: value for key, value in self._colors.items() if key != simulation_id
        }
        self._player_colors = {
            key: value
            for key, value in self._player_colors.items()
            if key != simulation_id
        }

    def forget_colors(self) -> None:
        """Descarta as cores lidas: a conta de um jogador mudou de dono e a chave delas é a conta."""
        self._colors = {}

    def colors(self, simulation_id: int) -> dict[UUID, str]:
        """Cor de cada participante da partida (pessoa e bot), por `client_id`."""
        colors = self._colors.get(simulation_id)
        if colors is None:
            colors = self._load_colors(simulation_id)
            self._colors = {**self._colors, simulation_id: colors}
        return dict(colors)

    def colors_by_simulation(
        self, simulation_ids: list[int]
    ) -> dict[int, dict[UUID, str]]:
        """Cor de cada participante, por `client_id`, de cada partida pedida: uma consulta só para as que não estão no cache."""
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
    ) -> dict[int, dict[UUID, str]]:
        loaded: dict[int, dict[UUID, str]] = {
            simulation_id: {} for simulation_id in simulation_ids
        }
        rows = session.execute(
            select(Players.simulation_id, Players.client_id, Players.color).where(
                Players.simulation_id.in_(simulation_ids),
                Players.color.is_not(None),
            )
        ).all()
        for simulation_id, client_id, color in rows:
            if color is not None:
                loaded[simulation_id][client_id] = color
        return loaded

    @transactional
    def _load_colors(self, session: Session, simulation_id: int) -> dict[UUID, str]:
        rows = session.execute(
            select(Players.client_id, Players.color).where(
                Players.simulation_id == simulation_id,
                Players.color.is_not(None),
            )
        ).all()
        return {client_id: color for client_id, color in rows if color is not None}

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
    def teams(self, session: Session, simulation_id: int) -> dict[UUID, int]:
        """Equipe de cada participante da partida, por `client_id`; vazio fora do modo em equipes."""
        rows = session.execute(
            select(Players.client_id, Players.team).where(
                Players.simulation_id == simulation_id,
                Players.team.is_not(None),
            )
        ).all()
        return {client_id: team for client_id, team in rows if team is not None}

    @transactional
    def parties(self, session: Session, simulation_id: int) -> dict[UUID, str]:
        """Sigla do partido de cada Comissionado da partida, por `client_id`."""
        rows = session.execute(
            select(Players.client_id, Players.party).where(
                Players.simulation_id == simulation_id,
                Players.party.is_not(None),
            )
        ).all()
        return {client_id: party for client_id, party in rows if party is not None}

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
        """Os jogadores da partida que são pessoa ou bot, pelo id de `players`."""
        rows = session.execute(
            select(
                Players.id,
                Players.user_id,
                Players.client_id,
                PLAYER_NICKNAME,
                Players.kind,
            )
            .outerjoin(Users, Users.id == Players.user_id)
            .where(HAS_NICKNAME, Players.simulation_id == simulation_id)
            .order_by(Players.id)
        ).all()
        return [player_dto(*row) for row in rows]

    @transactional
    def bots(
        self, session: Session, simulation_ids: list[int]
    ) -> list[tuple[int, PlayerDTO]]:
        """Os jogadores bot das partidas, como (simulation_id, jogador)."""
        rows = session.execute(
            select(
                Players.simulation_id,
                Players.id,
                Players.user_id,
                Players.client_id,
                PLAYER_NICKNAME,
                Players.kind,
            )
            .outerjoin(Users, Users.id == Players.user_id)
            .where(
                Players.simulation_id.in_(simulation_ids),
                Players.kind == PlayerKind.BOT.value,
            )
            .order_by(Players.simulation_id, Players.id)
        ).all()
        return [(row[0], player_dto(*row[1:])) for row in rows]
