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
from backend.core.dto.player import PlayerDTO
from backend.core.dto.presence import PlayerPresenceEventDTO, PlayerRemovedEventDTO
from backend.core.dto.strategy import StrategyParamValue
from backend.core.dto.user import UserDTO
from backend.core.enum import PlayerActivity, PlayerGrouping, Profession
from backend.core.exceptions import NoActiveSimulationError
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    LockedError,
    NotFoundError,
    UnprocessableEntityError,
)
from backend.core.player_colors import MAX_PLAYERS, PLAYER_COLORS, first_free_color
from backend.core.professions import (
    available_bot_professions,
    available_professions,
    is_party_bound,
)
from backend.core.runtime.realtime_broker_manager import RealtimeBrokerManager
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

    user: UserDTO
    config: BotConfig
    color: str
    team: int | None
    profession: Profession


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
    - Manter os bots da sala: jogadores sem pessoa por trás, que moram em `_active_players`
      como os demais e saem dela na largada
    """

    # 🔹 Apenas players autenticados (presença)
    _active_players: ClassVar[dict[UUID, UserDTO]] = {}

    # 🔹 Cor de cada player da sala (user_id -> chave da paleta); a sala não repete cor
    _colors: ClassVar[dict[int, str]] = {}

    # 🔹 Cores guardadas da partida salva selecionada, inclusive de quem está ausente:
    # quem participou fica travado nelas e ninguém mais toma essas cores
    _saved_colors: ClassVar[dict[int, str]] = {}

    # 🔹 Equipe de cada player da sala (user_id -> 1..10); só existe no modo em equipes e
    # sobrevive à desconexão, para quem recarrega a página voltar para a mesma equipe
    _teams: ClassVar[dict[int, int]] = {}

    # 🔹 Equipes guardadas da partida salva selecionada: quem já jogou fica travado nelas
    _saved_teams: ClassVar[dict[int, int]] = {}

    # 🔹 Profissão de cada player da sala (user_id -> profissão); quem não escolheu é CLT e o
    # bot recebe uma sorteada ao entrar. Só vale na sala com profissões, mas fica guardada
    _professions: ClassVar[dict[int, Profession]] = {}

    # 🔹 Profissões guardadas da partida salva selecionada: quem já jogou fica travado nelas
    _saved_professions: ClassVar[dict[int, Profession]] = {}

    # 🔹 Partido (sigla) que cada Comissionado da sala escolheu; só vale para a profissão presa a partido
    _parties: ClassVar[dict[int, str]] = {}

    # 🔹 Partidos guardados da partida salva selecionada: quem já jogou fica travado neles
    _saved_parties: ClassVar[dict[int, str]] = {}

    # 🔹 O que cada aba aberta do player está fazendo (client_id -> sid -> (ordem do aviso, atividade));
    # só memória. O selo da sala é o da aba mais relevante: aba à vista ganha de ausente, e entre
    # as à vista vale o aviso mais recente
    _activities: ClassVar[dict[UUID, dict[str, tuple[int, PlayerActivity | None]]]] = {}
    _activity_order = count()

    # 🔹 Os bots da sala (client_id -> estratégia); o usuário do bot está em `_active_players`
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
            color = cls._colors.pop(player.id, None) if player else None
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
        if match_colors is not None and user.id not in match_colors:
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
                color = match_colors[user.id]
            elif user.id in cls._saved_colors:
                color = cls._saved_colors[user.id]
            else:
                color = cls._free_color()

            cls._active_players[client_id] = user
            cls._colors[user.id] = color

            # Na sala sem partida selecionada a profissão é a do perfil; a partida salva traz a dela
            if match_colors is None and user.id not in cls._saved_professions:
                remembered = repository.settings.get_profession(user.id)
                if remembered is not None:
                    cls._professions.setdefault(user.id, remembered)
                party = repository.settings.get_party_choice(user.id)
                if party is not None:
                    cls._parties.setdefault(user.id, party)

        cls._emit_player_join(user, color)
        return user

    @classmethod
    def player_logout(cls, client_id: UUID):
        with cls._lock:
            # Remove presença ativa (se existir)
            user = cls._active_players.pop(client_id, None)
            color = cls._colors.pop(user.id, None) if user else None
            cls._activities.pop(client_id, None)

        # Limpa caches da simulação (se houver simulação ativa)
        try:
            sim = SimulationManager.get_active_simulation()
            sim.clear_user_cache(client_id)
        except NoActiveSimulationError:
            pass

        # Emite evento de saída se o usuário estava ativo
        if user and color:
            cls._emit_player_exit(user, color)

        # Limpa cache lazy (força sessão a virar "guest")
        cls._client_user_cache.pop(client_id, None)

        logger.info("Usuário saiu (logout): client_id=%s", client_id)

    @classmethod
    def remove_player(cls, nickname: str) -> None:
        """
        O host tira uma pessoa da sala, no lobby. Sai pelo caminho do logout (a vaga e a
        cor ficam livres na hora) e o próprio jogador é avisado para encerrar a sessão.
        O usuário e o histórico dele ficam: só a presença na sala acaba.
        """
        if SimulationManager.has_active_simulation():
            raise ConflictError(
                "A partida já começou: só dá para remover alguém no lobby."
            )
        if nickname == app_toml.host.nickname:
            raise ConflictError("O host não se remove da sala.")

        with cls._lock:
            client_id = next(
                (
                    cid
                    for cid, p in cls._active_players.items()
                    if cid not in cls._bots and p.nickname == nickname
                ),
                None,
            )
        if client_id is None:
            raise NotFoundError("Esse jogador não está na sala.")

        cls.player_logout(client_id)
        cls._emit_player_removed(nickname, client_id)

    @classmethod
    def is_pending_join(cls, user: UserDTO) -> bool:
        """Há partida em andamento e `user` não joga nela: precisa escolher uma cor em join_match."""
        match_colors = cls._match_colors()
        return match_colors is not None and user.id not in match_colors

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
            if user.id in colors:
                raise ConflictError("Você já faz parte da partida.")
            if len(colors) >= MAX_PLAYERS:
                raise LockedError(cls._match_full())

            owner_id = next((uid for uid, c in colors.items() if c == color), None)
            if owner_id is not None:
                owner = next(
                    p.nickname
                    for p in repository.player.participants(simulation_id)
                    if p.user_id == owner_id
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
            cls._active_players[client_id] = user
            cls._colors[user.id] = color

        # Depósito e snapshot do dia: o motor tem o próprio lock, fora do nosso
        sim.add_player(cls.player_of(user, created[user.id]), starting_cash)
        cls._emit_player_join(user, color)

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
        """O jogador do player na partida ativa; a conta de gestora resolve pelo mapa das gestoras."""
        fund_player = SimulationManager.find_fund_player(client_id)
        if fund_player is not None:
            return fund_player
        return SimulationManager.get_player_id(cls.get_user_id(client_id))

    @classmethod
    def get_player(cls, client_id: UUID) -> PlayerDTO | None:
        """O jogador da pessoa ou do bot na partida ativa; None quando a conta não joga nela."""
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
            is_bot=user.is_bot,
        )

    @classmethod
    def list_active_players(cls) -> list[UserDTO]:
        with cls._lock:
            return list(cls._active_players.values())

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
    def room_activities(cls) -> dict[int, PlayerActivity | None]:
        """Atividade de cada player da sala, por user_id; nulo é "Online"."""
        with cls._lock:
            return {
                player.id: cls._resolve_activity(cls._activities.get(client_id))
                for client_id, player in cls._active_players.items()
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
    def get_color(cls, user_id: int) -> str | None:
        """Cor na sala; quem saiu no meio da partida mantém a da partida."""
        with cls._lock:
            color = cls._colors.get(user_id)
        if color is None:
            color = (cls._match_colors() or {}).get(user_id)
        return color

    @classmethod
    def get_player_color(cls, player_id: int) -> str | None:
        """Cor do jogador na partida em andamento; None sem partida e para quem não tem cor, como a gestora."""
        simulation_id = SimulationManager.find_active_simulation_id()
        if simulation_id is None:
            return None
        return repository.player.player_colors(simulation_id).get(player_id)

    @classmethod
    def room_colors(cls) -> dict[int, str]:
        """Cor de cada player da sala, por user_id."""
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

            if player.id in cls._saved_colors:
                raise ConflictError("Sua cor é a da partida selecionada.")

            if cls._colors.get(player.id) == color:
                return

            owner = next(
                (
                    p.nickname
                    for p in cls._active_players.values()
                    if cls._colors.get(p.id) == color
                ),
                None,
            )
            if owner is not None:
                raise ConflictError(f"{owner} pegou essa cor antes.")

            if color in cls._saved_colors.values():
                raise ConflictError("Essa cor é de um jogador da partida selecionada.")

            cls._colors[player.id] = color

        cls._emit_player_color(player, color, cls.get_team(player.id))

    @classmethod
    def apply_saved_colors(
        cls,
        colors: dict[int, str],
        teams: dict[int, int] | None = None,
        bots: list[tuple[UserDTO, BotConfig]] | None = None,
        professions: dict[int, Profession] | None = None,
        parties: dict[int, str] | None = None,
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
                    if p.client_id not in cls._bots
                )
            ]
            if clash:
                raise ConflictError(
                    f"Já tem um jogador na sala com o nome de um bot da partida: {', '.join(clash)}."
                )

            left = cls._take_out_bots(park=True)
            newcomers = [p for p in cls._active_players.values() if p.id not in colors]

            before = dict(cls._colors)
            cls._saved_colors = dict(colors)
            cls._saved_teams = dict(teams or {})
            cls._saved_professions = dict(professions or {})
            cls._saved_parties = dict(parties or {})
            for player in cls._active_players.values():
                if player.id in colors:
                    cls._colors[player.id] = colors[player.id]
                if player.id in cls._saved_teams:
                    cls._teams[player.id] = cls._saved_teams[player.id]
                if player.id in cls._saved_professions:
                    cls._professions[player.id] = cls._saved_professions[player.id]
                if player.id in cls._saved_parties:
                    cls._parties[player.id] = cls._saved_parties[player.id]

            # Cores guardadas valem para quem jogou; as dos ausentes ficam reservadas
            taken = set(colors.values())
            for player in newcomers:
                mine = cls._colors[player.id]
                if mine in taken:
                    mine = first_free_color(taken | set(cls._colors.values()))
                    cls._colors[player.id] = mine
                taken.add(mine)

            changed = [
                (p, cls._colors[p.id])
                for p in cls._active_players.values()
                if before.get(p.id) != cls._colors[p.id]
            ]
            # A partida salva em equipes manda: fora dela ninguém tem equipe
            in_teams = bool(teams)
            effective = {
                p.id: cls._teams.get(p.id) if in_teams else None
                for p in cls._active_players.values()
            }
            players = list(cls._active_players.values())

            for bot, config in saved_bots:
                cls._active_players[bot.client_id] = bot
                cls._colors[bot.id] = colors[bot.id]
                cls._bots[bot.client_id] = replace(config, locked=True)
                if bot.id in cls._saved_teams:
                    cls._teams[bot.id] = cls._saved_teams[bot.id]
                cls._professions[bot.id] = cls._saved_professions.get(
                    bot.id, Profession.CLT
                )

        for user, color, info in left:
            cls._emit_player_exit(user, color, info)
        for player, color in changed:
            cls._emit_player_color(player, color, effective[player.id])
        for player in players:
            cls._emit_player_team(player, effective[player.id])
            if player.id in cls._saved_professions:
                cls._emit_player_profession(player)
        for bot, _ in saved_bots:
            cls._emit_player_join(bot, colors[bot.id])

    @classmethod
    def room_overflow(cls, colors: dict[int, str]) -> list[str]:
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
            restored, dropped = cls._restore_parked_bots()

        for user, color, info in left:
            cls._emit_player_exit(user, color, info)
        for user in restored:
            cls._emit_player_join(user, cls._colors[user.id])
        for user in dropped:
            repository.user.delete_user(user.id)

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
    def get_team(cls, user_id: int) -> int | None:
        """Equipe na sala; na partida em andamento vale a gravada nela. `None` fora do modo em equipes."""
        if cls.grouping() is not PlayerGrouping.TEAMS:
            return None
        match_teams = cls._match_teams()
        if match_teams is not None:
            return match_teams.get(user_id)
        with cls._lock:
            return cls._teams.get(user_id)

    @classmethod
    def room_teams(cls) -> dict[int, int]:
        """Equipe de cada player presente na sala, por user_id; vazio fora do modo em equipes e na aquisição hostil, onde a equipe é a gestora."""
        if cls.grouping() is not PlayerGrouping.TEAMS or cls.takeover_teams():
            return {}
        return cls.chosen_teams()

    @classmethod
    def chosen_teams(cls) -> dict[int, int]:
        """Equipes que a sala escolheu, valham ou não para o agrupamento vigente (o host decide ao iniciar)."""
        with cls._lock:
            return {
                p.id: cls._teams[p.id]
                for p in cls._active_players.values()
                if p.id in cls._teams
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

            if player.id in cls._saved_teams:
                raise ConflictError("Sua equipe é a da partida selecionada.")

            if cls._teams.get(player.id) == team:
                return

            cls._teams[player.id] = team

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
    def get_profession(cls, user_id: int) -> Profession | None:
        """Profissão na sala; na partida em andamento vale a gravada nela. `None` fora do modo de profissões."""
        if not cls.uses_professions():
            return None
        if SimulationManager.has_active_simulation():
            return repository.profession.current_by_user(
                SimulationManager.get_active_simulation_id()
            )[user_id]
        with cls._lock:
            return cls._usable(cls._professions.get(user_id, Profession.CLT))

    @classmethod
    def get_party(cls, user_id: int) -> str | None:
        """A sigla do partido do Comissionado; nula para quem tem outra profissão ou ainda não escolheu."""
        profession = cls.get_profession(user_id)
        if profession is None or not is_party_bound(profession):
            return None
        if SimulationManager.has_active_simulation():
            return repository.player.parties(
                SimulationManager.get_active_simulation_id()
            ).get(user_id)
        with cls._lock:
            return cls._parties.get(user_id)

    @classmethod
    def chosen_parties(cls) -> dict[int, str]:
        """O partido de cada Comissionado da sala, por user_id; quem tem outra profissão não entra."""
        with cls._lock:
            return {
                p.id: cls._parties[p.id]
                for p in cls._active_players.values()
                if p.id in cls._parties
                and is_party_bound(
                    cls._usable(cls._professions.get(p.id, Profession.CLT))
                )
            }

    @classmethod
    def room_parties(cls) -> dict[int, str]:
        """O partido de cada Comissionado presente na sala, por user_id; vazio fora do modo de profissões."""
        if not cls.uses_professions():
            return {}
        return cls.chosen_parties()

    @classmethod
    def room_professions(cls) -> dict[int, Profession]:
        """Profissão de cada player presente na sala, por user_id; vazio fora do modo de profissões."""
        if not cls.uses_professions():
            return {}
        return cls.chosen_professions()

    @classmethod
    def chosen_professions(cls) -> dict[int, Profession]:
        """Profissões que a sala escolheu, valham ou não para o modo vigente (o host decide ao iniciar)."""
        with cls._lock:
            return {
                p.id: cls._usable(cls._professions.get(p.id, Profession.CLT))
                for p in cls._active_players.values()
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
            if player is None:
                raise NotFoundError("Você não está na sala.")

            if player.id in cls._saved_professions:
                raise ConflictError("Sua profissão é a da partida selecionada.")

            repository.settings.set_profession(player.id, profession)
            # Só a profissão presa a partido guarda sigla; as demais saem sem ela
            repository.settings.set_party_choice(player.id, party if bound else None)
            unchanged = cls._professions.get(
                player.id, Profession.CLT
            ) == profession and cls._parties.get(player.id) == (
                party if bound else None
            )
            if bound and party is not None:
                cls._parties[player.id] = party
            else:
                cls._parties.pop(player.id, None)
            if unchanged:
                return

            cls._professions[player.id] = profession

        cls._emit_player_profession(player)

    @classmethod
    def replace_profession(cls, client_id: UUID, profession: Profession) -> None:
        """
        A troca de profissão com a partida em andamento, depois de a partida a gravar:
        a sala passa a ler a nova profissão do jogador. Vale para quem já está na
        partida; o caminho do lobby é `set_profession`.
        """
        user = cls.get_user(client_id)
        if user is None:
            return
        with cls._lock:
            cls._professions[user.id] = profession
            if user.id in cls._saved_professions:
                cls._saved_professions[user.id] = profession
        cls._emit_player_profession(user)

    @classmethod
    def distribute_teams(cls) -> None:
        """
        Põe cada player sem equipe na equipe com menos gente. Sem equipes formadas, abre
        as duas primeiras; com uma só, abre mais uma para a partida poder começar.
        """
        cls._ensure_teams_editable()

        placed: list[tuple[UserDTO, int]] = []
        with cls._lock:
            missing = [
                p for p in cls._active_players.values() if p.id not in cls._teams
            ]
            counts = Counter(
                cls._teams[p.id]
                for p in cls._active_players.values()
                if p.id in cls._teams
            )
            pool = sorted(counts)
            for team in range(1, TEAM_COUNT + 1):
                if len(pool) >= MIN_TEAMS:
                    break
                if team not in counts:
                    pool.append(team)

            for player in missing:
                team = min(pool, key=lambda t: (counts[t], t))
                cls._teams[player.id] = team
                counts[team] += 1
                placed.append((player, team))

        for player, team in placed:
            cls._emit_player_team(player, team)

    @classmethod
    def reset_teams(cls) -> None:
        """Mudar o agrupamento da sala desfaz as equipes: nada foi jogado ainda."""
        with cls._lock:
            affected = [p for p in cls._active_players.values() if p.id in cls._teams]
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
                if player.is_bot:
                    continue
                remembered = repository.settings.get_profession(player.id)
                if remembered is not None:
                    cls._professions[player.id] = remembered
                party = repository.settings.get_party_choice(player.id)
                if party is not None:
                    cls._parties[player.id] = party

    @classmethod
    def ensure_teams_ready(cls, saved_teams: dict[int, int]) -> None:
        """
        Conferido ao iniciar em equipes: todo mundo na sala tem equipe (quem já jogou a
        partida salva traz a dela) e a partida tem pelo menos duas.
        """
        with cls._lock:
            teams = {
                p.nickname: saved_teams.get(p.id, cls._teams.get(p.id))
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
    def _match_teams(cls) -> dict[int, int] | None:
        """Equipes dos participantes da partida em andamento; `None` sem partida."""
        if not SimulationManager.has_active_simulation():
            return None
        return repository.player.teams(SimulationManager.get_active_simulation_id())

    @classmethod
    def _match_colors(cls) -> dict[int, str] | None:
        """Cores dos participantes da partida em andamento; `None` sem partida."""
        if not SimulationManager.has_active_simulation():
            return None
        return repository.player.colors(SimulationManager.get_active_simulation_id())

    @classmethod
    def _overflow(cls, colors: dict[int, str]) -> list[str]:
        """
        O chamador segura o `_lock`: ausentes da partida ocupam vaga, então novatos passam
        do teto. Bots não contam: os de partida nova ficam guardados na seleção.
        """
        newcomers = [
            p.nickname
            for p in cls._active_players.values()
            if p.id not in colors and p.client_id not in cls._bots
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
            absent = sum(
                1 for user_id in cls._saved_colors if user_id not in cls._colors
            )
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
    ) -> UserDTO:
        """
        Põe na sala um bot novo: um usuário próprio, com a estratégia e a cor (a próxima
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

        cls._client_user_cache[bot.client_id] = bot
        cls._emit_player_join(bot, chosen)
        return bot

    @classmethod
    def add_bots(cls, bots: list[tuple[str, BotConfig]]) -> list[UserDTO]:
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

        created: list[tuple[UserDTO, str]] = []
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
            cls._client_user_cache[bot.client_id] = bot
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
    ) -> UserDTO:
        """O chamador segura o `_lock` e já conferiu vaga, nome e cor. `profession_pool` vem pronto quando o chamador cria vários bots."""
        bot = repository.user.create_user(uuid4(), nickname, is_bot=True)
        cls._active_players[bot.client_id] = bot
        cls._colors[bot.id] = color
        cls._bots[bot.client_id] = config
        # A profissão do bot é a escolhida ou sai no sorteio de quando ele entra, e fica com ele
        cls._professions[bot.id] = config.profession or random.choice(
            profession_pool
            if profession_pool is not None
            else cls._bot_profession_pool()
        )
        if team is not None:
            cls._teams[bot.id] = team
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
                cls._claim_color(color, owner_id=bot.id)
                if color
                else cls._colors[bot.id]
            )
            if new_nickname != bot.nickname:
                bot = repository.user.rename(bot.id, new_nickname)
            cls._active_players[client_id] = bot
            cls._colors[bot.id] = chosen
            cls._bots[client_id] = config
            if config.profession is not None:
                cls._professions[bot.id] = config.profession
            if team is not None:
                cls._teams[bot.id] = team

        cls._client_user_cache[client_id] = bot
        cls._emit_player_bot(bot, chosen, previous_nickname=nickname)

    @classmethod
    def remove_bot(cls, nickname: str) -> None:
        """Tira o bot da sala e apaga o usuário dele: a vaga e a cor ficam livres."""
        with cls._lock:
            client_id, bot = cls._editable_bot(nickname)
            color = cls._colors.pop(bot.id)
            # O evento de saída leva a estratégia que o bot tinha
            info = cls.room_bot(bot)
            del cls._active_players[client_id]
            del cls._bots[client_id]
            cls._teams.pop(bot.id, None)
            cls._professions.pop(bot.id, None)
            cls._activities.pop(client_id, None)

        repository.user.delete_user(bot.id)
        cls._client_user_cache.pop(client_id, None)
        cls._emit_player_exit(bot, color, info)

    @classmethod
    def room_bots(cls) -> list[tuple[UserDTO, BotConfig]]:
        """Os bots da sala com a estratégia de cada um."""
        with cls._lock:
            return [
                (p, cls._bots[client_id])
                for client_id, p in cls._active_players.items()
                if client_id in cls._bots
            ]

    @classmethod
    def room_bot(cls, user: UserDTO) -> RoomBotDTO | None:
        """O bot como a lista da sala o mostra; nulo para quem é pessoa."""
        config = cls._bots.get(user.client_id)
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
            abandoned = list(cls._parked_bots.values())
            cls._parked_bots.clear()

        for parked in abandoned:
            repository.user.delete_user(parked.user.id)

    @classmethod
    def has_room_name(cls, nickname: str) -> bool:
        """Há alguém na sala com esse nome, bot ou pessoa."""
        with cls._lock:
            return cls._name_in_room(nickname)

    @classmethod
    def _take_out_bots(
        cls, *, park: bool
    ) -> list[tuple[UserDTO, str, RoomBotDTO | None]]:
        """
        O chamador segura o `_lock`: tira os bots da sala. Os de partida nova ficam
        guardados com `park`; os da partida salva nunca ficam.
        """
        left: list[tuple[UserDTO, str, RoomBotDTO | None]] = []
        for client_id in list(cls._bots):
            bot = cls._active_players[client_id]
            info = cls.room_bot(bot)
            config = cls._bots.pop(client_id)
            del cls._active_players[client_id]
            color = cls._colors.pop(bot.id)
            team = cls._teams.pop(bot.id, None)
            profession = cls._professions.pop(bot.id, Profession.CLT)
            cls._activities.pop(client_id, None)
            left.append((bot, color, info))
            if park and not config.locked:
                cls._parked_bots[client_id] = ParkedBot(
                    bot, config, color, team, profession
                )
        return left

    @classmethod
    def _restore_parked_bots(cls) -> tuple[list[UserDTO], list[UserDTO]]:
        """
        O chamador segura o `_lock`: devolve à sala os bots guardados, na cor deles ou,
        se alguém a pegou, na primeira livre. O que não cabe mais sai (segundo valor).
        """
        restored: list[UserDTO] = []
        dropped: list[UserDTO] = []
        for client_id, parked in list(cls._parked_bots.items()):
            del cls._parked_bots[client_id]
            if len(cls._active_players) >= MAX_PLAYERS:
                dropped.append(parked.user)
                continue
            taken = set(cls._colors.values())
            color = (
                parked.color if parked.color not in taken else first_free_color(taken)
            )
            cls._active_players[client_id] = parked.user
            cls._colors[parked.user.id] = color
            cls._bots[client_id] = parked.config
            if parked.team is not None:
                cls._teams[parked.user.id] = parked.team
            cls._professions[parked.user.id] = parked.profession
            restored.append(parked.user)
        return restored, dropped

    @classmethod
    def _editable_bot(cls, nickname: str) -> tuple[UUID, UserDTO]:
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
    def _claim_color(cls, color: str | None, owner_id: int | None = None) -> str:
        """O chamador segura o `_lock`: a cor pedida se está livre (a do próprio dono vale), ou a próxima livre."""
        if color is None:
            return cls._free_color()
        if color not in PLAYER_COLORS:
            raise UnprocessableEntityError("Essa cor não existe na paleta.")
        owner = next(
            (
                p.nickname
                for p in cls._active_players.values()
                if p.id != owner_id and cls._colors.get(p.id) == color
            ),
            None,
        )
        if owner is not None:
            raise ConflictError(f"{owner} pegou essa cor antes.")
        return color

    @classmethod
    def _people_count(cls) -> int:
        """O chamador segura o `_lock`: quem está na sala sem ser bot."""
        return sum(1 for client_id in cls._active_players if client_id not in cls._bots)

    # =========================
    # Eventos
    # =========================

    @classmethod
    def _emit_player_join(
        cls,
        user: UserDTO,
        color: str,
        activities: dict[int, PlayerActivity | None] | None = None,
    ):
        """`activities` vem pronto quando o chamador anuncia vários jogadores de uma vez."""
        if activities is None:
            activities = cls.room_activities()
        logger.info("Jogador entrou na partida: %s", user.nickname)
        RealtimeBrokerManager.get_broker().notify(
            "player_join",
            PlayerPresenceEventDTO(
                nickname=user.nickname,
                color=color,
                team=cls.get_team(user.id),
                profession=cls.get_profession(user.id),
                party=cls.get_party(user.id),
                activity=activities.get(user.id),
                bot=cls.room_bot(user),
            ).to_json(),
        )

    @classmethod
    def _emit_player_exit(
        cls, user: UserDTO, color: str, bot: RoomBotDTO | None = None
    ):
        logger.info("Jogador saiu da partida: %s", user.nickname)
        RealtimeBrokerManager.get_broker().notify(
            "player_exit",
            PlayerPresenceEventDTO(
                nickname=user.nickname, color=color, bot=bot
            ).to_json(),
        )

    @classmethod
    def _emit_player_removed(cls, nickname: str, client_id: UUID):
        logger.info("Jogador removido da sala pelo host: %s", nickname)
        RealtimeBrokerManager.get_broker().notify(
            "player_removed",
            PlayerRemovedEventDTO(nickname=nickname).to_json(),
            to=client_id,
        )

    @classmethod
    def _emit_player_color(cls, user: UserDTO, color: str, team: int | None):
        RealtimeBrokerManager.get_broker().notify(
            "player_color",
            PlayerPresenceEventDTO(
                nickname=user.nickname,
                color=color,
                team=team,
                profession=cls.get_profession(user.id),
                party=cls.get_party(user.id),
                activity=cls.room_activities().get(user.id),
                bot=cls.room_bot(user),
            ).to_json(),
        )

    @classmethod
    def _emit_player_team(cls, user: UserDTO, team: int | None):
        color = cls.get_color(user.id)
        if color is None:
            return
        RealtimeBrokerManager.get_broker().notify(
            "player_team",
            PlayerPresenceEventDTO(
                nickname=user.nickname,
                color=color,
                team=team,
                profession=cls.get_profession(user.id),
                party=cls.get_party(user.id),
                activity=cls.room_activities().get(user.id),
                bot=cls.room_bot(user),
            ).to_json(),
        )

    @classmethod
    def _emit_player_profession(cls, user: UserDTO):
        color = cls.get_color(user.id)
        if color is None:
            return
        RealtimeBrokerManager.get_broker().notify(
            "player_profession",
            PlayerPresenceEventDTO(
                nickname=user.nickname,
                color=color,
                team=cls.get_team(user.id),
                profession=cls.get_profession(user.id),
                party=cls.get_party(user.id),
                activity=cls.room_activities().get(user.id),
                bot=cls.room_bot(user),
            ).to_json(),
        )

    @classmethod
    def _emit_player_activity(cls, user: UserDTO, activity: PlayerActivity | None):
        color = cls.get_color(user.id)
        if color is None:
            return
        RealtimeBrokerManager.get_broker().notify(
            "player_activity",
            PlayerPresenceEventDTO(
                nickname=user.nickname,
                color=color,
                team=cls.get_team(user.id),
                profession=cls.get_profession(user.id),
                party=cls.get_party(user.id),
                activity=activity,
                bot=cls.room_bot(user),
            ).to_json(),
        )

    @classmethod
    def _emit_player_bot(cls, user: UserDTO, color: str, *, previous_nickname: str):
        RealtimeBrokerManager.get_broker().notify(
            "player_bot",
            PlayerPresenceEventDTO(
                nickname=user.nickname,
                previous_nickname=previous_nickname,
                color=color,
                team=cls.get_team(user.id),
                profession=cls.get_profession(user.id),
                party=cls.get_party(user.id),
                activity=cls.room_activities().get(user.id),
                bot=cls.room_bot(user),
            ).to_json(),
        )
