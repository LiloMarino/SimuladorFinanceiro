"""
O registro único dos tipos de notificação da partida: cada tipo de manchete do jornal e
cada aviso do jogador, com a seção, o texto da configuração e o padrão. A configuração de
cada jogador, o histórico do jornal e a escolha da manchete numa rajada leem daqui.
"""

from dataclasses import dataclass
from uuid import UUID

from backend.core.dto.pending import PendingDTO
from backend.core.enum import (
    NewsLevel,
    NewsPosition,
    NewsSection,
    NewsType,
    PendingSeverity,
    PendingType,
    ToastType,
)


@dataclass(frozen=True)
class SectionSpec:
    section: NewsSection
    label: str
    # Quando a seção existe na partida; nulo quando existe sempre
    note: str | None


@dataclass(frozen=True)
class NewsSpec:
    type: NewsType
    section: NewsSection
    label: str
    description: str
    default_level: NewsLevel
    # Fixo: o tipo abre a janela com pausa para a sala inteira e não se configura
    fixed: bool = False
    # Oferece o filtro "só ativos da minha carteira": a manchete cita ativos
    portfolio_filter: bool = False


@dataclass(frozen=True)
class ToastSpec:
    type: ToastType
    label: str
    description: str
    default_on: bool = True


@dataclass(frozen=True)
class PendingSpec:
    type: PendingType
    severity: PendingSeverity
    label: str
    # Quando ela some; pendência não se desliga, só acaba com a condição
    resolves: str


DEFAULT_POSITION = NewsPosition.BOTTOM_LEFT

# A ordem das seções é a da importância: numa rajada sobe a manchete da primeira seção
SECTIONS: tuple[SectionSpec, ...] = (
    SectionSpec(NewsSection.ECONOMY, "Economia", None),
    SectionSpec(NewsSection.COMPANIES, "Empresas", None),
    SectionSpec(NewsSection.POLITICS, "Política", "só com Governo & Política ligado"),
    SectionSpec(NewsSection.HISTORY, "História", "só em período real"),
    SectionSpec(NewsSection.RUMORS, "Rumores", "só com Rumores ligado"),
)

# A ordem é a da importância numa rajada: as seções na ordem de SECTIONS e, dentro delas, o mais grave antes
NEWS: tuple[NewsSpec, ...] = (
    NewsSpec(
        NewsType.COPOM_DECISION,
        NewsSection.ECONOMY,
        "Copom decide a Selic",
        "“Copom sobe a Selic em 0,5 ponto, para 14,25%”",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.MONTHLY_INFLATION,
        NewsSection.ECONOMY,
        "Inflação do mês",
        "“IPCA de fevereiro fica em 0,9%”",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.IBOVESPA_EXTREME,
        NewsSection.ECONOMY,
        "Recorde e maior queda do Ibovespa",
        "“Ibovespa tem a maior queda do ano: \N{MINUS SIGN}4,2%”",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.STRONG_MOVE,
        NewsSection.COMPANIES,
        "Movimento forte no dia",
        "Alta ou queda bem acima do que o ativo costuma mexer, com a causa",
        NewsLevel.JOURNAL,
        portfolio_filter=True,
    ),
    NewsSpec(
        NewsType.WEEK_HIGH,
        NewsSection.COMPANIES,
        "Máxima de 52 semanas",
        "“WEG atinge o maior preço em um ano”, só no rompimento de uma máxima de 3 meses ou mais",
        NewsLevel.HISTORY_ONLY,
        portfolio_filter=True,
    ),
    NewsSpec(
        NewsType.FUND_OFFER_OPENED,
        NewsSection.COMPANIES,
        "Oferta de cotas de uma gestora",
        "“Cedro Capital abre oferta de 30.000 cotas a R$ 100”",
        NewsLevel.WINDOW,
    ),
    NewsSpec(
        NewsType.FUND_ISSUANCE_OPENED,
        NewsSection.COMPANIES,
        "Emissão de cotas de uma gestora",
        "“MEUS11 emite 5 mil cotas a R$ 104,30”",
        NewsLevel.JOURNAL,
        portfolio_filter=True,
    ),
    NewsSpec(
        NewsType.FUND_ISSUANCE_CLOSED,
        NewsSection.COMPANIES,
        "Fim da emissão de uma gestora",
        "“MEUS11 encerra a emissão: 3.200 das 5.000 cotas foram vendidas”",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.FUND_ASSEMBLY_CALLED,
        NewsSection.COMPANIES,
        "Assembleia de troca de gestor",
        "“Ana convoca assembleia da MEUS11 e indica Beto para a gestão”",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.FUND_ASSEMBLY_REPLACED,
        NewsSection.COMPANIES,
        "Gestor trocado pela assembleia",
        "“Assembleia troca o gestor da MEUS11: Beto assume no lugar de Caio”",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.FUND_ASSEMBLY_KEPT,
        NewsSection.COMPANIES,
        "Gestor mantido pela assembleia",
        "“Assembleia mantém Caio na gestão da MEUS11”",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.FUND_MERGED,
        NewsSection.COMPANIES,
        "Fusão de gestoras",
        "“MEUS11 incorpora a OUTR11: a OUTR11 deixa a bolsa”",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.FUND_BROKE,
        NewsSection.COMPANIES,
        "Quebra de uma gestora",
        "“Caio Capital (MEUS11) quebrou: a cota passa a valer zero”",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.BANK_STOCK,
        NewsSection.COMPANIES,
        "Ações de um banco de jogador",
        "“AURA3 emite 5 mil ações a R$ 104,30”",
        NewsLevel.JOURNAL,
        portfolio_filter=True,
    ),
    NewsSpec(
        NewsType.BANK_BROKE,
        NewsSection.COMPANIES,
        "Quebra de um banco",
        "“Banco Aurora (AURA3) quebrou: a ação passa a valer zero”",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.BANK_RISK,
        NewsSection.COMPANIES,
        "Banco abaixo da Basileia",
        "“Banco Aurora (AURA3) ficou abaixo da Basileia de 10,5%”",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.COMPANY_STOCK,
        NewsSection.COMPANIES,
        "Ações de uma empresa de jogador",
        "“LOJA3 emite 5 mil ações a R$ 12,40”",
        NewsLevel.JOURNAL,
        portfolio_filter=True,
    ),
    NewsSpec(
        NewsType.COMPANY_BROKE,
        NewsSection.COMPANIES,
        "Quebra de uma empresa de jogador",
        "“Lojas Aurora (LOJA3) quebrou: a ação passa a valer zero”",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.DEBENTURE_GRADE,
        NewsSection.COMPANIES,
        "Nota de risco rebaixada",
        "“A nota de PETR4 cai de BBB para CCC: a debênture vale menos”",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.DEBENTURE_DEFAULT,
        NewsSection.COMPANIES,
        "Calote de uma debênture",
        "“PETR4 deixa de pagar a debênture na partida: o credor escolhe entre receber já ou esperar”",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.FUND_BUYBACK_OPENED,
        NewsSection.COMPANIES,
        "Recompra de cotas de uma gestora",
        "“MEUS11 abre recompra de 2 mil cotas a até R$ 98,00”",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.FUND_FEE_CHANGED,
        NewsSection.COMPANIES,
        "Troca de taxa de uma gestora",
        "“MEUS11 muda a taxa de administração para 1,5% ao ano”",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.FUND_RISK_TYPE_CHANGED,
        NewsSection.COMPANIES,
        "Troca do tipo de risco de uma gestora",
        "“MEUS11 passa a ser Multimercado”",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.STATE_COMPANY_FOUNDED,
        NewsSection.COMPANIES,
        "Fundação de uma estatal",
        "“Governo funda a Petrovia (PTRV3) com R$ 30 bi”, no dia em que a fundação passa a valer",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.STATE_PRIVATIZATION_OPENED,
        NewsSection.COMPANIES,
        "Abertura da privatização de uma estatal",
        "“PTRV3 abre oferta de privatização: governo vende 3 milhões de ações”",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.STATE_PRIVATIZATION_CLOSED,
        NewsSection.COMPANIES,
        "Resultado da privatização de uma estatal",
        "“PTRV3 é privatizada a R$ 10,00 por ação e o Tesouro recebe R$ 15 bi”, com o rateio quando o pedido passa da oferta",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.STATE_CONTROL_IN_FORCE,
        NewsSection.COMPANIES,
        "Controle de preço de uma estatal em vigor",
        "“Governo do PRB passa a segurar em 10% o preço da PTRV3”, no mês em que a ordem passa a valer",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.STATE_CONTROL_RELEASED,
        NewsSection.COMPANIES,
        "Soltura do controle de preço de uma estatal",
        "“Governo solta o preço da PTRV3 e a inflação represada volta: 0,6 ponto de IPCA”",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.STATE_DIVIDEND_POLICY_CHANGED,
        NewsSection.COMPANIES,
        "Política de dividendos de uma estatal",
        "“Governo manda a PTRV3 espremer dividendos: 80% do lucro vai aos acionistas”",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.SOVEREIGN_FUND_FUNDED,
        NewsSection.COMPANIES,
        "Aporte no Fundo Soberano",
        "“Governo do PRB aporta R$ 25 bi no Fundo Soberano”, no dia em que o aporte aprovado passa a valer",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.SOVEREIGN_FUND_BOUGHT,
        NewsSection.COMPANIES,
        "Compra do Fundo Soberano",
        "“Fundo Soberano compra R$ 1,2 bi em PETR4”, a cada compra de uma ação ou de cotas de gestora",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.SOVEREIGN_FUND_SOLD,
        NewsSection.COMPANIES,
        "Venda do Fundo Soberano",
        "“Fundo Soberano vende PETR4 e devolve R$ 800 mi ao Tesouro”, a cada venda do fundo",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.SOVEREIGN_FUND_FAVORITISM,
        NewsSection.POLITICS,
        "Favorecimento do Fundo Soberano",
        "“Fundo Soberano compra 12% da gestora Aliada Capital, de um aliado do governo”: o eleitorado rejeita",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.ELECTION_RESULT,
        NewsSection.POLITICS,
        "Resultado do turno e impeachment",
        "Turno e impeachment aprovado param a sala num diálogo; pedido e rejeição abrem a janela",
        NewsLevel.WINDOW,
        fixed=True,
    ),
    NewsSpec(
        NewsType.CAMPAIGN_OPENED,
        NewsSection.POLITICS,
        "Abertura da campanha",
        "A janela abre no centro, com as datas da chapa e do 1º turno",
        NewsLevel.WINDOW,
        fixed=True,
    ),
    NewsSpec(
        NewsType.CAMPAIGN_ACTION,
        NewsSection.POLITICS,
        "Ação de campanha em destaque",
        "Ação que viraliza ou dá errado e todo ataque entre partidos",
        NewsLevel.WINDOW,
    ),
    NewsSpec(
        NewsType.NAMED_PROGRAM,
        NewsSection.POLITICS,
        "Programa de governo com nome",
        "“Governo lança o Bolsa Futuro”, rebatismo e extinção",
        NewsLevel.WINDOW,
    ),
    NewsSpec(
        NewsType.PARTY_RUPTURE,
        NewsSection.POLITICS,
        "Ruptura de partido",
        "Expulsão, federação formada ou desfeita, acordo de apoio rompido ou deixado",
        NewsLevel.WINDOW,
    ),
    NewsSpec(
        NewsType.TERM_STARTED,
        NewsSection.POLITICS,
        "Posse",
        "“Bia toma posse; o mandato vai até 2019”",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.MEASURE_VOTED,
        NewsSection.POLITICS,
        "Medida votada e em vigor",
        "Aprovada, rejeitada e quando passa a valer",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.ELECTION_CALENDAR,
        NewsSection.POLITICS,
        "Calendário da eleição",
        "Chapas fecham, chapas fechadas, véspera do turno",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.MEASURE_PROPOSED,
        NewsSection.POLITICS,
        "Medida proposta ou retirada",
        "“Bia propõe: Ações: IR das vendas com lucro em 10%”",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.CAMPAIGN,
        NewsSection.POLITICS,
        "Campanha",
        "Promessas de campanha e apoio no 2º turno",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.PARTY_LIFE,
        NewsSection.POLITICS,
        "Vida dos partidos",
        "Partido fundado, doação, acordo de apoio fechado ou encerrado",
        NewsLevel.JOURNAL,
    ),
    NewsSpec(
        NewsType.HISTORICAL_MILESTONE,
        NewsSection.HISTORY,
        "Marcos históricos",
        "“Joesley Day: Ibovespa cai 8,8% e o pregão para”",
        NewsLevel.WINDOW,
    ),
    NewsSpec(
        NewsType.RUMOR,
        NewsSection.RUMORS,
        "Rumor de um fato à frente",
        "“Analistas veem risco no varejo”; pode se confirmar, ser alarme falso ou virar para o outro lado",
        NewsLevel.JOURNAL,
    ),
)

TOASTS: tuple[ToastSpec, ...] = (
    ToastSpec(
        ToastType.ORDER_EXECUTED,
        "Ordem executada",
        "Compra ou venda concluída, inclusive a limite",
    ),
    ToastSpec(
        ToastType.ORDER_PARTIAL,
        "Ordem executada em parte",
        "Faltou contraparte no book",
    ),
    ToastSpec(
        ToastType.STRATEGY_ORDERS,
        "Ordens do modo automático",
        "O que a estratégia mandou no pregão",
    ),
    ToastSpec(
        ToastType.PLAYER_PRESENCE, "Jogador entrou ou saiu", "Na sala e no lobby"
    ),
    ToastSpec(
        ToastType.CREDIT_PAYMENTS,
        "Parcelas pagas e empréstimo quitado",
        "Débito automático do crédito",
    ),
    ToastSpec(ToastType.CREDIT_RATING, "Nota de risco mudou", "“Nota de risco: B → C”"),
    ToastSpec(
        ToastType.LIFE_EVENT, "Imprevisto", "Conta inesperada da vida financeira"
    ),
    ToastSpec(
        ToastType.AUTO_REDEEM,
        "Resgate automático",
        "Título vendido para cobrir uma despesa",
    ),
    ToastSpec(
        ToastType.CORPORATE_ACTIONS,
        "Proventos e desdobramentos",
        "Dividendos caídos no caixa e desdobramento ou grupamento das suas ações",
    ),
    ToastSpec(
        ToastType.MARGIN_CALL,
        "Chamada de margem",
        "A sua parte na venda a descoberto ou na compra com margem caiu abaixo de 30%, e o fechamento da operação no pregão seguinte",
    ),
    ToastSpec(
        ToastType.DERIVATIVES,
        "Opções e contratos futuros",
        "Opção ou contrato que venceu, chamada de garantia e posição fechada pelo jogo",
    ),
    ToastSpec(
        ToastType.YEAR_REVIEW,
        "Retrospectiva do ano",
        "Na virada do ano, com o atalho para abrir",
    ),
    ToastSpec(
        ToastType.VICE_ANSWER, "Resposta do vice", "Aceitou ou recusou o seu convite"
    ),
    ToastSpec(
        ToastType.COMANAGER_INVITED,
        "Convite de co-gestão",
        "Um gestor convida você a co-gerir a gestora dele",
    ),
    ToastSpec(
        ToastType.COMANAGER_ANSWER,
        "Co-gestor respondeu ou saiu",
        "Aceitou ou recusou o convite, ou deixou a gestão da sua gestora",
    ),
)

# A ordem é a da gravidade: as graves primeiro e, dentro de cada gravidade, a que custa mais antes
PENDING: tuple[PendingSpec, ...] = (
    PendingSpec(
        PendingType.OVERDUE_INSTALLMENT,
        PendingSeverity.SEVERE,
        "Parcela em atraso",
        "Some quando a parcela é paga",
    ),
    PendingSpec(
        PendingType.NEGATIVE_CASH,
        PendingSeverity.SEVERE,
        "Caixa negativo",
        "Some quando o caixa volta a zero",
    ),
    PendingSpec(
        PendingType.MARGIN_CALL,
        PendingSeverity.SEVERE,
        "Chamada de margem",
        "Some quando a sua parte na operação volta a 30% ou mais, ou a operação fecha",
    ),
    PendingSpec(
        PendingType.DERIVATIVE_CALL,
        PendingSeverity.SEVERE,
        "Chamada de garantia",
        "Some quando o dinheiro cobre a garantia ou a posição fecha",
    ),
    PendingSpec(
        PendingType.IMPEACHMENT_RISK,
        PendingSeverity.SEVERE,
        "Risco de impeachment",
        "Só para o presidente; some quando a aprovação sai da faixa de risco",
    ),
    PendingSpec(
        PendingType.CASH_SHORT,
        PendingSeverity.WARNING,
        "Caixa não cobre a próxima parcela",
        "Some quando o caixa cobre; no vencimento, vira atraso",
    ),
    PendingSpec(
        PendingType.STRATEGY_ERROR,
        PendingSeverity.WARNING,
        "Estratégia desligada por erro",
        "Some quando a estratégia volta a rodar",
    ),
    PendingSpec(
        PendingType.VICE_INVITE,
        PendingSeverity.WARNING,
        "Convite para vice",
        "Some ao responder ou quando as chapas fecham",
    ),
    PendingSpec(
        PendingType.CAMPAIGN_OPEN,
        PendingSeverity.WARNING,
        "Campanha aberta sem filiação",
        "Some ao se filiar ou quando as chapas fecham",
    ),
    PendingSpec(
        PendingType.UNPAID_CONTRIBUTION,
        PendingSeverity.WARNING,
        "Contribuição não paga",
        "Some quando a contribuição seguinte for paga ou você mudar o valor",
    ),
    PendingSpec(
        PendingType.UNGUIDED_VOTE,
        PendingSeverity.WARNING,
        "Votação sem orientação",
        "Só para o líder do partido; some ao orientar a bancada ou quando a casa vota",
    ),
    PendingSpec(
        PendingType.FEDERATION_PROPOSAL,
        PendingSeverity.WARNING,
        "Proposta de federação",
        "Só para o líder do partido; some ao responder ou quando o prazo de 7 dias vence",
    ),
    PendingSpec(
        PendingType.DEAL_PROPOSAL,
        PendingSeverity.WARNING,
        "Proposta de acordo de apoio",
        "Só para o líder do partido; some ao responder ou quando o prazo de 15 dias vence",
    ),
    PendingSpec(
        PendingType.DEAL_DEMAND,
        PendingSeverity.WARNING,
        "Cobrança da base",
        "Só para o presidente; some ao responder ou quando o prazo de 15 dias vence",
    ),
    PendingSpec(
        PendingType.SELIC_MEETING,
        PendingSeverity.WARNING,
        "Reunião do Copom sem Selic marcada",
        "Só para o presidente; some ao marcar a Selic ou quando a reunião acontece",
    ),
    PendingSpec(
        PendingType.FUND_ASSEMBLY_INVITE,
        PendingSeverity.WARNING,
        "Convite para assumir uma gestora",
        "Some ao responder, quando quem convocou cancela ou quando o convite vence",
    ),
    PendingSpec(
        PendingType.FUND_ASSEMBLY_VOTE,
        PendingSeverity.WARNING,
        "Votação aberta numa gestora",
        "Some ao votar ou quando a votação fecha; vale para quem tem cotas e pode votar na pauta",
    ),
    PendingSpec(
        PendingType.BANK_ASSEMBLY_INVITE,
        PendingSeverity.WARNING,
        "Convite para comandar um banco",
        "Some ao responder, quando quem convocou cancela ou quando o convite vence",
    ),
    PendingSpec(
        PendingType.BANK_ASSEMBLY_VOTE,
        PendingSeverity.WARNING,
        "Votação aberta num banco",
        "Some ao votar ou quando a votação fecha; vale para quem tem ações e não é o dono",
    ),
    PendingSpec(
        PendingType.COMPANY_ASSEMBLY_INVITE,
        PendingSeverity.WARNING,
        "Convite para comandar uma empresa",
        "Some ao responder, quando quem convocou cancela ou quando o convite vence",
    ),
    PendingSpec(
        PendingType.COMPANY_ASSEMBLY_VOTE,
        PendingSeverity.WARNING,
        "Votação aberta numa empresa",
        "Some ao votar ou quando a votação fecha; vale para quem tem ações e não é o dono",
    ),
    PendingSpec(
        PendingType.SUPPLY_PROPOSAL,
        PendingSeverity.WARNING,
        "Proposta de contrato de fornecimento",
        "Some ao responder, quando quem propôs retira ou na virada do mês",
    ),
    PendingSpec(
        PendingType.COMANAGER_INVITE,
        PendingSeverity.WARNING,
        "Convite para co-gerir uma gestora",
        "Some ao responder, quando o gestor retira o convite ou quando ele vence em 7 dias",
    ),
    PendingSpec(
        PendingType.DIRECTED_ISSUANCE_OFFER,
        PendingSeverity.WARNING,
        "Oferta de cotas da gestora",
        "Some ao responder, quando o gestor cancela ou quando a oferta vence em 7 dias",
    ),
    PendingSpec(
        PendingType.FUND_DISTRIBUTION_SHORT_CASH,
        PendingSeverity.WARNING,
        "Caixa da gestora não cobre o rendimento",
        "Só para o gestor; some quando o caixa passa a cobrir o rendimento projetado do mês",
    ),
)

NEWS_BY_TYPE: dict[NewsType, NewsSpec] = {spec.type: spec for spec in NEWS}
TOASTS_BY_TYPE: dict[ToastType, ToastSpec] = {spec.type: spec for spec in TOASTS}
PENDING_BY_TYPE: dict[PendingType, PendingSpec] = {spec.type: spec for spec in PENDING}


def pending(
    pending_type: PendingType,
    detail: str,
    ref: str = "",
    loan_id: UUID | None = None,
    title: str | None = None,
    fund_id: int | None = None,
) -> PendingDTO:
    """A pendência do tipo com título e gravidade do registro (o título pode nomear quem a originou); `ref` distingue duas do mesmo tipo."""
    spec = PENDING_BY_TYPE[pending_type]
    return PendingDTO(
        key=f"{pending_type.value}:{ref}" if ref else pending_type.value,
        type=pending_type,
        severity=spec.severity,
        title=title or spec.label,
        detail=detail,
        resolves=spec.resolves,
        loan_id=loan_id,
        fund_id=fund_id,
    )


def sort_pending(items: list[PendingDTO]) -> list[PendingDTO]:
    """As graves primeiro, na ordem do registro; as do mesmo tipo pela chave."""
    order = {spec.type: index for index, spec in enumerate(PENDING)}
    return sorted(items, key=lambda item: (order[item.type], item.key))


def news_held_only(chosen: dict[NewsType, bool]) -> dict[NewsType, bool]:
    """Se cada tipo com filtro mostra só ativos da carteira: o escolhido pelo jogador, senão desligado."""
    return {
        spec.type: chosen.get(spec.type, False)
        for spec in NEWS
        if spec.portfolio_filter
    }


def news_levels(chosen: dict[NewsType, NewsLevel]) -> dict[NewsType, NewsLevel]:
    """O nível de cada tipo de manchete: o escolhido pelo jogador, senão o padrão; o fixo não muda."""
    return {
        spec.type: spec.default_level
        if spec.fixed
        else chosen.get(spec.type, spec.default_level)
        for spec in NEWS
    }


def toasts_on(chosen: dict[ToastType, bool]) -> dict[ToastType, bool]:
    """Se cada aviso aparece: o escolhido pelo jogador, senão o padrão."""
    return {spec.type: chosen.get(spec.type, spec.default_on) for spec in TOASTS}
