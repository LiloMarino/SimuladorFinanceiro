"""
O que cada jogador fez na política da partida, lido do replay dos eventos de governo.
As conquistas de Governo & Política consultam estes fatos; o replay roda uma vez por
pregão avaliado, para todos os jogadores.
"""

from dataclasses import dataclass, field, replace
from datetime import date
from decimal import Decimal
from typing import Any

from backend.core import repository
from backend.core.enum import GovernmentEventType as Event
from backend.core.enum import MeasureKind, MeasureStatus, Profession
from backend.features.government import house, presidency
from backend.features.government.state import GovernmentState, apply

# A aprovação média do mandato que conta como "amado pelo povo"
BELOVED_APPROVAL = 70
# Um mandato tem 4 anos: 48 fechamentos mensais das contas públicas
TERM_MONTHS = 48
# A queda da dívida bruta, em fração do PIB, que a "herança bendita" exige entre a posse e o fim do mandato
DEBT_DROP = Decimal("0.20")


@dataclass(frozen=True)
class GovernmentFacts:
    """Os marcos políticos de um jogador na partida."""

    took_office: bool = False
    re_elected: bool = False
    founded_party: bool = False
    house_majority: bool = False
    promises_kept: bool = False
    survived_impeachment: bool = False
    was_impeached: bool = False
    beloved_term: bool = False
    # Terminou um mandato seu com a dívida bruta 20 pontos do PIB abaixo da posse
    debt_cut_term: bool = False
    # Fechou todos os anos de um mandato seu com superávit primário
    surplus_term: bool = False
    # Os códigos das estatais cuja fundação o jogador propôs e o Congresso aprovou
    founded_state_tickers: tuple[str, ...] = ()
    # A maior sequência de meses como Comissionado com o partido no poder ou na base
    aligned_commissioned_months: int = 0


@dataclass
class _Term:
    """O mandato em curso: quem tomou posse, a dívida bruta na posse e os fechamentos de mês desde então."""

    owner: int | None = None
    start_debt: Decimal | None = None
    # O fim do mês e o resultado primário de cada fechamento
    months: list[tuple[date, Decimal]] = field(default_factory=list)


def _surplus_every_year(months: list[tuple[date, Decimal]]) -> bool:
    """Cada ano do mandato, mês a mês, soma resultado primário positivo."""
    by_year: dict[int, Decimal] = {}
    for month_end, primary in months:
        by_year[month_end.year] = by_year.get(month_end.year, Decimal(0)) + primary
    return all(total > 0 for total in by_year.values())


def government_facts(simulation_id: int) -> dict[int, GovernmentFacts]:
    """Os marcos de cada jogador que apareceu num evento de governo da partida."""
    state = GovernmentState()
    facts: dict[int, GovernmentFacts] = {}

    def mark(player_id: int | None, **fields: Any) -> None:
        if player_id is not None:
            facts[player_id] = replace(
                facts.get(player_id, GovernmentFacts()), **fields
            )

    term_in_course = _Term()
    last_debt: Decimal | None = None
    # O alinhamento dos Comissionados só precisa dos dados do jogador quando há fechamento de mês
    commissioned: _CommissionedTrack | None = None

    for event in repository.government.get_events(simulation_id):
        # Cada evento traz o payload que o seu tipo declara em event_payloads
        payload: Any = event.payload
        term = state.term
        president = term.president_id if term else None
        match event.event_type:
            case Event.PARTY_FOUNDED:
                mark(payload["founder_id"], founded_party=True)
            case Event.TERM_STARTED:
                # Na saída normal, o presidente que sai é medido pela aprovação do mandato inteiro
                if (
                    president is not None
                    and presidency.average_approval(state.approvals) >= BELOVED_APPROVAL
                ):
                    mark(president, beloved_term=True)
                term_in_course = _Term(payload["president_id"], last_debt)
                mark(payload["president_id"], took_office=True)
                if payload["consecutive"] >= 2:
                    mark(payload["president_id"], re_elected=True)
            case Event.IMPEACHED:
                mark(president, was_impeached=True)
                mark(payload["successor_id"], took_office=True)
            case Event.IMPEACHMENT_VOTED:
                if not payload["approved"]:
                    mark(president, survived_impeachment=True)
            case Event.PROMISES_SETTLED:
                items = payload["items"]
                if (
                    not payload["impeached"]
                    and items
                    and all(Decimal(str(item["done"])) >= 1 for item in items)
                ):
                    mark(president, promises_kept=True)
            case Event.BUDGET_MEASURED:
                month_end = date.fromisoformat(payload["month"])
                last_debt = Decimal(payload["debt"])
                term_in_course.months.append((month_end, Decimal(payload["primary"])))
                # O mandato fecha com o 48º mês, sob quem tomou posse nele
                if (
                    len(term_in_course.months) == TERM_MONTHS
                    and term_in_course.owner is not None
                    and term_in_course.owner == president
                ):
                    if (
                        term_in_course.start_debt is not None
                        and last_debt <= term_in_course.start_debt - DEBT_DROP
                    ):
                        mark(president, debt_cut_term=True)
                    if _surplus_every_year(term_in_course.months):
                        mark(president, surplus_term=True)
                if commissioned is None:
                    commissioned = _CommissionedTrack(simulation_id)
                commissioned.close_month(state, month_end)
            case Event.HOUSE_ELECTED:
                for bloc in payload["blocs"]:
                    party = state.parties.get(bloc["party_id"] or 0)
                    if bloc["seats"] >= house.MAJORITY and party is not None:
                        for member in party.members:
                            mark(member, house_majority=True)
        apply(state, event)

    for measure in state.measures.values():
        if (
            measure.kind is MeasureKind.FOUND_STATE_COMPANY
            and measure.status is MeasureStatus.APPROVED
            and measure.proposer_id is not None
            and measure.ticker is not None
            and measure.id not in state.failed_foundings
        ):
            current = facts.get(measure.proposer_id, GovernmentFacts())
            mark(
                measure.proposer_id,
                founded_state_tickers=(*current.founded_state_tickers, measure.ticker),
            )
    if commissioned is not None:
        for player_id, months in commissioned.best.items():
            mark(player_id, aligned_commissioned_months=months)
    return facts


class _CommissionedTrack:
    """Conta, por Comissionado, os meses seguidos com o partido dele no poder ou na base."""

    def __init__(self, simulation_id: int) -> None:
        self._parties = repository.player.player_parties(simulation_id)
        self._periods = repository.profession.periods(simulation_id)
        self._streak: dict[int, int] = {}
        self.best: dict[int, int] = {}

    def _profession_on(self, player_id: int, day: date) -> Profession | None:
        started = [p for p in self._periods.get(player_id, []) if p.start <= day]
        return started[-1].profession if started else None

    def close_month(self, state: GovernmentState, month_end: date) -> None:
        """O mês fechado em `month_end` soma ao Comissionado alinhado e zera a sequência de quem não está."""
        for player_id, abbr in self._parties.items():
            aligned = self._profession_on(
                player_id, month_end
            ) is Profession.COMMISSIONED and state.is_aligned(abbr, month_end)
            streak = self._streak.get(player_id, 0) + 1 if aligned else 0
            self._streak[player_id] = streak
            self.best[player_id] = max(self.best.get(player_id, 0), streak)


class GovernmentFactsCache:
    """Guarda o replay do último pregão: os jogadores do mesmo pregão dividem uma leitura só."""

    def __init__(self) -> None:
        self._key: tuple[int, date] | None = None
        self._facts: dict[int, GovernmentFacts] = {}

    def __call__(self, simulation_id: int, day: date) -> dict[int, GovernmentFacts]:
        if self._key != (simulation_id, day):
            self._facts = government_facts(simulation_id)
            self._key = (simulation_id, day)
        return self._facts
