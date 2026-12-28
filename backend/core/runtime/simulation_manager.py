from __future__ import annotations

from collections.abc import Generator
from contextlib import contextmanager
from threading import Lock
from typing import TYPE_CHECKING, ClassVar
from uuid import UUID

from backend.core.dto.player import PlayerDTO
from backend.core.exceptions import NoActiveSimulationError
from backend.core.exceptions.http_exceptions import ConflictError, NotFoundError

if TYPE_CHECKING:
    from backend.features.simulation.simulation import Simulation


class SimulationManager:
    """
    Gerenciador singleton do lifecycle da simulação ativa.

    Responsável por:
    - Registrar e manter referência à simulação em execução
    - Fornecer acesso thread-safe à simulação e ao simulation_id

    O backtest roda no mesmo motor, e por isso é a simulação registrada; para a sala
    ele não é partida: `has_active_simulation` responde só pela partida de jogadores,
    e `has_running_simulation` pelo motor ocupado, com partida ou backtest.

    A rodada de muitos futuros reserva o motor do início ao fim: entre um futuro e o
    seguinte nenhuma partida ou backtest começa, e `engine_busy` junta a reserva ao
    motor ocupado.
    """

    _lock = Lock()
    _active_simulation: Simulation | None = None
    _simulation_id: int | None = None
    _backtest = False
    _reserved = False
    _starting = False
    # user_id -> player_id das pessoas da partida em `_simulation_id`
    _players: ClassVar[dict[int, int]] = {}
    # client_id do bot -> jogador dele: o bot não tem usuário
    _bots: ClassVar[dict[UUID, PlayerDTO]] = {}
    # client_id da gestora -> player_id: o jogador dela não tem usuário
    _fund_players: ClassVar[dict[UUID, int]] = {}
    # client_id da gestora -> nome dela, que o livro de ofertas mostra como dono da ordem
    _fund_names: ClassVar[dict[UUID, str]] = {}

    @classmethod
    def register_simulation(cls, sim: Simulation, *, backtest: bool = False) -> None:
        with cls._lock:
            if cls._simulation_id != sim.settings.id:
                cls._players = {}
                cls._bots = {}
                cls._fund_players = {}
                cls._fund_names = {}
            cls._active_simulation = sim
            cls._simulation_id = sim.settings.id
            cls._backtest = backtest

    @classmethod
    def get_active_simulation(cls) -> Simulation:
        sim = cls._active_simulation
        if not sim:
            raise NoActiveSimulationError()
        return sim

    @classmethod
    def has_active_simulation(cls) -> bool:
        """Há uma partida de jogadores em andamento."""
        return cls._active_simulation is not None and not cls._backtest

    @classmethod
    def has_backtest(cls) -> bool:
        return cls._active_simulation is not None and cls._backtest

    @classmethod
    def has_running_simulation(cls) -> bool:
        """O motor está ocupado, com partida ou com backtest."""
        return cls._active_simulation is not None

    @classmethod
    def engine_busy(cls) -> bool:
        """O motor tem partida ou backtest, ou está reservado pela rodada de muitos futuros."""
        return cls._active_simulation is not None or cls._reserved

    @classmethod
    @contextmanager
    def starting(cls) -> Generator[None]:
        """
        O começo de uma partida ou de um backtest, da conferência ao loop rodando: um por
        vez e só com o motor livre. O começo que falha no meio devolve o motor livre.
        """
        with cls._lock:
            if cls._starting or cls.engine_busy():
                raise ConflictError(
                    "Já há uma partida, um backtest ou uma rodada de futuros em andamento: espere ela acabar."
                )
            cls._starting = True
        try:
            yield
        except Exception:
            cls.clear_simulation()
            raise
        finally:
            cls._starting = False

    @classmethod
    def is_engine_reserved(cls) -> bool:
        """A rodada de muitos futuros tem o motor, mesmo entre um futuro e o seguinte."""
        return cls._reserved

    @classmethod
    def reserve_engine(cls) -> bool:
        """Reserva o motor para a rodada; falso se ele já está ocupado ou reservado."""
        with cls._lock:
            if cls._starting or cls.engine_busy():
                return False
            cls._reserved = True
            return True

    @classmethod
    def release_engine(cls) -> None:
        with cls._lock:
            cls._reserved = False

    @classmethod
    def find_active_simulation_id(cls) -> int | None:
        """O id da partida ativa, ou None sem partida: o caminho quente das leituras."""
        return cls._simulation_id

    @classmethod
    def get_active_simulation_id(cls) -> int:
        with cls._lock:
            if cls._simulation_id is None:
                raise NoActiveSimulationError()
            return cls._simulation_id

    @classmethod
    def get_player_id(cls, user_id: int) -> int:
        """O jogador da pessoa na partida ativa."""
        player_id = cls._players.get(user_id)
        if player_id is None:
            raise NotFoundError(f"Jogador não encontrado para user_id={user_id}")
        return player_id

    @classmethod
    def find_player_id(cls, user_id: int) -> int | None:
        """O jogador da pessoa na partida ativa, ou None quando ela não joga nela."""
        return cls._players.get(user_id)

    @classmethod
    def find_bot(cls, client_id: UUID) -> PlayerDTO | None:
        """O jogador do bot dono do `client_id`, ou None quando ele não é de bot."""
        return cls._bots.get(client_id)

    @classmethod
    def add_players(cls, players: dict[int, int]) -> None:
        """Soma pessoas abertas com a partida em andamento (user_id -> player_id)."""
        with cls._lock:
            cls._players = {**cls._players, **players}

    @classmethod
    def find_fund_player(cls, client_id: UUID) -> int | None:
        """O jogador da gestora dona do `client_id`, ou None quando ele não é de gestora."""
        return cls._fund_players.get(client_id)

    @classmethod
    def find_fund_client(cls, player_id: int) -> UUID | None:
        """A conta da gestora dona do jogador, ou None quando o jogador não é de gestora."""
        for client_id, fund_player in cls._fund_players.items():
            if fund_player == player_id:
                return client_id
        return None

    @classmethod
    def add_fund_players(cls, players: dict[UUID, int]) -> None:
        """Soma os jogadores de gestora da partida em andamento (client_id -> player_id)."""
        with cls._lock:
            cls._fund_players = {**cls._fund_players, **players}

    @classmethod
    def find_fund_name(cls, client_id: UUID) -> str | None:
        """O nome da gestora dona do `client_id`, ou None quando ele não é de gestora."""
        return cls._fund_names.get(client_id)

    @classmethod
    def add_fund_names(cls, names: dict[UUID, str]) -> None:
        """Soma os nomes das gestoras da partida em andamento (client_id -> nome)."""
        with cls._lock:
            cls._fund_names = {**cls._fund_names, **names}

    @classmethod
    def set_simulation_id(
        cls,
        simulation_id: int,
        players: dict[int, int] | None = None,
        bots: dict[UUID, PlayerDTO] | None = None,
    ) -> None:
        """Fixa a partida ativa com as pessoas (user_id -> player_id) e os bots dela; o mapa de outra partida não sobrevive."""
        with cls._lock:
            cls._simulation_id = simulation_id
            cls._players = dict(players or {})
            cls._bots = dict(bots or {})
            cls._fund_players = {}
            cls._fund_names = {}

    @classmethod
    def clear_simulation(cls) -> None:
        with cls._lock:
            cls._active_simulation = None
            cls._simulation_id = None
            cls._players = {}
            cls._bots = {}
            cls._fund_players = {}
            cls._fund_names = {}
            cls._backtest = False
