"""Rotas da expansão Empresas: a sala vê o que é público de cada empresa, o ranking dos
setores e as ações dela; só o dono vê o painel, muda o plano, abre e fecha fábricas, fecha
contratos, emite debêntures e opera as ações."""

from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Path, Query, status

from backend.core.dto.company import (
    MAX_DEBENTURE_TERM_MONTHS,
    MIN_DEBENTURE_TERM_MONTHS,
    CompanyBuybackPreviewDTO,
    CompanyContractsDTO,
    CompanyContributionRequest,
    CompanyContributionResponse,
    CompanyDebentureRequest,
    CompanyDebtDTO,
    CompanyDebtPreviewDTO,
    CompanyFoundRequest,
    CompanyHistoryDTO,
    CompanyIssuancePreviewDTO,
    CompanyOfferPreviewDTO,
    CompanyPanelDTO,
    CompanyPlanDTO,
    CompanyPlanPreviewDTO,
    CompanyPlanRequest,
    CompanyRankingDTO,
    CompanyRoomDTO,
    CompanySharesDTO,
    SupplyContractRequest,
)
from backend.core.dto.fund import (
    FundAssemblyConveneRequest,
    FundAssemblyVoteRequest,
    FundBuybackRequest,
    FundIssuanceRequest,
    FundIssuanceSubscriptionPreviewDTO,
    FundIssuanceSubscriptionRequest,
    FundOfferRequest,
    FundTickerCheckDTO,
)
from backend.core.dto.venture import FundBuybackDTO, FundIssuanceDTO
from backend.features.simulation.company_preview_kinds import (
    COMPANY_BUYBACK,
    COMPANY_DEBT,
    COMPANY_ISSUANCE,
    COMPANY_OFFER,
    COMPANY_PLAN,
    COMPANY_SUBSCRIPTION,
)
from backend.features.ventures.assembly import ASSEMBLY_SESSIONS, INVITE_SESSIONS
from backend.features.ventures.offer import OFFER_SESSIONS
from backend.routes.dependencies import ActiveSimulation, CurrentPlayer
from backend.routes.tags import ApiTag

companies_router = APIRouter(
    prefix="/api/companies",
    tags=[ApiTag.COMPANIES],
)

CompanyId = Annotated[int, Path(description="Identificador da empresa")]
FactoryId = Annotated[int, Path(description="Identificador da fábrica")]
ContractId = Annotated[int, Path(description="Identificador do contrato")]


@companies_router.get(
    "",
    response_model=CompanyRoomDTO,
    summary="Listar as empresas da partida",
    description="O que a sala vê de cada empresa (nome, dono, setor, fatia e nota), o mercado de cada setor, o capital mínimo para fundar e até quando quem consulta não pode fundar.",
)
def get_companies(simulation: ActiveSimulation, player: CurrentPlayer):
    return simulation.get_companies(player)


@companies_router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=CompanyPanelDTO,
    summary="Fundar uma empresa",
    description="O ticker tem quatro letras e o 3. O capital sai do caixa pessoal, vira as ações do dono, e a primeira fábrica vem com a fundação, já funcionando.",
)
def found_company(
    simulation: ActiveSimulation, player: CurrentPlayer, payload: CompanyFoundRequest
):
    return simulation.found_company(player, payload)


@companies_router.get(
    "/ticker-check",
    response_model=FundTickerCheckDTO,
    summary="Conferir a sigla de uma empresa",
    description="Diz se a sigla está livre, fora do formato (quatro letras e 3) ou é de um ativo, o de outra empresa incluído. Não altera nada.",
)
def check_company_ticker(
    simulation: ActiveSimulation, player: CurrentPlayer, ticker: str
):
    return simulation.check_company_ticker(player, ticker)


@companies_router.get(
    "/ranking",
    response_model=CompanyRankingDTO,
    summary="Ver o ranking dos setores",
    description="A fatia de cada empresa no setor dela, com os concorrentes do computador. Qualquer jogador da partida consulta.",
)
def get_company_ranking(simulation: ActiveSimulation, player: CurrentPlayer):
    return simulation.get_company_ranking(player)


@companies_router.get(
    "/{company_id}",
    response_model=CompanyPanelDTO,
    summary="Ler o painel da empresa",
    description="O plano de agora e o do mês seguinte, a qualidade, o balanço, as fábricas, o último mês fechado e o mercado do setor. Só o dono.",
)
def get_company(
    simulation: ActiveSimulation, player: CurrentPlayer, company_id: CompanyId
):
    return simulation.get_company(player, company_id)


@companies_router.get(
    "/{company_id}/months",
    response_model=CompanyHistoryDTO,
    summary="Ler o histórico mensal da empresa",
    description="Os meses fechados, do mais antigo ao mais novo. Só o dono.",
)
def get_company_months(
    simulation: ActiveSimulation, player: CurrentPlayer, company_id: CompanyId
):
    return simulation.get_company_months(player, company_id)


@companies_router.post(
    "/{company_id}/contributions",
    response_model=CompanyContributionResponse,
    summary="Aportar na empresa",
    description="O dono passa caixa da própria carteira à empresa e recebe ações ao patrimônio por ação do dia.",
)
def contribute_to_company(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    company_id: CompanyId,
    payload: CompanyContributionRequest,
):
    return simulation.contribute_to_company(player, company_id, payload)


@companies_router.put(
    "/{company_id}/plan",
    response_model=CompanyPanelDTO,
    summary="Mudar o plano",
    description="O preço, a produção do mês, o gasto com qualidade e a retirada do lucro. Vale no mês seguinte.",
)
def change_company_plan(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    company_id: CompanyId,
    payload: CompanyPlanRequest,
):
    return simulation.change_company_plan(player, company_id, payload)


@companies_router.get(
    "/{company_id}/plan-preview",
    response_model=CompanyPlanPreviewDTO,
    summary="Simular um plano",
    description="O que o plano venderia e lucraria no mês de hoje, o estoque que sobra e o que seguraria a venda. Não altera nada. Só o dono.",
)
def preview_company_plan(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    company_id: CompanyId,
    price: Annotated[Decimal, Query(gt=0, decimal_places=2)],
    production: Annotated[int, Query(ge=0)],
    quality_budget: Annotated[Decimal, Query(ge=0, decimal_places=2)],
    payout: Annotated[Decimal, Query(ge=0, le=1, decimal_places=4)],
):
    plan = CompanyPlanDTO(
        price=price,
        production=production,
        quality_budget=quality_budget,
        payout=payout,
    )
    return simulation.watch_preview(COMPANY_PLAN, player, str(company_id), (plan,))


@companies_router.post(
    "/{company_id}/factories",
    status_code=status.HTTP_201_CREATED,
    response_model=CompanyPanelDTO,
    summary="Abrir uma fábrica",
    description="A fábrica sai do caixa da empresa e fica pronta em 6 meses.",
)
def open_company_factory(
    simulation: ActiveSimulation, player: CurrentPlayer, company_id: CompanyId
):
    return simulation.open_company_factory(player, company_id)


@companies_router.delete(
    "/{company_id}/factories/{factory_id}",
    response_model=CompanyPanelDTO,
    summary="Fechar uma fábrica",
    description="Devolve metade do valor contábil ao caixa e paga 3 folhas de rescisão.",
)
def close_company_factory(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    company_id: CompanyId,
    factory_id: FactoryId,
):
    return simulation.close_company_factory(player, company_id, factory_id)


# =========================
# Contratos de fornecimento
# =========================


@companies_router.get(
    "/{company_id}/contracts",
    response_model=CompanyContractsDTO,
    summary="Ver os contratos de fornecimento",
    description="Os contratos da empresa, as empresas com quem ela pode fechar um e a faixa do preço em torno do de mercado. Só o dono.",
)
def get_company_contracts(
    simulation: ActiveSimulation, player: CurrentPlayer, company_id: CompanyId
):
    return simulation.get_company_contracts(player, company_id)


@companies_router.post(
    "/{company_id}/contracts",
    status_code=status.HTTP_201_CREATED,
    response_model=CompanyContractsDTO,
    summary="Propor um contrato de fornecimento",
    description="Preço e quantidade fixos por 6 meses, entre a indústria e o varejo ou a construtora, com o preço a até 30% do de mercado. A outra ponta aceita ou recusa. Só o dono.",
)
def propose_supply_contract(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    company_id: CompanyId,
    payload: SupplyContractRequest,
):
    return simulation.propose_supply_contract(player, company_id, payload)


@companies_router.post(
    "/{company_id}/contracts/{contract_id}/accept",
    response_model=CompanyContractsDTO,
    summary="Aceitar um contrato de fornecimento",
    description="A outra ponta aceita a proposta, e o contrato começa no primeiro dia do mês seguinte. Só o dono.",
)
def accept_supply_contract(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    company_id: CompanyId,
    contract_id: ContractId,
):
    return simulation.accept_supply_contract(player, company_id, contract_id)


@companies_router.post(
    "/{company_id}/contracts/{contract_id}/refuse",
    response_model=CompanyContractsDTO,
    summary="Recusar um contrato de fornecimento",
    description="A outra ponta recusa a proposta, ou quem propôs a retira, e ela se encerra. Só o dono.",
)
def refuse_supply_contract(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    company_id: CompanyId,
    contract_id: ContractId,
):
    return simulation.refuse_supply_contract(player, company_id, contract_id)


@companies_router.post(
    "/{company_id}/contracts/{contract_id}/break",
    response_model=CompanyContractsDTO,
    summary="Romper um contrato de fornecimento",
    description="Quem rompe paga a multa de 20% de tudo o que falta entregar. Só o dono.",
)
def break_supply_contract(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    company_id: CompanyId,
    contract_id: ContractId,
):
    return simulation.break_supply_contract(player, company_id, contract_id)


# =========================
# Dívida em debêntures
# =========================


@companies_router.get(
    "/{company_id}/debt",
    response_model=CompanyDebtDTO,
    summary="Ver a dívida da empresa",
    description="A nota de risco, o que a empresa deve, o quanto ainda pode emitir, a taxa da nota de hoje e as emissões. Só o dono.",
)
def get_company_debt(
    simulation: ActiveSimulation, player: CurrentPlayer, company_id: CompanyId
):
    return simulation.get_company_debt(player, company_id)


@companies_router.get(
    "/{company_id}/debt/preview",
    response_model=CompanyDebtPreviewDTO,
    summary="Prever uma emissão de debêntures",
    description="A nota depois da emissão, o adicional sobre o CDI que ela paga e os juros por mês. Não altera nada. Só o dono.",
)
def preview_company_debt(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    company_id: CompanyId,
    volume: Annotated[Decimal, Query(gt=0, decimal_places=2)],
    term_months: Annotated[
        int, Query(ge=MIN_DEBENTURE_TERM_MONTHS, le=MAX_DEBENTURE_TERM_MONTHS)
    ],
):
    # A nota, a taxa e os juros do mês saem iguais em qualquer prazo da faixa
    return simulation.watch_preview(COMPANY_DEBT, player, str(company_id), (volume,))


@companies_router.post(
    "/{company_id}/debentures",
    status_code=status.HTTP_201_CREATED,
    response_model=CompanyDebtDTO,
    summary="Emitir debêntures",
    description="Põe à venda um título de dívida da empresa, de 24 a 60 meses, a CDI mais o adicional da nota. Só o dono.",
)
def issue_company_debentures(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    company_id: CompanyId,
    payload: CompanyDebentureRequest,
):
    return simulation.issue_company_debentures(player, company_id, payload)


# =========================
# Ações na bolsa
# =========================


@companies_router.get(
    "/{company_id}/shares",
    response_model=CompanySharesDTO,
    summary="Ver as ações de uma empresa",
    description="O preço com a conta do prêmio (patrimônio por ação, retorno sobre o patrimônio e SELIC), quem tem as ações e a oferta, a emissão e a recompra em curso. Qualquer jogador da partida consulta.",
)
def get_company_shares(
    simulation: ActiveSimulation, player: CurrentPlayer, company_id: CompanyId
):
    return simulation.get_company_shares(player, company_id)


@companies_router.post(
    "/{company_id}/offer",
    response_model=CompanySharesDTO,
    summary="Abrir o capital da empresa",
    description=f"O dono põe ações novas à venda ao patrimônio por ação do dia, por {OFFER_SESSIONS} pregões. Abre uma vez só.",
)
def open_company_offer(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    company_id: CompanyId,
    payload: FundOfferRequest,
):
    return simulation.open_company_offer(player, company_id, payload)


@companies_router.delete(
    "/{company_id}/offer",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Encerrar a oferta da empresa",
    description="O que não vendeu não é emitido. Só o dono.",
)
def close_company_offer(
    simulation: ActiveSimulation, player: CurrentPlayer, company_id: CompanyId
):
    simulation.close_company_offer(player, company_id)


@companies_router.get(
    "/{company_id}/offer/preview",
    response_model=CompanyOfferPreviewDTO,
    summary="Prever a abertura de capital",
    description="O que entra no caixa, o que o formador de mercado subscreve e o controle do dono depois. Só o dono consulta; não altera nada.",
)
def preview_company_offer(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    company_id: CompanyId,
    quotas: Annotated[int, Query(gt=0)],
):
    return simulation.watch_preview(COMPANY_OFFER, player, str(company_id), (quotas,))


@companies_router.post(
    "/{company_id}/issuance",
    status_code=status.HTTP_201_CREATED,
    response_model=FundIssuanceDTO,
    summary="Emitir ações",
    description="Ações novas ao patrimônio por ação do dia: os acionistas compram primeiro e a sobra abre a todos. Só o dono.",
)
def announce_company_issuance(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    company_id: CompanyId,
    payload: FundIssuanceRequest,
):
    return simulation.announce_company_issuance(player, company_id, payload)


@companies_router.get(
    "/{company_id}/issuance/preview",
    response_model=CompanyIssuancePreviewDTO,
    summary="Prever uma emissão de ações",
    description="O que entra no caixa, o controle do dono e quanto o público de fora compra da sobra. Só o dono consulta; não altera nada.",
)
def preview_company_issuance(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    company_id: CompanyId,
    quotas: Annotated[int, Query(gt=0)],
):
    return simulation.watch_preview(
        COMPANY_ISSUANCE, player, str(company_id), (quotas,)
    )


@companies_router.post(
    "/{company_id}/issuance/subscriptions",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Comprar ações com preferência",
    description="O acionista compra dentro do direito que resta, ao preço fixo do anúncio, com o caixa pessoal.",
)
def subscribe_company_issuance(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    company_id: CompanyId,
    payload: FundIssuanceSubscriptionRequest,
):
    simulation.subscribe_company_issuance(player, company_id, payload)


@companies_router.get(
    "/{company_id}/issuance/subscription-preview",
    response_model=FundIssuanceSubscriptionPreviewDTO,
    summary="Prever a compra na preferência",
    description="O custo, o teto que o caixa paga e a parte de quem consulta depois; não altera nada.",
)
def preview_company_subscription(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    company_id: CompanyId,
    quotas: Annotated[int, Query(gt=0)],
):
    return simulation.watch_preview(
        COMPANY_SUBSCRIPTION, player, str(company_id), (quotas,)
    )


@companies_router.post(
    "/{company_id}/buyback",
    status_code=status.HTTP_201_CREATED,
    response_model=FundBuybackDTO,
    summary="Abrir uma recompra de ações",
    description="Uma ordem de compra da empresa no livro; as ações compradas deixam de existir. Só o dono.",
)
def open_company_buyback(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    company_id: CompanyId,
    payload: FundBuybackRequest,
):
    return simulation.open_company_buyback(player, company_id, payload)


@companies_router.delete(
    "/{company_id}/buyback",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Cancelar a recompra",
    description="O caixa reservado volta; o que já foi comprado segue queimado. Só o dono.",
)
def cancel_company_buyback(
    simulation: ActiveSimulation, player: CurrentPlayer, company_id: CompanyId
):
    simulation.cancel_company_buyback(player, company_id)


@companies_router.get(
    "/{company_id}/buyback/preview",
    response_model=CompanyBuybackPreviewDTO,
    summary="Prever uma recompra de ações",
    description="O custo ao preço máximo, o quanto a empresa pode gastar e o controle do dono. Só o dono consulta; não altera nada.",
)
def preview_company_buyback(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    company_id: CompanyId,
    quantity: Annotated[int, Query(gt=0)],
    max_price: Annotated[Decimal, Query(gt=0, decimal_places=2)],
):
    return simulation.watch_preview(
        COMPANY_BUYBACK, player, str(company_id), (quantity, max_price)
    )


@companies_router.post(
    "/{company_id}/assembly",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Convocar a assembleia de troca de dono",
    description=f"Quem tem 10% ou mais das ações convoca, indicando a si mesmo ou um aliado jogador para o comando. Indicado o próprio convocador, a votação abre já por {ASSEMBLY_SESSIONS} pregões; um aliado tem {INVITE_SESSIONS} pregões para aceitar. Uma assembleia a cada 3 meses por empresa.",
)
def convene_company_assembly(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    company_id: CompanyId,
    payload: FundAssemblyConveneRequest,
):
    simulation.convene_company_assembly(player, company_id, payload)


@companies_router.delete(
    "/{company_id}/assembly",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Cancelar o convite da assembleia de uma empresa",
    description="Quem convocou cancela o convite que o aliado ainda não respondeu. O cancelamento não conta no intervalo entre assembleias.",
)
def cancel_company_assembly(
    simulation: ActiveSimulation, player: CurrentPlayer, company_id: CompanyId
):
    simulation.cancel_company_assembly(player, company_id)


@companies_router.post(
    "/{company_id}/assembly/acceptance",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Aceitar o convite da assembleia de uma empresa",
    description="O aliado indicado aceita e a votação abre, com quem convocou a favor.",
)
def accept_company_assembly_invite(
    simulation: ActiveSimulation, player: CurrentPlayer, company_id: CompanyId
):
    simulation.answer_company_assembly_invite(player, company_id, True)


@companies_router.post(
    "/{company_id}/assembly/refusal",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Recusar o convite da assembleia de uma empresa",
    description="O aliado indicado recusa e a assembleia se encerra, sem contar no intervalo entre assembleias.",
)
def refuse_company_assembly_invite(
    simulation: ActiveSimulation, player: CurrentPlayer, company_id: CompanyId
):
    simulation.answer_company_assembly_invite(player, company_id, False)


@companies_router.put(
    "/{company_id}/assembly/vote",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Votar na assembleia de uma empresa",
    description="O acionista vota a favor ou contra a troca de dono, e muda o voto até o fim da votação. O peso é o das ações dele no fechamento do último pregão. O dono não vota e as ações dele contam contra.",
)
def vote_company_assembly(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    company_id: CompanyId,
    payload: FundAssemblyVoteRequest,
):
    simulation.vote_company_assembly(player, company_id, payload)
