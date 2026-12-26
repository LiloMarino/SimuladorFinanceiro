import logging
import random
from collections import Counter
from dataclasses import dataclass, replace
from itertools import count
from threading import Lock
from typing import ClassVar
from uuid import UUID, uuid4

from backend.config import toml as app_toml
from backend.core import repository
from backend.core.dto.base import NAME_MAX_LENGTH
from backend.core.dto.bot import RoomBotDTO
from backend.core.dto.player import PlayerDTO, RoomPlayerDTO
from backend.core.dto.presence import (
    PlayerPresenceEventDTO,
    PlayerRemovedEventDTO,
    RoleEventDTO,
)
from backend.core.dto.strategy import StrategyParamValue
from backend.core.dto.user import UserDTO
from backend.core.enum import (
    Permission,
    PlayerActivity,
    PlayerGrouping,
    PlayerKind,
    Profession,
    Role,
)
from backend.core.exceptions import NoActiveSimulationError
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    ForbiddenError,
    LockedError,
    NotFoundError,
    UnprocessableEntityError,
)
from backend.core.permissions import ROLE_PERMISSIONS
from backend.core.player_colors import MAX_PLAYERS, PLAYER_COLORS, first_free_color
from backend.core.professions import (
    available_bot_professions,
    available_professions,
    is_party_bound,
)
from backend.core.repository.settings import DEFAULT_COVER_WITH_TREASURY
from backend.core.runtime.realtime import notify
from backend.core.runtime.settings_manager import SettingsManager
from backend.core.runtime.simulation_manager import SimulationManager
from backend.core.teams import MIN_TEAMS, TEAM_COUNT, is_valid_team
from backend.core.utils.lazy_dict import LazyDict

logger = logging.getLogger(__name__)

ROOM_FULL = (
    f"A sala está cheia: {MAX_PLAYERS} de {MAX_PLAYERS} jogadores. "
    "Peça pro host liberar uma vaga ou crie sua própria sala."
)
ROOM_RESERVED = (
    "As {n} vagas que restam são de quem jogou a partida selecionada e está offline. "
    "Peça pro host escolher outra partida ou espere essas pessoas voltarem."
)
BOT_NAME_TAKEN = "Já tem um jogador com esse nome na sala. Sorteie outro ou mude."


@dataclass(frozen=True)
class BotConfig:
    """A estratégia do bot, com os parâmetros já completos pelo catálogo."""

    strategy_key: str
    strategy_name: str
    params: dict[str, StrategyParamValue]
    # Bot da partida salva selecionada
    locked: bool = False
    # A profissão escolhida para o bot; nula é sorteada entre as que a sala permite
    profession: Profession | None = None


@dataclass(frozen=True)
class ParkedBot:
    """Bot de partida nova guardado enquanto uma partida salva está selecionada."""

    player: RoomPlayerDTO
    config: BotConfig
    color: str
    team: int | None
    profession: Profession


def _rekey[V](table: dict[UUID, V], previous: UUID, client_id: UUID) -> None:
    """A entrada de `previous` passa para a chave `client_id`."""
    if previous in table:
        table[client_id] = table.pop(previous)


class UserManager:
    """
    Gerenciador singleton de usuários e presença de players.

    Responsável por:
    - Controlar players ativos (autenticados e conectados) na simulação
    - Manter cache lazy de usuários por client_id para acesso rápido
    - Gerenciar lifecycle de conexão (register, unregister, auth, logout)
    - Emitir eventos de entrada/saída de players
    - Sincronizar estado com a simulação ativa
    - Dar a cada player da sala uma cor exclusiva da paleta
    - Guardar a equipe de cada player quando a sala joga em equipes
    - Guardar a profissão de cada player quando a sala joga com profissões
    - Guardar o que cada player está fazendo, aba por aba, e avisar a sala quando muda
    - Manter os bots da sala: jogadores sem conta, que moram só na memória, em
      `_active_players` como os demais, e viram jogador da partida na largada
    - Guardar o papel de cada conta: host, promovido ou jogador

    Cada vaga da sala tem por chave o `client_id` do jogador, pessoa ou bot.
    """

    # 🔹 Apenas players autenticados (presença)
    _active_players: ClassVar[dict[UUID, RoomPlayerDTO]] = {}

    # 🔹 Quem o host promoveu (id da conta -> papel). A chave é a conta: a promoção passa por
    # reconexão e troca de navegador e vale até o servidor fechar
    _roles: ClassVar[dict[int, Role]] = {}

    # 🔹 Cor de cada player da sala (client_id -> chave da paleta); a sala não repete cor
    _colors: ClassVar[dict[UUID, str]] = {}

    # 🔹 Cores guardadas da partida salva selecionada, inclusive de quem está ausente:
    # quem participou fica travado nelas e ninguém mais toma essas cores
    _saved_colors: ClassVar[dict[UUID, str]] = {}

    # 🔹 Equipe de cada player da sala (client_id -> 1..10); só existe no modo em equipes e
    # sobrevive à desconexão, para quem recarrega a página voltar para a mesma equipe
    _teams: ClassVar[dict[UUID, int]] = {}

    # 🔹 Equipes guardadas da partida salva selecionada: quem já jogou fica travado nelas
    _saved_teams: ClassVar[dict[UUID, int]] = {}

    # 🔹 Profissão de cada player da sala (client_id -> profissão); quem não escolheu é CLT e o
    # bot recebe uma sorteada ao entrar. Só vale na sala com profissões, mas fica guardada
    _professions: ClassVar[dict[UUID, Profession]] = {}

    # 🔹 Profissões guardadas da partida salva selecionada: quem já jogou fica travado nelas
    _saved_professions: ClassVar[dict[UUID, Profession]] = {}

    # 🔹 Partido (sigla) que cada Comissionado da sala escolheu; só vale para a profissão presa a partido
    _parties: ClassVar[dict[UUID, str]] = {}

    # 🔹 Partidos guardados da partida salva selecionada: quem já jogou fica travado neles
    _saved_parties: ClassVar[dict[UUID, str]] = {}

    # 🔹 O que cada aba aberta do player está fazendo (client_id -> sid -> (ordem do aviso, atividade));
    # só memória. O selo da sala é o da aba mais relevante: aba à vista ganha de ausente, e entre
    # as à vista vale o aviso mais recente
    _activities: ClassVar[dict[UUID, dict[str, tuple[int, PlayerActivity | None]]]] = {}
    _activity_order = count()

    # 🔹 Os bots da sala (client_id -> estratégia); o jogador do bot está em `_active_players`
    _bots: ClassVar[dict[UUID, BotConfig]] = {}

    # 🔹 Bots de partida nova guardados enquanto há partida salva selecionada; voltam
    # à sala quando a seleção sai
    _parked_bots: ClassVar[dict[UUID, ParkedBot]] = {}

    # 🔹 Cache lazy client_id -> UserDTO (independente de presença)
    _client_user_cache: LazyDict[UUID, UserDTO | None] = LazyDict(
        loader=repository.user.get_by_client_id
    )

    _lock = Lock()

    # =========================
    # Conexão
    # =========================

    @classmethod
    def unregister(cls, client_id: UUID):
        with cls._lock:
            player = cls._active_players.pop(client_id, None)
            color = cls._colors.pop(client_id, None) if player else None
            cls._activities.pop(client_id, None)

        if player and color:
            cls._emit_player_exit(player, color)

    # =========================
    # Autenticação
    # =========================

    @classmethod
    def player_auth(cls, client_id: UUID) -> UserDTO | None:
        user = cls.get_user(client_id)
        if user is None:
            return None

        with cls._lock:
            if client_id in cls._active_players:
                return user

        # Com partida em andamento a cor é a da partida
        match_colors = cls._match_colors()

        # Quem não joga a partida entra autenticado, sem vaga na sala: a cor ele escolhe em join_match
        if match_colors is not None and client_id not in match_colors:
            if len(match_colors) >= MAX_PLAYERS:
                raise LockedError(cls._match_full())
            return user

        with cls._lock:
            if client_id in cls._active_players:
                return user

            if (
                len(cls._active_players) >= MAX_PLAYERS
                or cls._people_count() + len(cls._parked_bots) >= MAX_PLAYERS
            ):
                raise LockedError(ROOM_FULL)

            if match_colors is not None:
                color = match_colors[client_id]
            elif client_id in cls._saved_colors:
                color = cls._saved_colors[client_id]
            else:
                color = cls._free_color()

            player = cls.person_of(user)
            cls._active_players[client_id] = player
            cls._colors[client_id] = color

            # Na sala sem partida selecionada a profissão é a do perfil; a partida salva traz a dela
            if match_colors is None and client_id not in cls._saved_professions:
                remembered = repository.settings.get_profession(user.id)
                if remembered is not None:
                    cls._professions.setdefault(client_id, remembered)
                party = repository.settings.get_party_choice(user.id)
                if party is not None:
                    cls._parties.setdefault(client_id, party)

        cls._emit_player_join(player, color)
        return user

    @classmethod
    def player_logout(cls, client_id: UUID):
        with cls._lock:
            # Remove presença ativa (se existir)
            player = cls._active_players.pop(client_id, None)
            color = cls._colors.pop(client_id, None) if player else None
            cls._activities.pop(client_id, None)

        # Limpa caches da simulação (se houver simulação ativa)
        try:
            sim = SimulationManager.get_active_simulation()
            sim.clear_user_cache(client_id)
        except NoActiveSimulationError:
            pass

        # Emite evento de saída se o usuário estava ativo
        if player and color:
            cls._emit_player_exit(player, color)

        # Limpa cache lazy (força sessão a virar "guest")
        cls._client_user_cache.pop(client_id, None)

        logger.info("Usuário saiu (logout): client_id=%s", client_id)

    @classmethod
    def claim(cls, user: UserDTO, client_id: UUID) -> UserDTO:
        """
        A conta `user` passa a ser a de `client_id`: quem a recupera de outro navegador
        leva consigo o que a sala guarda dela, cor, equipe, profissão e partido, que
        mudam de chave sob o mesmo lock da troca no banco. Conta conectada não se recupera.
        """
        previous = user.client_id
        with cls._lock:
            if previous in cls._active_players:
                raise ConflictError(
                    "Esse jogador está conectado agora. Se é você, feche a outra aba e tente de novo."
                )
            claimed = repository.user.update_client_id(user.id, client_id)
            # As cores da partida gravada são lidas por conta: o cache nasce de novo
            repository.player.forget_colors()
            _rekey(cls._colors, previous, client_id)
            _rekey(cls._teams, previous, client_id)
            _rekey(cls._professions, previous, client_id)
            _rekey(cls._parties, previous, client_id)
            _rekey(cls._saved_colors, previous, client_id)
            _rekey(cls._saved_teams, previous, client_id)
            _rekey(cls._saved_professions, previous, client_id)
            _rekey(cls._saved_parties, previous, client_id)
        # O client_id do jogador na partida em andamento é o novo: a lista de participantes a refaz
        cls.refresh_match_participants()
        return claimed

    @classmethod
    def refresh_match_participants(cls) -> None:
        """A partida em andamento refaz a lista de participantes: uma conta dela trocou de client_id ou saiu."""
        if SimulationManager.has_active_simulation():
            SimulationManager.get_active_simulation().refresh_participants()

    @classmethod
    def role_of(cls, nickname: str, user_id: int | None) -> Role:
        """O host é quem tem o apelido do config.toml; o bot, sem conta, é jogador."""
        if user_id is None:
            return Role.PLAYER
        if nickname == app_toml.host.nickname:
            return Role.HOST
        return cls._roles.get(user_id, Role.PLAYER)

    @classmethod
    def can(cls, user: UserDTO, permission: Permission) -> bool:
        return permission in ROLE_PERMISSIONS[cls.role_of(user.nickname, user.id)]

    @classmethod
    def set_role(cls, nickname: str, role: Role) -> None:
        """Promove ou rebaixa uma pessoa da sala; a sala vê o selo e a pessoa, a tela dela."""
        if role is Role.HOST or nickname == app_toml.host.nickname:
            raise ConflictError("O papel de host não se dá nem se tira.")
        person = cls._room_person(nickname)
        if person.user_id is None:
            raise NotFoundError("Esse jogador não está na sala.")

        with cls._lock:
            if role is Role.PLAYER:
                cls._roles.pop(person.user_id, None)
            else:
                cls._roles[person.user_id] = role
        logger.info("Papel na sala: %s agora é %s", nickname, role.value)
        cls._emit_player_role(person)
        notify(
            "role_update",
            RoleEventDTO(
                role=role, permissions=sorted(ROLE_PERMISSIONS[role])
            ).to_json(),
            to=person.client_id,
        )

    @classmethod
    def forget_role(cls, user_id: int) -> None:
        """A promoção é da conta e some com ela."""
        cls._roles.pop(user_id, None)

    @classmethod
    def _room_person(cls, nickname: str) -> RoomPlayerDTO:
        """A pessoa da sala com esse apelido; bot não conta."""
        with cls._lock:
            person = next(
                (
                    p
                    for p in cls._active_players.values()
                    if p.kind is PlayerKind.HUMAN and p.nickname == nickname
                ),
                None,
            )
        if person is None:
            raise NotFoundError("Esse jogador não está na sala.")
        return person

    @classmethod
    def remove_player(cls, nickname: str, *, removes_promoted: bool = False) -> None:
        """
        Tira uma pessoa da sala, no lobby. Sai pelo caminho do logout (a vaga e a
        cor ficam livres na hora) e o próprio jogador é avisado para encerrar a sessão.
        O usuário e o histórico dele ficam: só a presença na sala acaba.
        Quem foi promovido só sai por quem pode promover (`removes_promoted`).
        """
        if SimulationManager.has_active_simulation():
            raise ConflictError(
                "A partida já começou: só dá para remover alguém no lobby."
            )
        if nickname == app_toml.host.nickname:
            raise ConflictError("O host não se remove da sala.")

        person = cls._room_person(nickname)
        role = cls.role_of(person.nickname, person.user_id)
        if role is not Role.PLAYER and not removes_promoted:
            raise ForbiddenError("Só o host remove um jogador promovido.")

        cls.player_logout(person.client_id)
        cls._emit_player_removed(nickname, person.client_id)

    @classmethod
    def is_pending_join(cls, user: UserDTO) -> bool:
        """Há partida em andamento e `user` não joga nela: precisa escolher uma cor em join_match."""
        match_colors = cls._match_colors()
        return match_colors is not None and user.client_id not in match_colors

    @classmethod
    def join_match(
        cls,
        client_id: UUID,
        color: str,
        team: int | None = None,
        profession: Profession | None = None,
        party: str | None = None,
    ) -> None:
        """
        Entra na partida em andamento com `color` (e `team`, em partida em equipes; e
        `profession`, em partida com profissões).
        A cor vale para quem pediu primeiro: o teto da partida e a cor livre são
        conferidos e gravados sob o mesmo lock, então dois chegando juntos não passam
        da última vaga nem repetem cor.
        """
        if color not in PLAYER_COLORS:
            raise UnprocessableEntityError("Essa cor não existe na paleta.")

        user = cls.get_user(client_id)
        if user is None:
            raise NotFoundError("Usuário não encontrado.")
        if not SimulationManager.has_active_simulation():
            raise ConflictError("Não há partida em andamento.")

        sim = SimulationManager.get_active_simulation()
        simulation_id = SimulationManager.get_active_simulation_id()

        # Na aquisição hostil em equipes os times são os da largada: quem chega depois joga sem equipe
        in_teams = (
            sim.settings.player_grouping is PlayerGrouping.TEAMS
            and not sim.settings.is_takeover_teams
        )
        if in_teams and (team is None or not is_valid_team(team)):
            raise UnprocessableEntityError("Escolha uma equipe para entrar.")

        uses_professions = sim.settings.uses_professions
        if uses_professions and profession is None:
            raise UnprocessableEntityError("Escolha uma profissão para entrar.")
        if profession is not None and profession not in available_professions(
            inflation_adjusted=sim.settings.inflation_adjusted,
            government_enabled=sim.settings.government_enabled,
            funds_enabled=sim.settings.funds_enabled,
            start_date=sim.settings.start_date,
        ):
            raise ConflictError("Essa profissão não existe nas regras desta partida.")
        # O Comissionado entra com o partido de uma sigla que existe na partida
        chosen_party = None
        if profession is not None and is_party_bound(profession):
            if party is None or party not in sim.party_abbrs():
                raise UnprocessableEntityError("Escolha o partido do Comissionado.")
            chosen_party = party

        # O capital inicial é um só: o do jogador e o do depósito do dia
        starting_cash = sim.starting_cash_for(profession)
        joined_on = sim.get_current_date()

        with cls._lock:
            colors = repository.player.colors(simulation_id)
            if client_id in colors:
                raise ConflictError("Você já faz parte da partida.")
            if len(colors) >= MAX_PLAYERS:
                raise LockedError(cls._match_full())

            owner_id = next((cid for cid, c in colors.items() if c == color), None)
            if owner_id is not None:
                owner = next(
                    p.nickname
                    for p in repository.player.participants(simulation_id)
                    if p.client_id == owner_id
                )
                raise ConflictError(f"{owner} pegou essa cor antes.")

            # O jogador existe com a cor e o capital antes de constar entre os participantes
            created = repository.player.create(
                simulation_id,
                {user.id: color},
                starting_cash,
                {user.id: team} if in_teams and team is not None else None,
                {user.id: chosen_party} if chosen_party is not None else None,
            )
            SimulationManager.add_players(created)
            # O primeiro período de profissão começa no dia da entrada
            repository.profession.open(
                simulation_id,
                {
                    created[user.id]: profession
                    if uses_professions and profession is not None
                    else Profession.CLT
                },
                joined_on,
            )
            player = cls.person_of(user)
            cls._active_players[client_id] = player
            cls._colors[client_id] = color

        # Depósito e snapshot do dia: o motor tem o próprio lock, fora do nosso
        sim.add_player(cls.player_of(user, created[user.id]), starting_cash)
        cls._emit_player_join(player, color)

    # =========================
    # Queries
    # =========================

    @classmethod
    def get_user(cls, client_id: UUID) -> UserDTO | None:
        user = cls._client_user_cache[client_id]
        if user is None:
            cls._client_user_cache.pop(client_id, None)
            return None
        return user

    @classmethod
    def get_user_id(cls, client_id: UUID) -> int:
        user = cls.get_user(client_id)
        if user is None:
            raise NotFoundError(f"Usuário não encontrado para client_id={client_id}")
        return user.id

    @classmethod
    def get_player_id(cls, client_id: UUID) -> int:
        """O jogador do player na partida ativa; o bot e a gestora resolvem pelos mapas da partida, sem conta."""
        fund_player = SimulationManager.find_fund_player(client_id)
        if fund_player is not None:
            return fund_player
        bot = SimulationManager.find_bot(client_id)
        if bot is not None:
            return bot.id
        return SimulationManager.get_player_id(cls.get_user_id(client_id))

    @classmethod
    def get_player(cls, client_id: UUID) -> PlayerDTO | None:
        """O jogador da pessoa ou do bot na partida ativa; None quando a conta não joga nela."""
        bot = SimulationManager.find_bot(client_id)
        if bot is not None:
            return bot
        user = cls.get_user(client_id)
        if user is None:
            return None
        player_id = SimulationManager.find_player_id(user.id)
        if player_id is None:
            return None
        return cls.player_of(user, player_id)

    @staticmethod
    def player_of(user: UserDTO, player_id: int) -> PlayerDTO:
        """A conta `user` como jogador `player_id` da partida."""
        return PlayerDTO(
            id=player_id,
            user_id=user.id,
            client_id=user.client_id,
            nickname=user.nickname,
            kind=PlayerKind.HUMAN,
        )

    @staticmethod
    def person_of(user: UserDTO) -> RoomPlayerDTO:
        """A conta `user` como vaga da sala."""
        return RoomPlayerDTO(
            client_id=user.client_id,
            nickname=user.nickname,
            kind=PlayerKind.HUMAN,
            user_id=user.id,
        )

    @classmethod
    def list_active_players(cls) -> list[RoomPlayerDTO]:
        with cls._lock:
            return list(cls._active_players.values())

    @classmethod
    def room_humans(cls) -> list[UserDTO]:
        """As pessoas da sala, como contas."""
        return [
            UserDTO(id=p.user_id, client_id=p.client_id, nickname=p.nickname)
            for p in cls.list_active_players()
            if p.user_id is not None
        ]

    @classmethod
    def cover_with_treasury(cls, client_id: UUID) -> bool:
        """O ajuste da conta de quem joga; o bot não tem conta e joga com o padrão."""
        if SimulationManager.find_bot(client_id) is not None:
            return DEFAULT_COVER_WITH_TREASURY
        return repository.settings.get_cover_with_treasury(cls.get_user_id(client_id))

    # =========================
    # Atividade
    # =========================

    @classmethod
    def set_activity(
        cls, client_id: UUID, sid: str, activity: PlayerActivity | None
    ) -> None:
        """A aba `sid` avisa o que está fazendo; a sala só ouve quando o selo do player muda."""
        with cls._lock:
            tabs = cls._activities.setdefault(client_id, {})
            before = cls._resolve_activity(tabs)
            tabs[sid] = (next(cls._activity_order), activity)
            after = cls._resolve_activity(tabs)
            player = cls._active_players.get(client_id)

        if player and before != after:
            cls._emit_player_activity(player, after)

    @classmethod
    def drop_activity(cls, client_id: UUID, sid: str) -> None:
        """A aba `sid` fechou e o player segue em outra: o selo passa a ser o das que restam."""
        with cls._lock:
            tabs = cls._activities.get(client_id)
            if tabs is None or sid not in tabs:
                return
            before = cls._resolve_activity(tabs)
            del tabs[sid]
            after = cls._resolve_activity(tabs)
            if not tabs:
                del cls._activities[client_id]
            player = cls._active_players.get(client_id)

        if player and before != after:
            cls._emit_player_activity(player, after)

    @classmethod
    def room_activities(cls) -> dict[UUID, PlayerActivity | None]:
        """Atividade de cada player da sala, por client_id; nulo é "Online"."""
        with cls._lock:
            return {
                client_id: cls._resolve_activity(cls._activities.get(client_id))
                for client_id in cls._active_players
            }

    @staticmethod
    def _resolve_activity(
        tabs: dict[str, tuple[int, PlayerActivity | None]] | None,
    ) -> PlayerActivity | None:
        if not tabs:
            return None
        in_view = [t for t in tabs.values() if t[1] is not PlayerActivity.AWAY]
        return max(in_view or tabs.values(), key=lambda tab: tab[0])[1]

    # =========================
    # Cores
    # =========================

    @classmethod
    def get_color(cls, client_id: UUID) -> str | None:
        """Cor na sala; quem saiu no meio da partida mantém a da partida."""
        with cls._lock:
            color = cls._colors.get(client_id)
        if color is None:
            color = (cls._match_colors() or {}).get(client_id)
        return color

    @classmethod
    def get_player_color(cls, player_id: int) -> str | None:
        """Cor do jogador na partida em andamento; None sem partida e para quem não tem cor, como a gestora."""
        simulation_id = SimulationManager.find_active_simulation_id()
        if simulation_id is None:
            return None
        return repository.player.player_colors(simulation_id).get(player_id)

    @classmethod
    def room_colors(cls) -> dict[UUID, str]:
        """Cor de cada player da sala, por client_id."""
        with cls._lock:
            return dict(cls._colors)

    @classmethod
    def set_color(cls, client_id: UUID, color: str) -> None:
        """A cor é de quem pediu primeiro: se já tem dono, quem pediu fica com a que tinha."""
        if color not in PLAYER_COLORS:
            raise UnprocessableEntityError("Essa cor não existe na paleta.")

        if SimulationManager.has_active_simulation():
            raise ConflictError("A partida já começou: as cores ficam travadas.")

        with cls._lock:
            player = cls._active_players.get(client_id)
            if player is None:
                raise NotFoundError("Você não está na sala.")

            if client_id in cls._saved_colors:
                raise ConflictError("Sua cor é a da partida selecionada.")

            if cls._colors.get(client_id) == color:
                return

            owner = next(
                (
                    p.nickname
                    for p in cls._active_players.values()
                    if cls._colors.get(p.client_id) == color
                ),
                None,
            )
            if owner is not None:
                raise ConflictError(f"{owner} pegou essa cor antes.")

            if color in cls._saved_colors.values():
                raise ConflictError("Essa cor é de um jogador da partida selecionada.")

            cls._colors[client_id] = color

        cls._emit_player_color(player, color, cls.get_team(client_id))

    @classmethod
    def apply_saved_colors(
        cls,
        colors: dict[UUID, str],
        teams: dict[UUID, int] | None = None,
        bots: list[tuple[RoomPlayerDTO, BotConfig]] | None = None,
        professions: dict[UUID, Profession] | None = None,
        parties: dict[UUID, str] | None = None,
    ) -> None:
        """
        Ao selecionar uma partida salva: quem já jogou volta com a cor (a equipe, a
        profissão e o partido do Comissionado) guardada e fica travado; quem nunca jogou mantém a sua, se sobrou, ou ganha
        uma livre. Os bots da partida salva (`bots`) entram na sala travados; os de
        partida nova ficam guardados até a seleção sair.
        """
        saved_bots = bots or []
        with cls._lock:
            overflow = cls._overflow(colors)
            if overflow:
                free = MAX_PLAYERS - len(colors)
                raise ConflictError(
                    f"A partida tem {len(colors)} jogadores e só cabem mais {free}. "
                    f"Quem nunca jogou nela e está na sala: {', '.join(overflow)}."
                )
            clash = [
                bot.nickname
                for bot, _ in saved_bots
                if any(
                    p.nickname.casefold() == bot.nickname.casefold()
                    for p in cls._active_players.values()
                    if p.kind is PlayerKind.HUMAN
                )
            ]
            if clash:
                raise ConflictError(
                    f"Já tem um jogador na sala com o nome de um bot da partida: {', '.join(clash)}."
                )

            left = cls._take_out_bots(park=True)
            newcomers = [
                p for p in cls._active_players.values() if p.client_id not in colors
            ]

            before = dict(cls._colors)
            cls._saved_colors = dict(colors)
            cls._saved_teams = dict(teams or {})
            cls._saved_professions = dict(professions or {})
            cls._saved_parties = dict(parties or {})
            for player in cls._active_players.values():
                key = player.client_id
                if key in colors:
                    cls._colors[key] = colors[key]
                if key in cls._saved_teams:
                    cls._teams[key] = cls._saved_teams[key]
                if key in cls._saved_professions:
                    cls._professions[key] = cls._saved_professions[key]
                if key in cls._saved_parties:
                    cls._parties[key] = cls._saved_parties[key]

            # Cores guardadas valem para quem jogou; as dos ausentes ficam reservadas
            taken = set(colors.values())
            for player in newcomers:
                mine = cls._colors[player.client_id]
                if mine in taken:
                    mine = first_free_color(taken | set(cls._colors.values()))
                    cls._colors[player.client_id] = mine
                taken.add(mine)

            changed = [
                (p, cls._colors[p.client_id])
                for p in cls._active_players.values()
                if before.get(p.client_id) != cls._colors[p.client_id]
            ]
            # A partida salva em equipes manda: fora dela ninguém tem equipe
            in_teams = bool(teams)
            effective = {
                p.client_id: cls._teams.get(p.client_id) if in_teams else None
                for p in cls._active_players.values()
            }
            players = list(cls._active_players.values())

            for bot, config in saved_bots:
                key = bot.client_id
                cls._active_players[key] = bot
                cls._colors[key] = colors[key]
                cls._bots[key] = replace(config, locked=True)
                if key in cls._saved_teams:
                    cls._teams[key] = cls._saved_teams[key]
                cls._professions[key] = cls._saved_professions.get(key, Profession.CLT)

        for player, color, info in left:
            cls._emit_player_exit(player, color, info)
        for player, color in changed:
            cls._emit_player_color(player, color, effective[player.client_id])
        for player in players:
            cls._emit_player_team(player, effective[player.client_id])
            if player.client_id in cls._saved_professions:
                cls._emit_player_profession(player)
        for bot, _ in saved_bots:
            cls._emit_player_join(bot, colors[bot.client_id])

    @classmethod
    def room_overflow(cls, colors: dict[UUID, str]) -> list[str]:
        """Apelidos de quem está na sala e nunca jogou a partida `colors`, quando ela não os comporta."""
        with cls._lock:
            return cls._overflow(colors)

    @classmethod
    def release_saved_colors(cls) -> None:
        """
        Sem partida selecionada as cores e as equipes da sala voltam a ser livres para
        trocar: os bots da partida salva saem e os de partida nova guardados voltam.
        """
        with cls._lock:
            cls._saved_colors = {}
            cls._saved_teams = {}
            cls._saved_professions = {}
            cls._saved_parties = {}
            left = cls._take_out_bots(park=False)
            restored = cls._restore_parked_bots()

        for player, color, info in left:
            cls._emit_player_exit(player, color, info)
        for player in restored:
            cls._emit_player_join(player, cls._colors[player.client_id])

    # =========================
    # Equipes
    # =========================

    @classmethod
    def grouping(cls) -> PlayerGrouping:
        """Como a sala joga: a partida em andamento manda; sem ela vale a selecionada ou a nova."""
        if SimulationManager.has_active_simulation():
            return SimulationManager.get_active_simulation().settings.player_grouping
        return SettingsManager.effective_grouping()

    @classmethod
    def takeover_teams(cls) -> bool:
        """A sala joga a aquisição hostil em equipes: a equipe é a gestora e ninguém a escolhe."""
        if SimulationManager.has_active_simulation():
            return SimulationManager.get_active_simulation().settings.is_takeover_teams
        return SettingsManager.effective_takeover_teams()

    @classmethod
    def get_team(cls, client_id: UUID) -> int | None:
        """Equipe na sala; na partida em andamento vale a gravada nela. `None` fora do modo em equipes."""
        if cls.grouping() is not PlayerGrouping.TEAMS:
            return None
        match_teams = cls._match_teams()
        if match_teams is not None:
            return match_teams.get(client_id)
        with cls._lock:
            return cls._teams.get(client_id)

    @classmethod
    def room_teams(cls) -> dict[UUID, int]:
        """Equipe de cada player presente na sala, por client_id; vazio fora do modo em equipes e na aquisição hostil, onde a equipe é a gestora."""
        if cls.grouping() is not PlayerGrouping.TEAMS or cls.takeover_teams():
            return {}
        return cls.chosen_teams()

    @classmethod
    def chosen_teams(cls) -> dict[UUID, int]:
        """Equipes que a sala escolheu, valham ou não para o agrupamento vigente (o host decide ao iniciar)."""
        with cls._lock:
            return {
                cid: cls._teams[cid] for cid in cls._active_players if cid in cls._teams
            }

    @classmethod
    def set_team(cls, client_id: UUID, team: int) -> None:
        """Cada um escolhe a própria equipe; equipe não tem dono nem limite de membros."""
        if not is_valid_team(team):
            raise UnprocessableEntityError("Essa equipe não existe.")
        cls._ensure_teams_editable()

        with cls._lock:
            player = cls._active_players.get(client_id)
            if player is None:
                raise NotFoundError("Você não está na sala.")

            if client_id in cls._saved_teams:
                raise ConflictError("Sua equipe é a da partida selecionada.")

            if cls._teams.get(client_id) == team:
                return

            cls._teams[client_id] = team

        cls._emit_player_team(player, team)

    # =========================
    # Profissões
    # =========================

    @classmethod
    def uses_professions(cls) -> bool:
        """A sala joga com profissões: a partida em andamento manda; sem ela vale a selecionada ou a nova."""
        if SimulationManager.has_active_simulation():
            return SimulationManager.get_active_simulation().settings.uses_professions
        return SettingsManager.effective_uses_professions()

    @classmethod
    def _usable(cls, profession: Profession) -> Profession:
        """A profissão que a sala permite: a que o jogador escolheu ou, se as regras a tiraram, CLT."""
        if profession in available_professions(
            inflation_adjusted=SettingsManager.effective_inflation_adjusted(),
            government_enabled=SettingsManager.effective_government_enabled(),
            funds_enabled=SettingsManager.effective_funds_enabled(),
            start_date=SettingsManager.effective_start_date(),
        ):
            return profession
        return Profession.CLT

    @classmethod
    def get_profession(cls, client_id: UUID) -> Profession | None:
        """Profissão na sala; na partida em andamento vale a gravada nela. `None` fora do modo de profissões."""
        if not cls.uses_professions():
            return None
        if SimulationManager.has_active_simulation():
            return repository.profession.current_by_client(
                SimulationManager.get_active_simulation_id()
            )[client_id]
        with cls._lock:
            return cls._usable(cls._professions.get(client_id, Profession.CLT))

    @classmethod
    def get_party(cls, client_id: UUID) -> str | None:
        """A sigla do partido do Comissionado; nula para quem tem outra profissão ou ainda não escolheu."""
        profession = cls.get_profession(client_id)
        if profession is None or not is_party_bound(profession):
            return None
        if SimulationManager.has_active_simulation():
            return repository.player.parties(
                SimulationManager.get_active_simulation_id()
            ).get(client_id)
        with cls._lock:
            return cls._parties.get(client_id)

    @classmethod
    def chosen_parties(cls) -> dict[UUID, str]:
        """O partido de cada Comissionado da sala, por client_id; quem tem outra profissão não entra."""
        with cls._lock:
            return {
                cid: cls._parties[cid]
                for cid in cls._active_players
                if cid in cls._parties
                and is_party_bound(
                    cls._usable(cls._professions.get(cid, Profession.CLT))
                )
            }

    @classmethod
    def room_parties(cls) -> dict[UUID, str]:
        """O partido de cada Comissionado presente na sala, por client_id; vazio fora do modo de profissões."""
        if not cls.uses_professions():
            return {}
        return cls.chosen_parties()

    @classmethod
    def room_professions(cls) -> dict[UUID, Profession]:
        """Profissão de cada player presente na sala, por client_id; vazio fora do modo de profissões."""
        if not cls.uses_professions():
            return {}
        return cls.chosen_professions()

    @classmethod
    def chosen_professions(cls) -> dict[UUID, Profession]:
        """Profissões que a sala escolheu, valham ou não para o modo vigente (o host decide ao iniciar)."""
        with cls._lock:
            return {
                cid: cls._usable(cls._professions.get(cid, Profession.CLT))
                for cid in cls._active_players
            }

    @classmethod
    def set_profession(
        cls,
        client_id: UUID,
        profession: Profession,
        party: str | None = None,
        valid_parties: frozenset[str] = frozenset(),
    ) -> None:
        """Cada um escolhe a própria profissão; profissão não tem dono nem limite de jogadores. A presa a partido leva a sigla de um dos `valid_parties`."""
        if not cls.uses_professions():
            raise ConflictError("A sala joga com salário igual: não há profissões.")
        if SimulationManager.has_active_simulation():
            raise ConflictError("A partida já começou: as profissões ficam travadas.")
        if cls._usable(profession) is not profession:
            raise ConflictError("Essa profissão não existe nas regras desta sala.")
        bound = is_party_bound(profession)
        if bound and (party is None or party not in valid_parties):
            raise UnprocessableEntityError("Escolha o partido do Comissionado.")

        with cls._lock:
            player = cls._active_players.get(client_id)
            if player is None or player.user_id is None:
                raise NotFoundError("Você não está na sala.")

            if client_id in cls._saved_professions:
                raise ConflictError("Sua profissão é a da partida selecionada.")

            repository.settings.set_profession(player.user_id, profession)
            # Só a profissão presa a partido guarda sigla; as demais saem sem ela
            repository.settings.set_party_choice(
                player.user_id, party if bound else None
            )
            unchanged = cls._professions.get(
                client_id, Profession.CLT
            ) == profession and cls._parties.get(client_id) == (
                party if bound else None
            )
            if bound and party is not None:
                cls._parties[client_id] = party
            else:
                cls._parties.pop(client_id, None)
            if unchanged:
                return

            cls._professions[client_id] = profession

        cls._emit_player_profession(player)

    @classmethod
    def replace_profession(cls, client_id: UUID, profession: Profession) -> None:
        """
        A troca de profissão com a partida em andamento, depois de a partida a gravar:
        a sala passa a ler a nova profissão do jogador. Vale para quem já está na
        partida; o caminho do lobby é `set_profession`.
        """
        with cls._lock:
            player = cls._active_players.get(client_id)
        if player is None:
            user = cls.get_user(client_id)
            if user is None:
                return
            player = cls.person_of(user)
        with cls._lock:
            cls._professions[client_id] = profession
            if client_id in cls._saved_professions:
                cls._saved_professions[client_id] = profession
        cls._emit_player_profession(player)

    @classmethod
    def distribute_teams(cls) -> None:
        """
        Põe cada player sem equipe na equipe com menos gente. Sem equipes formadas, abre
        as duas primeiras; com uma só, abre mais uma para a partida poder começar.
        """
        cls._ensure_teams_editable()

        placed: list[tuple[RoomPlayerDTO, int]] = []
        with cls._lock:
            missing = [
                p for p in cls._active_players.values() if p.client_id not in cls._teams
            ]
            counts = Counter(
                cls._teams[cid] for cid in cls._active_players if cid in cls._teams
            )
            pool = sorted(counts)
            for team in range(1, TEAM_COUNT + 1):
                if len(pool) >= MIN_TEAMS:
                    break
                if team not in counts:
                    pool.append(team)

            for player in missing:
                team = min(pool, key=lambda t: (counts[t], t))
                cls._teams[player.client_id] = team
                counts[team] += 1
                placed.append((player, team))

        for player, team in placed:
            cls._emit_player_team(player, team)

    @classmethod
    def reset_teams(cls) -> None:
        """Mudar o agrupamento da sala desfaz as equipes: nada foi jogado ainda."""
        with cls._lock:
            affected = [
                p for p in cls._active_players.values() if p.client_id in cls._teams
            ]
            cls._teams.clear()

        for player in affected:
            cls._emit_player_team(player, None)

    @classmethod
    def release_room_teams(cls) -> None:
        """A partida começou: as equipes passam a morar nela e a próxima sala começa sem elas; a profissão e o partido de cada jogador voltam à escolha guardada no perfil."""
        with cls._lock:
            cls._teams.clear()
            cls._professions.clear()
            cls._parties.clear()
            for player in cls._active_players.values():
                if player.user_id is None:
                    continue
                remembered = repository.settings.get_profession(player.user_id)
                if remembered is not None:
                    cls._professions[player.client_id] = remembered
                party = repository.settings.get_party_choice(player.user_id)
                if party is not None:
                    cls._parties[player.client_id] = party

    @classmethod
    def ensure_teams_ready(cls, saved_teams: dict[UUID, int]) -> None:
        """
        Conferido ao iniciar em equipes: todo mundo na sala tem equipe (quem já jogou a
        partida salva traz a dela) e a partida tem pelo menos duas.
        """
        with cls._lock:
            teams = {
                p.nickname: saved_teams.get(p.client_id, cls._teams.get(p.client_id))
                for p in cls._active_players.values()
            }
        missing = [name for name, team in teams.items() if team is None]
        if missing:
            raise ConflictError(
                f"Para iniciar, todo mundo precisa estar numa equipe. Sem equipe: {', '.join(missing)}."
            )
        distinct = {team for team in teams.values() if team is not None}
        distinct |= set(saved_teams.values())
        if len(distinct) < MIN_TEAMS:
            raise ConflictError(
                "Em equipes, a partida precisa de pelo menos duas. "
                "Alguém troca de equipe, ou o host volta para todos contra todos."
            )

    @classmethod
    def _ensure_teams_editable(cls) -> None:
        if cls.grouping() is not PlayerGrouping.TEAMS:
            raise ConflictError("A sala joga todos contra todos: não há equipes.")
        if cls.takeover_teams():
            raise ConflictError(
                "Na aquisição hostil a equipe é a gestora: ela se forma pelos co-gestores."
            )
        if SimulationManager.has_active_simulation():
            raise ConflictError("A partida já começou: as equipes ficam travadas.")

    @classmethod
    def _match_teams(cls) -> dict[UUID, int] | None:
        """Equipes dos participantes da partida em andamento; `None` sem partida."""
        if not SimulationManager.has_active_simulation():
            return None
        return repository.player.teams(SimulationManager.get_active_simulation_id())

    @classmethod
    def _match_colors(cls) -> dict[UUID, str] | None:
        """Cores dos participantes da partida em andamento; `None` sem partida."""
        if not SimulationManager.has_active_simulation():
            return None
        return repository.player.colors(SimulationManager.get_active_simulation_id())

    @classmethod
    def _overflow(cls, colors: dict[UUID, str]) -> list[str]:
        """
        O chamador segura o `_lock`: ausentes da partida ocupam vaga, então novatos passam
        do teto. Bots não contam: os de partida nova ficam guardados na seleção.
        """
        newcomers = [
            p.nickname
            for p in cls._active_players.values()
            if p.client_id not in colors and p.client_id not in cls._bots
        ]
        return newcomers if len(colors) + len(newcomers) > MAX_PLAYERS else []

    @classmethod
    def _match_full(cls) -> str:
        """Partida sem vaga: participante offline também ocupa a sua."""
        return f"A partida já tem {MAX_PLAYERS} jogadores e está lotada."

    @classmethod
    def _free_color(cls) -> str:
        taken = set(cls._colors.values()) | set(cls._saved_colors.values())
        try:
            return first_free_color(taken)
        except ValueError:
            absent = sum(1 for cid in cls._saved_colors if cid not in cls._colors)
            if absent:
                raise LockedError(ROOM_RESERVED.format(n=absent)) from None
            raise LockedError(ROOM_FULL) from None

    # =========================
    # Bots
    # =========================

    @classmethod
    def add_bot(
        cls,
        nickname: str,
        config: BotConfig,
        color: str | None = None,
        team: int | None = None,
    ) -> RoomPlayerDTO:
        """
        Põe na sala um bot novo, só na memória, com a estratégia e a cor (a próxima
        livre, sem `color`). Nome, vaga e cor são conferidos e gravados sob o mesmo lock.
        """
        nickname = cls.bot_nickname(nickname)
        team = cls._bot_team(team)
        if cls._saved_colors:
            raise ConflictError(
                "Com uma partida salva selecionada os bots são os dela: não dá para adicionar outro."
            )
        cls._ensure_no_match()

        with cls._lock:
            if len(cls._active_players) >= MAX_PLAYERS:
                raise LockedError(ROOM_FULL)
            cls._ensure_name_free(nickname)
            chosen = cls._claim_color(color)
            bot = cls._create_bot(nickname, config, chosen, team)

        cls._emit_player_join(bot, chosen)
        return bot

    @classmethod
    def add_bots(cls, bots: list[tuple[str, BotConfig]]) -> list[RoomPlayerDTO]:
        """
        Põe na sala vários bots novos, cada um com a próxima cor livre e sem equipe. Vagas e
        nomes do lote inteiro são conferidos antes de criar o primeiro: ou entram todos, ou nenhum.
        """
        nicknames = [cls.bot_nickname(nickname) for nickname, _ in bots]
        if cls._saved_colors:
            raise ConflictError(
                "Com uma partida salva selecionada os bots são os dela: não dá para adicionar outro."
            )
        cls._ensure_no_match()

        created: list[tuple[RoomPlayerDTO, str]] = []
        with cls._lock:
            if len(cls._active_players) + len(bots) > MAX_PLAYERS:
                raise LockedError(ROOM_FULL)
            if len({n.casefold() for n in nicknames}) < len(nicknames):
                raise ConflictError(BOT_NAME_TAKEN)
            for nickname in nicknames:
                cls._ensure_name_free(nickname)
            # As regras da sala valem para o lote inteiro: o sorteio de profissão parte de um pool só
            profession_pool = cls._bot_profession_pool()
            for nickname, (_, config) in zip(nicknames, bots, strict=True):
                chosen = cls._free_color()
                created.append(
                    (
                        cls._create_bot(
                            nickname, config, chosen, None, profession_pool
                        ),
                        chosen,
                    )
                )

        # A atividade da sala é lida uma vez para o lote: bot não tem aba, então sai sem atividade
        activities = cls.room_activities()
        for bot, chosen in created:
            cls._emit_player_join(bot, chosen, activities)
        return [bot for bot, _ in created]

    @classmethod
    def _bot_profession_pool(cls) -> list[Profession]:
        """As profissões que um bot sem escolha pode sortear com as regras de agora da sala."""
        return available_bot_professions(
            inflation_adjusted=SettingsManager.effective_inflation_adjusted(),
            government_enabled=SettingsManager.effective_government_enabled(),
            funds_enabled=SettingsManager.effective_funds_enabled(),
            start_date=SettingsManager.effective_start_date(),
        )

    @classmethod
    def _create_bot(
        cls,
        nickname: str,
        config: BotConfig,
        color: str,
        team: int | None,
        profession_pool: list[Profession] | None = None,
    ) -> RoomPlayerDTO:
        """O chamador segura o `_lock` e já conferiu vaga, nome e cor. `profession_pool` vem pronto quando o chamador cria vários bots."""
        bot = RoomPlayerDTO(
            client_id=uuid4(), nickname=nickname, kind=PlayerKind.BOT, user_id=None
        )
        key = bot.client_id
        cls._active_players[key] = bot
        cls._colors[key] = color
        cls._bots[key] = config
        # A profissão do bot é a escolhida ou sai no sorteio de quando ele entra, e fica com ele
        cls._professions[key] = config.profession or random.choice(
            profession_pool
            if profession_pool is not None
            else cls._bot_profession_pool()
        )
        if team is not None:
            cls._teams[key] = team
        return bot

    @classmethod
    def update_bot(
        cls,
        nickname: str,
        new_nickname: str,
        config: BotConfig,
        color: str | None = None,
        team: int | None = None,
    ) -> None:
        """Configura o bot da sala: estratégia, parâmetros, nome, cor e equipe. Sem `color`, fica a que tem."""
        new_nickname = cls.bot_nickname(new_nickname)
        team = cls._bot_team(team)

        with cls._lock:
            client_id, bot = cls._editable_bot(nickname)
            if new_nickname.casefold() != bot.nickname.casefold():
                cls._ensure_name_free(new_nickname)
            chosen = (
                cls._claim_color(color, owner_id=client_id)
                if color
                else cls._colors[client_id]
            )
            if new_nickname != bot.nickname:
                bot = bot.model_copy(update={"nickname": new_nickname})
            cls._active_players[client_id] = bot
            cls._colors[client_id] = chosen
            cls._bots[client_id] = config
            if config.profession is not None:
                cls._professions[client_id] = config.profession
            if team is not None:
                cls._teams[client_id] = team

        cls._emit_player_bot(bot, chosen, previous_nickname=nickname)

    @classmethod
    def remove_bot(cls, nickname: str) -> None:
        """Tira o bot da sala: a vaga e a cor ficam livres."""
        with cls._lock:
            client_id, bot = cls._editable_bot(nickname)
            color = cls._colors.pop(client_id)
            # O evento de saída leva a estratégia que o bot tinha
            info = cls.room_bot(bot)
            del cls._active_players[client_id]
            del cls._bots[client_id]
            cls._teams.pop(client_id, None)
            cls._professions.pop(client_id, None)
            cls._activities.pop(client_id, None)

        cls._emit_player_exit(bot, color, info)

    @classmethod
    def room_bots(cls) -> list[tuple[RoomPlayerDTO, BotConfig]]:
        """Os bots da sala com a estratégia de cada um."""
        with cls._lock:
            return [
                (p, cls._bots[client_id])
                for client_id, p in cls._active_players.items()
                if client_id in cls._bots
            ]

    @classmethod
    def room_bot(cls, player: RoomPlayerDTO) -> RoomBotDTO | None:
        """O bot como a lista da sala o mostra; nulo para quem é pessoa."""
        config = cls._bots.get(player.client_id)
        if config is None:
            return None
        return RoomBotDTO(
            strategy_key=config.strategy_key,
            strategy_name=config.strategy_name,
            params=config.params,
            locked=config.locked,
        )

    @classmethod
    def release_bots(cls) -> None:
        """
        A partida começou: os bots passam a morar nela e a próxima sala começa só com
        as pessoas. Os guardados de partida nova nunca jogaram e somem. Os bots seguem
        jogando: a saída da sala não é um evento de jogador saindo, e os clientes
        refazem a lista de jogadores ao receber o início da partida.
        """
        with cls._lock:
            cls._take_out_bots(park=False)
            cls._parked_bots.clear()

    @classmethod
    def has_room_name(cls, nickname: str) -> bool:
        """Há alguém na sala com esse nome, bot ou pessoa."""
        with cls._lock:
            return cls._name_in_room(nickname)

    @classmethod
    def _take_out_bots(
        cls, *, park: bool
    ) -> list[tuple[RoomPlayerDTO, str, RoomBotDTO | None]]:
        """
        O chamador segura o `_lock`: tira os bots da sala. Os de partida nova ficam
        guardados com `park`; os da partida salva nunca ficam.
        """
        left: list[tuple[RoomPlayerDTO, str, RoomBotDTO | None]] = []
        for client_id in list(cls._bots):
            bot = cls._active_players[client_id]
            info = cls.room_bot(bot)
            config = cls._bots.pop(client_id)
            del cls._active_players[client_id]
            color = cls._colors.pop(client_id)
            team = cls._teams.pop(client_id, None)
            profession = cls._professions.pop(client_id, Profession.CLT)
            cls._activities.pop(client_id, None)
            left.append((bot, color, info))
            if park and not config.locked:
                cls._parked_bots[client_id] = ParkedBot(
                    bot, config, color, team, profession
                )
        return left

    @classmethod
    def _restore_parked_bots(cls) -> list[RoomPlayerDTO]:
        """
        O chamador segura o `_lock`: devolve à sala os bots guardados, na cor deles ou,
        se alguém a pegou, na primeira livre. O que não cabe mais some.
        """
        restored: list[RoomPlayerDTO] = []
        for client_id, parked in list(cls._parked_bots.items()):
            del cls._parked_bots[client_id]
            if len(cls._active_players) >= MAX_PLAYERS:
                continue
            taken = set(cls._colors.values())
            color = (
                parked.color if parked.color not in taken else first_free_color(taken)
            )
            cls._active_players[client_id] = parked.player
            cls._colors[client_id] = color
            cls._bots[client_id] = parked.config
            if parked.team is not None:
                cls._teams[client_id] = parked.team
            cls._professions[client_id] = parked.profession
            restored.append(parked.player)
        return restored

    @classmethod
    def _editable_bot(cls, nickname: str) -> tuple[UUID, RoomPlayerDTO]:
        """O chamador segura o `_lock`: o bot da sala com esse nome, se a sala ainda o deixa mexer."""
        found = next(
            (
                (client_id, p)
                for client_id, p in cls._active_players.items()
                if client_id in cls._bots and p.nickname == nickname
            ),
            None,
        )
        if found is None:
            raise NotFoundError("Esse bot não está na sala.")
        if cls._bots[found[0]].locked:
            raise ConflictError(
                "Esse bot é da partida selecionada: não dá para configurar nem remover."
            )
        cls._ensure_no_match()
        return found

    @classmethod
    def _ensure_no_match(cls) -> None:
        if SimulationManager.has_active_simulation():
            raise ConflictError("A partida já começou: os bots ficam travados.")

    @classmethod
    def bot_nickname(cls, nickname: str) -> str:
        nickname = nickname.strip()
        if (
            not nickname
            or len(nickname) > NAME_MAX_LENGTH
            or {"#", "/"} & set(nickname)
        ):
            raise UnprocessableEntityError(
                f"O nome do bot precisa ter de 1 a {NAME_MAX_LENGTH} caracteres, sem # nem /."
            )
        return nickname

    @classmethod
    def _bot_team(cls, team: int | None) -> int | None:
        # Na aquisição hostil em equipes o bot joga sem equipe
        if cls.grouping() is not PlayerGrouping.TEAMS or cls.takeover_teams():
            return None
        if team is not None and not is_valid_team(team):
            raise UnprocessableEntityError("Essa equipe não existe.")
        return team

    @classmethod
    def _name_in_room(cls, nickname: str) -> bool:
        return any(
            p.nickname.casefold() == nickname.casefold()
            for p in cls._active_players.values()
        )

    @classmethod
    def _ensure_name_free(cls, nickname: str) -> None:
        if cls._name_in_room(nickname):
            raise ConflictError(BOT_NAME_TAKEN)

    @classmethod
    def _claim_color(cls, color: str | None, owner_id: UUID | None = None) -> str:
        """O chamador segura o `_lock`: a cor pedida se está livre (a do próprio dono vale), ou a próxima livre."""
        if color is None:
            return cls._free_color()
        if color not in PLAYER_COLORS:
            raise UnprocessableEntityError("Essa cor não existe na paleta.")
        owner = next(
            (
                p.nickname
                for p in cls._active_players.values()
                if p.client_id != owner_id and cls._colors.get(p.client_id) == color
            ),
            None,
        )
        if owner is not None:
            raise ConflictError(f"{owner} pegou essa cor antes.")
        return color

    @classmethod
    def _people_count(cls) -> int:
        """O chamador segura o `_lock`: quem está na sala sem ser bot."""
        return sum(1 for p in cls._active_players.values() if p.user_id is not None)

    # =========================
    # Eventos
    # =========================

    @classmethod
    def _emit_player_join(
        cls,
        user: RoomPlayerDTO,
        color: str,
        activities: dict[UUID, PlayerActivity | None] | None = None,
    ):
        """`activities` vem pronto quando o chamador anuncia vários jogadores de uma vez."""
        if activities is None:
            activities = cls.room_activities()
        logger.info("Jogador entrou na partida: %s", user.nickname)
        notify(
            "player_join",
            PlayerPresenceEventDTO(
                nickname=user.nickname,
                color=color,
                team=cls.get_team(user.client_id),
                profession=cls.get_profession(user.client_id),
                party=cls.get_party(user.client_id),
                activity=activities.get(user.client_id),
                bot=cls.room_bot(user),
                role=cls.role_of(user.nickname, user.user_id),
            ).to_json(),
        )

    @classmethod
    def _emit_player_exit(
        cls, user: RoomPlayerDTO, color: str, bot: RoomBotDTO | None = None
    ):
        logger.info("Jogador saiu da partida: %s", user.nickname)
        notify(
            "player_exit",
            PlayerPresenceEventDTO(
                nickname=user.nickname, color=color, bot=bot
            ).to_json(),
        )

    @classmethod
    def _emit_player_removed(cls, nickname: str, client_id: UUID):
        logger.info("Jogador removido da sala: %s", nickname)
        notify(
            "player_removed",
            PlayerRemovedEventDTO(nickname=nickname).to_json(),
            to=client_id,
        )

    @classmethod
    def _emit_player_role(cls, user: RoomPlayerDTO):
        color = cls.get_color(user.client_id)
        if color is None:
            return
        notify(
            "player_role",
            PlayerPresenceEventDTO(
                nickname=user.nickname,
                color=color,
                team=cls.get_team(user.client_id),
                profession=cls.get_profession(user.client_id),
                party=cls.get_party(user.client_id),
                activity=cls.room_activities().get(user.client_id),
                bot=cls.room_bot(user),
                role=cls.role_of(user.nickname, user.user_id),
            ).to_json(),
        )

    @classmethod
    def _emit_player_color(cls, user: RoomPlayerDTO, color: str, team: int | None):
        notify(
            "player_color",
            PlayerPresenceEventDTO(
                nickname=user.nickname,
                color=color,
                team=team,
                profession=cls.get_profession(user.client_id),
                party=cls.get_party(user.client_id),
                activity=cls.room_activities().get(user.client_id),
                bot=cls.room_bot(user),
                role=cls.role_of(user.nickname, user.user_id),
            ).to_json(),
        )

    @classmethod
    def _emit_player_team(cls, user: RoomPlayerDTO, team: int | None):
        color = cls.get_color(user.client_id)
        if color is None:
            return
        notify(
            "player_team",
            PlayerPresenceEventDTO(
                nickname=user.nickname,
                color=color,
                team=team,
                profession=cls.get_profession(user.client_id),
                party=cls.get_party(user.client_id),
                activity=cls.room_activities().get(user.client_id),
                bot=cls.room_bot(user),
                role=cls.role_of(user.nickname, user.user_id),
            ).to_json(),
        )

    @classmethod
    def _emit_player_profession(cls, user: RoomPlayerDTO):
        color = cls.get_color(user.client_id)
        if color is None:
            return
        notify(
            "player_profession",
            PlayerPresenceEventDTO(
                nickname=user.nickname,
                color=color,
                team=cls.get_team(user.client_id),
                profession=cls.get_profession(user.client_id),
                party=cls.get_party(user.client_id),
                activity=cls.room_activities().get(user.client_id),
                bot=cls.room_bot(user),
                role=cls.role_of(user.nickname, user.user_id),
            ).to_json(),
        )

    @classmethod
    def _emit_player_activity(
        cls, user: RoomPlayerDTO, activity: PlayerActivity | None
    ):
        color = cls.get_color(user.client_id)
        if color is None:
            return
        notify(
            "player_activity",
            PlayerPresenceEventDTO(
                nickname=user.nickname,
                color=color,
                team=cls.get_team(user.client_id),
                profession=cls.get_profession(user.client_id),
                party=cls.get_party(user.client_id),
                activity=activity,
                bot=cls.room_bot(user),
                role=cls.role_of(user.nickname, user.user_id),
            ).to_json(),
        )

    @classmethod
    def _emit_player_bot(
        cls, user: RoomPlayerDTO, color: str, *, previous_nickname: str
    ):
        notify(
            "player_bot",
            PlayerPresenceEventDTO(
                nickname=user.nickname,
                previous_nickname=previous_nickname,
                color=color,
                team=cls.get_team(user.client_id),
                profession=cls.get_profession(user.client_id),
                party=cls.get_party(user.client_id),
                activity=cls.room_activities().get(user.client_id),
                bot=cls.room_bot(user),
                role=cls.role_of(user.nickname, user.user_id),
            ).to_json(),
        )
