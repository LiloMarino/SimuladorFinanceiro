from collections.abc import Callable
from dataclasses import replace
from datetime import date
from decimal import ROUND_CEILING, Decimal
from functools import partial
from uuid import UUID

from fastapi import HTTPException

from backend.core import repository
from backend.core.decorators.transactional_method import unit_of_work
from backend.core.dto.bank import BankFoundRequest
from backend.core.dto.company import CompanyFoundRequest
from backend.core.dto.fund import FundContributionRequest, FundFoundRequest
from backend.core.dto.player import BotSeatDTO, PlayerDTO
from backend.core.dto.preparation import CompanyIdentityDTO, FundIdentityDTO
from backend.core.dto.simulation import (
    SimulationDTO,
    SimulationSettingsDTO,
    SimulationStatusResponse,
    SimulationSummaryDTO,
)
from backend.core.dto.user import UserDTO
from backend.core.enum import PlayerGrouping, PlayerKind, Profession, VentureKind
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    UnprocessableEntityError,
)
from backend.core.indicators import ensure_indicator_coverage
from backend.core.life_budget import LifeBudget
from backend.core.runtime.realtime import notify
from backend.core.runtime.settings_manager import SettingsManager
from backend.core.runtime.simulation_manager import SimulationManager
from backend.core.runtime.user_manager import UserManager
from backend.core.utils import format_money
from backend.features.candle_challenge.game import candle_game
from backend.features.government import preparation
from backend.features.government.room_preparation import RoomPreparation
from backend.features.realtime.schemas import FoundingSkippedEventDTO
from backend.features.simulation.room_fund_preparation import RoomFundPreparation
from backend.features.simulation.room_venture_preparation import (
    RoomVenturePreparation,
    VentureIdentity,
)
from backend.features.simulation.saved_simulation import is_finished, resume_point
from backend.features.simulation.simulation import Simulation
from backend.features.simulation.simulation_loop import simulation_controller
from backend.features.statistics.goal import goal_on
from backend.features.statistics.report import build_overview_report
from backend.features.statistics.standing import leader_reached_goal
from backend.features.strategy.bots import validate_room_bots
from backend.features.ventures.founding import FIRST_NAV


class SimulationLoader:
    @staticmethod
    def _starting_cash[K](
        settings: SimulationSettingsDTO,
        professions: dict[K, Profession],
        keys: list[K],
        joined: date,
    ) -> dict[K, Decimal]:
        """O caixa inicial de cada jogador pela profissão dele; sem profissões, o da sala vale para todos (mapa vazio)."""
        if not settings.uses_professions:
            return {}
        life = LifeBudget.of(settings)
        return {
            key: life.for_profession(professions[key]).starting_capital(
                settings.starting_cash, joined, settings.end_date
            )
            for key in keys
        }

    @staticmethod
    def _opening_professions[K](
        settings: SimulationSettingsDTO,
        professions: dict[K, Profession],
        keys: list[K],
    ) -> dict[K, Profession]:
        """A profissão com que cada jogador abre o primeiro período; sem profissões, todos são CLT."""
        return {
            key: professions.get(key, Profession.CLT)
            if settings.uses_professions
            else Profession.CLT
            for key in keys
        }

    @staticmethod
    def _by_user[V](people: list[UserDTO], by_client: dict[UUID, V]) -> dict[int, V]:
        """O mapa da sala, por `client_id`, relido por conta: o que as pessoas guardam na partida se chaveia por `user_id`."""
        return {
            u.id: by_client[u.client_id] for u in people if u.client_id in by_client
        }

    @classmethod
    def _ensure_goal_above_room_capital(cls, settings: SimulationSettingsDTO) -> None:
        """A meta passa do maior capital inicial da sala, humanos e bots; abaixo disso alguém vence no primeiro dia."""
        if not (settings.uses_professions and settings.game_type.has_goal):
            return
        players = UserManager.list_active_players()
        capitals = cls._starting_cash(
            settings,
            UserManager.chosen_professions(),
            [p.client_id for p in players],
            settings.start_date,
        )
        richest = max(players, key=lambda p: capitals[p.client_id], default=None)
        if richest is None:
            return
        capital = capitals[richest.client_id]
        if goal_on(settings, settings.start_date) <= capital:
            minimum = format_money(capital.to_integral_value(rounding=ROUND_CEILING))
            raise UnprocessableEntityError(
                f"Meta mínima de {minimum.removesuffix(',00')} por causa de {richest.nickname}."
            )

    @staticmethod
    def _ensure_commissioned_parties(humans: list[UserDTO]) -> None:
        """Conferido ao iniciar: todo Comissionado da sala leva o partido de uma sigla que a partida terá."""
        valid = RoomPreparation.party_abbrs(humans)
        parties = UserManager.chosen_parties()
        stale = [
            p.nickname
            for p in humans
            if UserManager.get_profession(p.client_id) is Profession.COMMISSIONED
            and parties.get(p.client_id) not in valid
        ]
        if stale:
            raise ConflictError(
                f"Escolha de novo o partido do Comissionado: {', '.join(stale)}."
            )

    @classmethod
    def create(cls, settings: SimulationSettingsDTO) -> SimulationDTO:
        """Persiste, instancia e inicia uma nova simulação com quem está na sala."""
        with SimulationManager.starting():
            return cls._create(settings)

    @classmethod
    def _create(cls, settings: SimulationSettingsDTO) -> SimulationDTO:
        ensure_indicator_coverage(settings.start_date)
        in_teams = settings.player_grouping is PlayerGrouping.TEAMS
        # Na aquisição hostil em equipes a equipe nasce das gestoras e o bot joga sem equipe
        if in_teams and not settings.is_takeover_teams:
            UserManager.ensure_teams_ready({})
        humans = UserManager.room_humans()
        RoomPreparation.ensure_ready(humans)
        if settings.uses_professions:
            cls._ensure_commissioned_parties(humans)
        RoomFundPreparation.ensure_ready(
            humans,
            enabled=settings.funds_enabled,
            takeover=settings.is_fund_takeover,
            teams=settings.is_takeover_teams,
        )
        RoomVenturePreparation.ensure_ready(humans, settings)
        # As regras de agora valem para cada bot antes de a partida ser gravada
        validate_room_bots(settings.start_date)
        cls._ensure_goal_above_room_capital(settings)
        bots = UserManager.room_bots()
        # A partida nasce com os jogadores, o depósito e a profissão deles, ou não nasce
        with unit_of_work():
            simulation_id = repository.simulation.create_simulation(settings)
            # As estatais da base viram as estatais da partida, só quando há governo
            if settings.government_enabled:
                repository.state_company.copy_marks(simulation_id)

            # O primeiro tick da Simulation já lê os participantes, que gravam antes dela
            room_colors = UserManager.room_colors()
            room_teams = UserManager.chosen_teams()
            capitals = cls._starting_cash(
                settings,
                UserManager.chosen_professions(),
                list(room_colors),
                settings.start_date,
            )
            # O bot vira jogador da partida aqui, com a vaga e o capital que tinha na sala
            seats = [
                BotSeatDTO(
                    client_id=bot.client_id,
                    nickname=bot.nickname,
                    color=room_colors[bot.client_id],
                    team=room_teams.get(bot.client_id)
                    if in_teams and not settings.is_takeover_teams
                    else None,
                    starting_cash=capitals.get(bot.client_id, settings.starting_cash),
                )
                for bot, _ in bots
            ]
            players = repository.player.open(
                simulation_id,
                cls._by_user(humans, room_colors),
                settings.start_date,
                settings.starting_cash,
                cls._by_user(humans, capitals),
                (
                    RoomFundPreparation.teams(humans)
                    if settings.is_takeover_teams
                    else cls._by_user(humans, room_teams)
                )
                if in_teams
                else None,
                cls._by_user(humans, UserManager.chosen_parties())
                if settings.uses_professions
                else None,
                seats,
            )
            player_by_client = {
                **{u.client_id: players[u.id] for u in humans},
                **repository.player.bot_player_ids(simulation_id),
            }
            repository.profession.open(
                simulation_id,
                {
                    player_by_client[client_id]: profession
                    for client_id, profession in cls._opening_professions(
                        settings, UserManager.chosen_professions(), list(room_colors)
                    ).items()
                },
                settings.start_date,
            )
            # A preparação do lobby vira evento da partida: a sala guarda ids de usuário, o
            # perfil dá a contribuição de cada um e `in_players` leva tudo aos ids dos jogadores
            preparation.record(
                simulation_id,
                settings.start_date,
                [
                    replace(
                        p,
                        contribution=repository.settings.get_party_contribution(
                            p.player_id
                        ),
                    ).in_players(players)
                    for p in RoomPreparation.prepared(humans)
                ],
            )
        RoomPreparation.clear()
        founders = RoomFundPreparation.prepared(humans)
        comanagers = RoomFundPreparation.accepted_comanagers(humans)
        RoomFundPreparation.clear()
        banks = RoomVenturePreparation.prepared(VentureKind.BANK, humans, settings)
        companies = RoomVenturePreparation.prepared(
            VentureKind.COMPANY, humans, settings
        )
        RoomVenturePreparation.clear()
        UserManager.release_bots()
        UserManager.release_saved_colors()
        UserManager.release_room_teams()

        # Da sala para a partida: cada conta passa a ser o jogador dela
        participants = repository.player.participants(simulation_id)
        player_of = {p.user_id: p for p in participants if p.user_id is not None}
        bot_players = {p.client_id: p for p in participants if p.kind is PlayerKind.BOT}
        SimulationManager.clear_simulation()
        SimulationManager.set_simulation_id(simulation_id, players, bot_players)
        sim = Simulation(
            SimulationDTO(id=simulation_id, **settings.model_dump()),
            random_seed=repository.simulation.get_random_seed(simulation_id),
        )
        SimulationManager.register_simulation(sim)
        # Quem escolheu fundar no lobby leva os negócios já no 1º dia
        if settings.funds_enabled:
            cls._found_funds(sim, settings, founders, comanagers, player_of)
        cls._found_banks_and_companies(sim, settings, banks, companies, player_of)
        # Cada bot joga a estratégia dele desde o primeiro pregão que o relógio roda
        for bot, config in bots:
            sim.set_my_strategy(
                bot_players[bot.client_id], config.strategy_key, config.params
            )
        SettingsManager.clear()
        # A partida começa: o desafio da vela do lobby, se rolava, é descartado
        candle_game.abort()
        simulation_controller.start()
        notify(
            "simulation_started",
            SimulationStatusResponse(active=True, simulation=sim.settings).to_json(),
        )
        return sim.settings

    @classmethod
    def _found_funds(
        cls,
        sim: Simulation,
        settings: SimulationSettingsDTO,
        founders: list[tuple[UserDTO, FundIdentityDTO]],
        comanagers: dict[int, list[tuple[UserDTO, Decimal]]],
        player_of: dict[int, PlayerDTO],
    ) -> None:
        """Funda as gestoras preparadas, com as taxas dentro dos tetos da sala e o capital do gestor virando cotas dele."""
        for founder_user, identity in founders:
            founder = player_of[founder_user.id]
            fund = cls._try_found(
                founder,
                VentureKind.FUND,
                identity.name,
                partial(
                    sim.found_fund,
                    founder,
                    FundFoundRequest(
                        name=identity.name,
                        ticker=identity.ticker,
                        management_fee=min(
                            identity.management_fee, settings.fund_max_management_fee
                        ),
                        performance_fee=min(
                            identity.performance_fee, settings.fund_max_performance_fee
                        ),
                        risk_type=identity.risk_type,
                    ),
                ),
            )
            if fund is None:
                continue
            # Os co-gestores combinados no lobby entram ativos, com a parte valendo desde o 1º mês
            for guest_user, share in comanagers.get(founder_user.id, []):
                sim.seat_fund_comanager(fund.id, player_of[guest_user.id].id, share)
            # No modo aquisição hostil toda a carteira do jogador entra na gestora no 1º dia
            cash = sim.get_cash(founder.client_id)
            capital = (
                cash
                if settings.is_fund_takeover
                else min(
                    cash, RoomVenturePreparation.fund_capital_of(identity, settings)
                )
            )
            if capital >= FIRST_NAV:
                sim.contribute_to_fund(
                    founder, fund.id, FundContributionRequest(cash=capital)
                )
            # Em equipes o caixa de cada co-gestor também entra na gestora da equipe e vira cotas dele
            if settings.is_takeover_teams:
                for guest_user, _ in comanagers.get(founder_user.id, []):
                    sim.pool_cash_into_fund(fund.id, player_of[guest_user.id])

    @classmethod
    def _found_banks_and_companies(
        cls,
        sim: Simulation,
        settings: SimulationSettingsDTO,
        banks: list[tuple[UserDTO, VentureIdentity]],
        companies: list[tuple[UserDTO, VentureIdentity]],
        player_of: dict[int, PlayerDTO],
    ) -> None:
        """Funda os bancos e depois as empresas preparadas; o capital sai do caixa de cada dono."""
        for user, identity in banks:
            founder = player_of[user.id]
            request = BankFoundRequest(
                name=identity.name,
                ticker=identity.ticker,
                capital=RoomVenturePreparation.capital_of(
                    VentureKind.BANK, identity, settings
                ),
            )
            cls._try_found(
                founder,
                VentureKind.BANK,
                identity.name,
                partial(sim.found_bank, founder, request),
            )
        for user, identity in companies:
            if not isinstance(identity, CompanyIdentityDTO):
                continue
            founder = player_of[user.id]
            request = CompanyFoundRequest(
                name=identity.name,
                ticker=identity.ticker,
                sector=identity.sector,
                capital=RoomVenturePreparation.capital_of(
                    VentureKind.COMPANY, identity, settings
                ),
            )
            cls._try_found(
                founder,
                VentureKind.COMPANY,
                identity.name,
                partial(sim.found_company, founder, request),
            )

    @staticmethod
    def _try_found[T](
        founder: PlayerDTO, venture: VentureKind, name: str, found: Callable[[], T]
    ) -> T | None:
        """Funda um negócio do lobby. A fundação recusada deixa a partida começar sem ele, e o dono recebe o motivo."""
        try:
            return found()
        except HTTPException as error:
            notify(
                "founding_skipped",
                FoundingSkippedEventDTO(
                    venture=venture, name=name, reason=str(error.detail)
                ).to_json(),
                to=founder.client_id,
            )
            return None

    @classmethod
    def load(cls, summary: SimulationSummaryDTO) -> SimulationDTO:
        """
        Retoma uma simulação existente no dia útil seguinte ao último dia registrado.

        Eventos são a fonte da verdade: um dia sem evento nem snapshot não mudou
        nada persistido, então reprocessar os dias depois do último registro chega
        ao mesmo estado em que o jogador parou.

        Quem está na sala e nunca jogou essa partida entra nela agora, com a cor
        que tem na sala e o depósito inicial datado do último dia processado.
        """
        with SimulationManager.starting():
            return cls._load(summary)

    @classmethod
    def _load(cls, summary: SimulationSummaryDTO) -> SimulationDTO:
        if summary.is_backtest:
            raise UnprocessableEntityError("Backtest não se continua: rode de novo.")
        resume_from = resume_point(summary.id)

        if is_finished(summary.end_date, resume_from):
            raise UnprocessableEntityError(
                "A simulação já chegou na data final e não pode ser continuada."
            )
        overview = build_overview_report([summary.id])
        if leader_reached_goal(overview):
            raise UnprocessableEntityError(
                "Alguém já chegou à meta dessa simulação: ela não pode ser continuada."
            )
        if overview.survivor_nickname is not None:
            raise UnprocessableEntityError(
                "Só restou um jogador ativo nessa simulação: ela não pode ser continuada."
            )
        ensure_indicator_coverage(summary.start_date)

        saved = repository.player.colors(summary.id)
        in_teams = summary.player_grouping is PlayerGrouping.TEAMS
        # Na aquisição hostil em equipes os times são os da largada; quem chega depois joga sem equipe
        if in_teams and not summary.is_takeover_teams:
            UserManager.ensure_teams_ready(repository.player.teams(summary.id))
        # Quem entra agora é gente: os bots da sala são os da partida, que já jogam nela
        people = UserManager.room_humans()
        newcomers = cls._by_user(
            people,
            {
                client_id: color
                for client_id, color in UserManager.room_colors().items()
                if client_id not in saved
            },
        )
        room_teams = (
            cls._by_user(people, UserManager.chosen_teams())
            if in_teams and not summary.is_takeover_teams
            else {}
        )
        room_professions = (
            cls._by_user(people, UserManager.chosen_professions())
            if summary.uses_professions
            else {}
        )
        with unit_of_work():
            joined = repository.player.open(
                summary.id,
                newcomers,
                resume_from or summary.start_date,
                summary.starting_cash,
                cls._starting_cash(
                    summary,
                    room_professions,
                    list(newcomers),
                    resume_from or summary.start_date,
                ),
                {
                    user_id: room_teams[user_id]
                    for user_id in newcomers
                    if user_id in room_teams
                }
                if in_teams
                else None,
                {
                    user_id: party
                    for user_id, party in cls._by_user(
                        people, UserManager.chosen_parties()
                    ).items()
                    if user_id in newcomers
                }
                if summary.uses_professions
                else None,
            )
            repository.profession.open(
                summary.id,
                {
                    joined[user_id]: profession
                    for user_id, profession in cls._opening_professions(
                        summary, room_professions, list(newcomers)
                    ).items()
                },
                resume_from or summary.start_date,
            )
            # A partida que não fechou direito deixa reservas de ordens que já não existem
            repository.event.insert_many(
                [*repository.event.get_held_reserves(summary.id)]
            )
        RoomPreparation.clear()
        RoomFundPreparation.clear()
        RoomVenturePreparation.clear()
        UserManager.release_bots()
        UserManager.release_saved_colors()
        UserManager.release_room_teams()

        # O registro das estratégias volta ao último dia processado, como os eventos
        if resume_from is not None:
            repository.strategy.rewind(summary.id, resume_from)
            repository.house_report.rewind(summary.id, resume_from)

        SimulationManager.clear_simulation()
        # Os bots da partida salva seguem os mesmos jogadores de quando ela parou
        SimulationManager.set_simulation_id(
            summary.id,
            repository.player.ids(summary.id),
            {bot.client_id: bot for _, bot in repository.player.bots([summary.id])},
        )
        sim = Simulation(
            SimulationDTO.model_validate(
                summary.model_dump(include=set(SimulationDTO.model_fields))
            ),
            resume_from=resume_from,
            random_seed=repository.simulation.get_random_seed(summary.id),
        )
        repository.simulation.touch_last_simulated(summary.id)
        SimulationManager.register_simulation(sim)
        SettingsManager.clear()
        # A partida começa: o desafio da vela do lobby, se rolava, é descartado
        candle_game.abort()
        simulation_controller.start()
        notify(
            "simulation_started",
            SimulationStatusResponse(active=True, simulation=sim.settings).to_json(),
        )
        return sim.settings
