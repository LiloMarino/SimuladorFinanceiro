"""O que toda entidade-jogador guarda e mostra, seja qual for o tipo dela: cotas, oferta,
emissão, recompra, assembleia e o fechamento de cada pregão."""

from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal
from typing import Literal

from backend.core.dto.base import BaseDTO
from backend.core.enum import FundAssemblyAgenda, FundAssemblyStatus, FundBuybackState

type FundIssuancePhase = Literal["preference", "leftover"]

# O tipo de entidade que vende nas ofertas públicas
type OfferIssuerKind = Literal["fund", "bank", "company"]
# Como o jogador comanda a entidade: a co-gestão só existe na gestora
type MyVentureRole = Literal["manager", "comanager"]
# Se o jogador pode fundar o tipo: pode, já tem um ou está no prazo de quem perdeu um
type FoundingStatus = Literal["open", "owned", "blocked"]
# O que está à venda para qualquer investidor: a oferta de abertura ou a sobra de uma emissão
type VentureOpenOfferKind = Literal["initial", "leftover"]
# O que já encerrou: a oferta de abertura ou uma emissão
type VentureClosedOfferKind = Literal["initial", "issuance"]

# Por que uma pauta não pode ser convocada. "manager_only" é a que só o gestor principal
# propõe; "no_partner" é a fusão sem outra gestora que o mesmo gestor gere, e "busy" a que tem
# emissão, recompra, oferta ou operação alavancada em aberto; "frozen" é a entidade congelada
# pela presidência do gestor, "swap_open" a fusão que espera uma troca de gestor em andamento,
# "merge_open" a troca que espera uma fusão em votação e "team" a troca pedida por quem é da
# equipe de quem comanda a entidade, na aquisição hostil em equipes
type FundAssemblyBlock = Literal[
    "share",
    "interval",
    "pending",
    "manager",
    "unlisted",
    "grace",
    "manager_only",
    "no_partner",
    "busy",
    "frozen",
    "swap_open",
    "merge_open",
    "team",
]


class VentureTermsDTO(BaseDTO):
    """O que a entidade mostra a quem a vê: quem comanda, as cotas e a oferta."""

    id: int
    ticker: str
    founder_player_id: int
    manager_player_id: int
    name: str
    quotas: Decimal
    maker_quotas: Decimal
    offer_remaining: Decimal | None
    listed_on: date | None
    # As cotas postas à venda e o preço da oferta, fixados na abertura
    offer_quotas: Decimal | None
    offer_price: Decimal | None
    # O dia em que a oferta fechou; nulo com a oferta aberta ou sem oferta
    offer_closed_on: date | None


class VentureDTO(VentureTermsDTO):
    """Uma entidade da partida, como a linha de `ventures` a guarda."""

    stock_id: int
    # A conta da entidade no motor, a do jogador dela
    client_id: uuid.UUID
    # A oferta de abertura em `venture_issuances`, de onde vêm `listed_on` e os `offer_*`; nula antes de listar
    offer_id: int | None = None
    maker_cash: Decimal
    # O dia em que o gestor de hoje assumiu; nulo nas entidades antigas que nunca listaram
    manager_since: date | None = None
    # O pregão em que o patrimônio acabou e a entidade quebrou; nulo enquanto ela existe
    broken_on: date | None = None

    @property
    def player_id(self) -> int:
        """O id da entidade é o do jogador dela."""
        return self.id


class VentureOfferSaleDTO(BaseDTO):
    """Uma venda da oferta pública ou da emissão; sem comprador quando quem levou as cotas não é jogador."""

    day: date
    buyer_player_id: int | None
    quotas: Decimal
    price: Decimal
    # A oferta a que a venda pertence: a de abertura ou uma emissão
    issuance_id: int


class FundIssuanceDTO(BaseDTO):
    """Uma emissão de cotas novas, com o preço fixado no anúncio."""

    id: int
    announced_on: date
    quotas: Decimal
    price: Decimal
    # Último dia da preferência dos cotistas e último dia da sobra aberta
    preference_ends_on: date
    ends_on: date
    # Cotas que já nasceram, na preferência e na sobra
    sold: Decimal
    # Nulo com a emissão aberta
    closed_on: date | None
    # A média dos fechamentos da cota nos 20 pregões antes do anúncio; nulo = emissão sem ágio
    book_price: Decimal | None


class VentureIssuanceRightDTO(BaseDTO):
    """O direito de preferência de um jogador, pela proporção que ele tinha no anúncio."""

    player_id: int
    rights: Decimal
    bought: Decimal


class FundBuybackDTO(BaseDTO):
    """Uma recompra: a ordem de compra da gestora, com o que já foi comprado e pago."""

    id: int
    announced_on: date
    quantity: Decimal
    max_price: Decimal
    bought: Decimal
    paid: Decimal
    state: FundBuybackState


class VentureIssuancePreviewDTO(BaseDTO):
    """O que uma emissão de `quotas` papéis faz, antes de o comando anunciar."""

    quotas: Decimal
    # PL por cota de hoje: o preço fixo da emissão
    price: Decimal
    # Dinheiro que entra no caixa se todas as cotas forem vendidas
    raised: Decimal
    # A parte de `raised` que vai aos Banqueiros de ofertas da partida; zero sem Banqueiro
    commission: Decimal
    total_after: Decimal
    # Maior emissão permitida, em cotas
    limit: Decimal
    # A parte de quem comanda hoje e depois da emissão se ele não comprar e se usar o direito dele
    share_now: Decimal
    share_if_skip: Decimal
    keeps_control_if_skip: bool
    share_if_buy: Decimal
    keeps_control_if_buy: bool
    # O direito de preferência de quem comanda e o que custa usá-lo inteiro
    manager_rights: Decimal
    manager_cost: Decimal


class VentureAssemblyDTO(BaseDTO):
    """Uma assembleia de cotistas, como a linha de `venture_assemblies` a guarda; cada tipo de entidade soma o que as pautas dele levam a votação."""

    id: int
    agenda: FundAssemblyAgenda
    convener_player_id: int
    # O indicado a gestor; nulo nas pautas que não trocam o gestor
    candidate_player_id: int | None
    # O gestor de quando a assembleia foi convocada
    previous_manager_player_id: int
    status: FundAssemblyStatus
    called_on: date
    # O dia em que a votação abriu; nulo enquanto o convite espera o aliado
    started_on: date | None
    # O último pregão da fase de agora: o do convite ou o da votação
    ends_on: date
    closed_on: date | None
    # O placar do fechamento, em cotas; nulo até a votação fechar
    in_favor_quotas: Decimal | None
    against_quotas: Decimal | None
    abstention_quotas: Decimal | None


class VentureAssemblyVoteDTO(BaseDTO):
    """O voto de um cotista, que ele muda até o fim da votação."""

    player_id: int
    in_favor: bool
    voted_on: date


class VentureDayDTO(BaseDTO):
    """O fechamento de uma entidade num pregão."""

    day: date
    nav: Decimal
    quotas: Decimal
    traded_quantity: Decimal
    traded_value: Decimal
    ranking_price: Decimal
    # O que a entidade devia e o caixa não cobriu
    payable: Decimal = Decimal(0)
    # O saldo devedor dos empréstimos da entidade no fim do pregão
    loan_debt: Decimal = Decimal(0)


class VenturePreferenceOfferDTO(BaseDTO):
    """A preferência de quem consulta numa emissão aberta: o que ele ainda pode comprar antes do público."""

    issuer_kind: OfferIssuerKind
    issuer_id: int
    ticker: str
    name: str
    issuance_quotas: Decimal
    price: Decimal
    # O direito no anúncio, o que falta usar e o que os sócios já compraram da emissão
    my_rights: Decimal
    my_left: Decimal
    holders_bought: Decimal
    preference_ends_on: date
    # Pregões que restam da preferência, contando hoje, e os da sobra que vêm depois
    sessions_left: int
    leftover_sessions: int


class VentureOpenOfferDTO(BaseDTO):
    """Uma venda de cotas ou de ações novas aberta a qualquer investidor, a preço fixo."""

    issuer_kind: OfferIssuerKind
    issuer_id: int
    ticker: str
    name: str
    manager_nickname: str | None
    kind: VentureOpenOfferKind
    price: Decimal
    # O que foi posto à venda (na oferta ou na emissão) e o que ainda não foi vendido
    quotas: Decimal
    remaining: Decimal
    # O pregão de hoje na oferta de abertura e quantos pregões ainda restam depois de hoje
    session: int | None
    ends_on: date
    sessions_left: int
    # As taxas que a gestora cobra; nulas no banco e na empresa
    management_fee: Decimal | None
    performance_fee: Decimal | None
    # Só na sobra de emissão: até quando valeu a preferência dos sócios e quanto eles compraram
    preference_ends_on: date | None
    preference_bought: Decimal | None


class VentureClosedOfferDTO(BaseDTO):
    """Uma oferta ou emissão que já encerrou, com o preço dela e o do papel no mercado hoje."""

    issuer_kind: OfferIssuerKind
    issuer_id: int
    ticker: str
    name: str
    kind: VentureClosedOfferKind
    price: Decimal
    quotas: Decimal
    sold: Decimal
    closed_on: date
    # O preço do papel no mercado; nulo antes do primeiro fechamento
    market_price: Decimal | None


class VentureOffersDTO(BaseDTO):
    """A página Ofertas públicas como quem consulta a vê."""

    preference: list[VenturePreferenceOfferDTO]
    open: list[VentureOpenOfferDTO]
    closed: list[VentureClosedOfferDTO]


class VentureOffersSummaryDTO(BaseDTO):
    """O número de Ofertas públicas no menu de quem consulta."""

    # As vendas abertas com o que comprar e as preferências que ele ainda pode usar
    count: int


class MyVentureDTO(BaseDTO):
    """Um negócio que o jogador comanda, uma linha da barra lateral."""

    kind: OfferIssuerKind
    id: int
    name: str
    role: MyVentureRole


class FoundingOptionDTO(BaseDTO):
    """A fundação de um tipo de negócio para quem consulta."""

    kind: OfferIssuerKind
    status: FoundingStatus
    # O dia em que o prazo acaba; só com status "blocked"
    blocked_until: date | None
    # O caixa mínimo para abrir; zero na gestora
    minimum_capital: Decimal


class MyVenturesDTO(BaseDTO):
    """Os negócios de quem consulta, para o menu e a página Fundar negócio."""

    ventures: list[MyVentureDTO]
    # Um por expansão ligada; vazio para quem só assiste à partida
    founding: list[FoundingOptionDTO]
