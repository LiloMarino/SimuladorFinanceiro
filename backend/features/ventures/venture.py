from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from statistics import fmean

from backend.core.dto.venture import (
    FundBuybackDTO,
    FundIssuanceDTO,
    FundIssuancePhase,
    VentureAssemblyDTO,
    VentureDTO,
    VentureIssuanceRightDTO,
)
from backend.core.enum import FundAssemblyAgenda
from backend.core.venture_account import VentureAccount
from backend.features.variable_income.entities.order import LimitOrder
from backend.features.ventures.ranking_price import TradedDay

# Os pregões cuja média de fechamentos é o preço de que sai o ágio da emissão
BOOK_PRICE_SESSIONS = 20


def nav_per_quota(
    cash: Decimal,
    equity: Decimal,
    fixed: Decimal,
    debt: Decimal,
    quotas: Decimal,
) -> Decimal | None:
    """O patrimônio líquido (PL) por cota: (caixa + ações + renda fixa - dívida) / cotas.

    Sem cota em circulação o PL por cota não existe.
    """
    if quotas <= 0:
        return None
    return (cash + equity + fixed - debt) / quotas


@dataclass
class Venture[T: VentureDTO, A: VentureAssemblyDTO]:
    """O estado vivo de uma entidade-jogador: os termos gravados, a conta do motor e o último
    PL. Cada tipo estende com o estado que é só dele."""

    terms: T
    account: VentureAccount
    # Os últimos pregões negociados, em ordem cronológica, para o preço de ranking
    days: list[TradedDay] = field(default_factory=list)
    nav: Decimal | None = None
    # Os fechamentos da cota dos últimos pregões, do mais antigo ao mais novo
    closes: list[float] = field(default_factory=list)
    # A emissão aberta e o direito de preferência de cada jogador (por id de jogador)
    issuance: FundIssuanceDTO | None = None
    issuance_rights: dict[int, VentureIssuanceRightDTO] = field(default_factory=dict)
    # A recompra aberta e a ordem de compra dela no livro
    buyback: FundBuybackDTO | None = None
    buyback_order: LimitOrder | None = None
    # A assembleia em andamento de cada pauta (convite ou votação), os votos dela por id de
    # jogador e as votações concluídas, da mais antiga à mais nova: delas sai o intervalo até
    # a próxima troca de gestor
    assemblies: dict[FundAssemblyAgenda, A] = field(default_factory=dict)
    assembly_votes: dict[FundAssemblyAgenda, dict[int, bool]] = field(
        default_factory=dict
    )
    assembly_history: list[A] = field(default_factory=list)

    @property
    def ticker(self) -> str:
        return self.terms.ticker

    @property
    def last_close(self) -> float | None:
        return self.closes[-1] if self.closes else None

    @property
    def market_close(self) -> Decimal | None:
        """O último fechamento da cota; nulo antes do primeiro pregão."""
        close = self.last_close
        return None if close is None else Decimal(str(close))

    @property
    def book_price(self) -> Decimal | None:
        """O preço da cota de que sai o ágio de uma emissão anunciada agora: a média simples dos fechamentos dos últimos `BOOK_PRICE_SESSIONS` pregões, ou dos que houver; nulo antes do primeiro."""
        if not self.closes:
            return None
        return Decimal(str(fmean(self.closes))).quantize(Decimal("0.000001"))

    @property
    def listed(self) -> bool:
        return self.terms.listed_on is not None

    @property
    def offer_issuance_id(self) -> int:
        """A oferta das vendas de agora: a emissão aberta ou, sem ela, a de abertura."""
        offer_id = self.issuance.id if self.issuance else self.terms.offer_id
        if offer_id is None:
            raise ValueError("A venda de cotas exige uma oferta aberta")
        return offer_id

    def issuance_phase(self, today: date) -> FundIssuancePhase | None:
        """A fase da emissão aberta em `today`; nula sem emissão aberta."""
        if self.issuance is None:
            return None
        return "preference" if today <= self.issuance.preference_ends_on else "leftover"
