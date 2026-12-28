"""O contrato entre a parte comum das entidades-jogador e o tipo de cada uma: o que o tipo
entrega para o `VentureMarket` tocar a oferta, a emissão, a recompra e o pregão dele."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from typing import Any, Protocol
from uuid import UUID

from backend.core.dto.venture import FundAssemblyBlock, VentureAssemblyDTO
from backend.core.enum import (
    AssetClass,
    CashflowEventType,
    FundAssemblyAgenda,
    FundAssemblyStatus,
    FundInvestorGroup,
    OrderAction,
    PlayerKind,
)
from backend.core.venture_account import VentureCashEvents
from backend.features.notifications.news import Headline
from backend.features.ventures.venture import Venture

# Por que uma pauta não vai à votação agora, e o último dia do impedimento quando ele tem um
type AssemblyBlock = tuple[FundAssemblyBlock | None, date | None]


@dataclass(frozen=True)
class Noun:
    """Um substantivo de tela com o gênero dele, para o texto concordar."""

    name: str
    feminine: bool = True

    @property
    def ending(self) -> str:
        """A vogal que concorda com o nome: "encontrad" + `ending`."""
        return "a" if self.feminine else "o"

    @property
    def the(self) -> str:
        return f"{self.ending} {self.name}"

    @property
    def a(self) -> str:
        return f"{'uma' if self.feminine else 'um'} {self.name}"

    @property
    def of(self) -> str:
        return f"d{self.ending} {self.name}"

    @property
    def in_a(self) -> str:
        return f"n{self.a}"

    @property
    def in_it(self) -> str:
        """ "nela", "nele"."""
        return "nela" if self.feminine else "nele"

    @property
    def this(self) -> str:
        """ "esta gestora", "este banco"."""
        return f"{'esta' if self.feminine else 'este'} {self.name}"


@dataclass(frozen=True)
class VentureWords:
    """Como a tela chama a entidade, quem a comanda e a fração do capital dela, sempre um nome
    feminino (cota, ação)."""

    venture: Noun
    manager: Noun
    quota: str
    quotas: str


@dataclass(frozen=True)
class QuotaGrant:
    """As cotas que o formador de mercado compra e quanto cada grupo de investidores põe nelas."""

    quotas: Decimal
    paid: Mapping[FundInvestorGroup, Decimal] = field(default_factory=dict)


@dataclass(frozen=True)
class LeftoverClaim[V: Venture]:
    """A sobra de uma emissão no último pregão dela, que o formador de mercado pode comprar."""

    venture: V
    quotas: Decimal
    price: Decimal


@dataclass(frozen=True)
class Tally:
    """O placar em cotas: a favor da pauta, contra e abstenção."""

    in_favor: Decimal
    against: Decimal
    abstention: Decimal
    # A parte da abstenção que nunca vota: bots e formador de mercado nas pautas de troca e fusão
    # (e, na pauta de taxa, o gestor e os co-gestores)
    non_voting: Decimal

    @property
    def total(self) -> Decimal:
        return self.in_favor + self.against + self.abstention

    @property
    def wins(self) -> bool:
        """A pauta vence com mais cotas a favor que contra; o empate, e a votação sem voto, não."""
        return self.in_favor > self.against

    @property
    def missing_to_win(self) -> Decimal:
        """As cotas a favor que faltam para a pauta vencer; zero quando ela já vence."""
        return Decimal(0) if self.wins else self.against - self.in_favor + 1


class AgendaRules[V: Venture, A: VentureAssemblyDTO](Protocol):
    """A regra de uma pauta de assembleia: quem a leva a voto, quem vota, a apuração e o
    desfecho."""

    # O estado em que a votação fecha, vencendo ou não
    wins: FundAssemblyStatus
    loses: FundAssemblyStatus
    # A votação fecha junto com a de outra entidade, e quem apura as duas é o tipo
    joint: bool

    def block(
        self,
        venture: V,
        player_id: int,
        today: date,
        holdings: Mapping[int, Decimal] | None,
        /,
    ) -> AssemblyBlock:
        """Por que o jogador não põe a pauta em votação agora; nulo quando pode."""
        ...

    def can_vote(self, venture: V, player_id: int, /) -> bool:
        """Se o cotista jogador tem voto na pauta."""
        ...

    def refusal(self, venture: V, player_id: int, /) -> str | None:
        """A recusa própria da pauta a quem tenta votar sem poder; nula para os demais."""
        ...

    def tally(
        self,
        venture: V,
        holdings: Mapping[int, Decimal],
        votes: Mapping[int, bool],
        /,
    ) -> Tally: ...

    def holds_control_change(self, venture: V, /) -> AssemblyBlock | None:
        """O impedimento que a pauta, com votação aberta, põe à troca de comando."""
        ...

    def apply(self, venture: V, assembly: A, today: date, /) -> None:
        """Aplica o desfecho da votação que acabou de fechar."""
        ...


class AssemblyStore[A: VentureAssemblyDTO](Protocol):
    """Onde as assembleias de um tipo são gravadas, com o que as pautas dele levam a votação."""

    def create_assembly(self, venture_id: int, assembly: A, /) -> A: ...

    def save_assembly(self, assembly: A, /) -> None: ...

    def assemblies(self, venture_id: int, /) -> list[A]:
        """Da mais antiga à mais nova."""
        ...


class VentureHeadlines(Protocol):
    """As manchetes do que a parte comum faz, com o texto do tipo."""

    def offer_opened(
        self,
        name: str,
        ticker: str,
        manager: str | None,
        quotas: Decimal,
        price: Decimal,
        ends_on: date,
        sessions: int,
        /,
    ) -> Headline: ...

    def issuance_opened(
        self,
        ticker: str,
        quotas: Decimal,
        price: Decimal,
        /,
    ) -> Headline: ...

    def issuance_closed(
        self,
        ticker: str,
        sold: Decimal,
        quotas: Decimal,
        /,
    ) -> Headline: ...

    def buyback_opened(
        self,
        ticker: str,
        quantity: Decimal,
        max_price: Decimal,
        /,
    ) -> Headline: ...

    def assembly_called(
        self, ticker: str, convener: str, candidate: str, ends_on: date, /
    ) -> Headline: ...

    def assembly_replaced(
        self, ticker: str, previous: str, candidate: str, /
    ) -> Headline: ...

    def assembly_kept(self, ticker: str, manager: str, /) -> Headline: ...


class VentureRules[V: Venture](Protocol):
    """O que muda de um tipo de entidade para outro."""

    # O tipo do jogador da entidade
    kind: PlayerKind
    # A classe do papel dela na bolsa
    asset_class: AssetClass
    words: VentureWords
    # O aporte segue aberto com o papel na bolsa
    contributes_when_listed: bool
    # Quem perde o comando em assembleia fica um tempo sem fundar outra entidade do tipo
    replacement_bans_founding: bool
    # Os lançamentos do aporte em caixa: a saída do gestor e a entrada na entidade
    capital_events: tuple[CashflowEventType, CashflowEventType]
    # Os lançamentos do papel na bolsa
    cash_events: VentureCashEvents

    @property
    def assembly_dto(self) -> type[VentureAssemblyDTO]:
        """O DTO das assembleias do tipo: o comum com o que as pautas dele levam a votação."""
        ...

    def reference_price(self, venture: V, nav: Decimal, today: date, /) -> Decimal:
        """O preço que o tipo dá à cota hoje; a parte comum limita ao preço do emissor."""
        ...

    def opening_grant(self, venture: V, wanted: Decimal, nav: Decimal, /) -> QuotaGrant:
        """Das `wanted` cotas que o formador subscreve na oferta de abertura, o que ele leva."""
        ...

    def leftover_grants(
        self, claims: Sequence[LeftoverClaim[V]], /
    ) -> list[QuotaGrant]:
        """O que o formador compra de cada sobra, na ordem de `claims`."""
        ...

    def grant_paid(self, grant: QuotaGrant, /) -> None:
        """A compra concedida aconteceu."""
        ...

    def on_maker_trade(
        self,
        venture: V,
        action: OrderAction,
        value: Decimal,
        /,
    ) -> None: ...

    def maker_budget(self, venture: V, /) -> Decimal | None:
        """O dinheiro que as compras do formador de mercado no livro podem somar; nulo sem limite."""
        ...

    def contribution_price(
        self, venture: V, nav: Decimal, value: Decimal, today: date, /
    ) -> Decimal:
        """O preço da cota que nasce de um aporte de `value`, com a entidade já com cotas."""
        ...

    def on_listed(self, venture: V, nav: Decimal, today: date, /) -> None:
        """A cota acaba de entrar na bolsa a `nav`."""
        ...

    def payable(self, venture: V, /) -> Decimal:
        """O que a entidade deve e o caixa não cobriu."""
        ...

    def receivables(self, venture: V, /) -> Decimal:
        """O que a entidade tem a receber e não está na carteira dela."""
        ...

    def issuance_block(self, venture: V, /) -> str | None:
        """O motivo do tipo para não emitir agora; nulo sem impedimento."""
        ...

    def buyback_block(self, venture: V, /) -> str | None:
        """O motivo do tipo para não recomprar agora; nulo sem impedimento."""
        ...

    def buyback_cost_block(self, venture: V, cost: Decimal, /) -> str | None:
        """O motivo do tipo para uma recompra não gastar até `cost`; nulo sem impedimento."""
        ...

    def agendas(self) -> Mapping[FundAssemblyAgenda, AgendaRules[V, Any]]:
        """As pautas do tipo, além da troca de comando."""
        ...

    def assembly_store(self) -> AssemblyStore[Any]: ...

    def block_message(
        self, block: FundAssemblyBlock, next_allowed: date | None, /
    ) -> str: ...

    def candidate_block(self, player_id: int, /) -> str | None:
        """O motivo do tipo para o jogador não assumir um comando; nulo sem impedimento."""
        ...

    def before_control_change(self, venture: V, new_manager_id: int, /) -> None:
        """Desfaz o que é do gestor que sai, antes de o comando mudar."""
        ...

    def after_assembly_replacement(
        self, venture: V, previous_manager_id: int, today: date, /
    ) -> None:
        """A assembleia acabou de trocar o comando."""
        ...

    def outside_holders(self) -> Sequence[UUID]:
        """As contas de fora da sala e do livro que também podem ter a cota."""
        ...

    def before_liquidation(self, venture: V, /) -> None:
        """Cancela o que é do tipo na entidade que quebrou, antes de as ordens dela caírem."""
        ...

    def settle_debts(self, venture: V, /) -> None:
        """Zera o que a quebrada devia como `payable`: a corretora absorve."""
        ...

    def close_account(self, venture: V, /) -> None:
        """O destino do caixa da conta da quebrada."""
        ...

    def broke_headline(self, venture: V, /) -> Headline:
        """A manchete da quebra."""
        ...

    def after_break(self, venture: V, today: date, /) -> None:
        """A entidade quebrou, e todas as que quebraram junto já saíram do mercado."""
        ...

    def on_leave(self, venture: V, /) -> None:
        """A entidade encerrada saiu do mercado: o tipo tira o que guarda pelo ticker dela."""
        ...

    def save(self, venture: V, /) -> None:
        """Grava a entidade, a parte comum e a do tipo na mesma transação."""
        ...

    def headlines(self) -> VentureHeadlines: ...
