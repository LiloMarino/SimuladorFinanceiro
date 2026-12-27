"""Rotas da expansão Banco: a sala vê o que é público de cada banco e as ações dele; só o dono
vê o painel, muda o plano e opera as ações."""

from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Path, Query, status

from backend.core.dto.bank import (
    BankBuybackPreviewDTO,
    BankCapturePreviewDTO,
    BankCaptureRequest,
    BankContributionRequest,
    BankContributionResponse,
    BankCreditRequest,
    BankFoundRequest,
    BankHistoryDTO,
    BankIssuancePreviewDTO,
    BankLendingPreviewDTO,
    BankLendingRequest,
    BankOfferPreviewDTO,
    BankPanelDTO,
    BankPayoutRequest,
    BankRoomDTO,
    BankSharesDTO,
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
from backend.core.enum import BankProduct
from backend.features.simulation.fund_preview_feed import (
    BANK_BUYBACK,
    BANK_ISSUANCE,
    BANK_OFFER,
    BANK_SUBSCRIPTION,
)
from backend.routes.dependencies import ActiveSimulation, CurrentPlayer
from backend.routes.tags import ApiTag

banks_router = APIRouter(prefix="/api/banks", tags=[ApiTag.BANKS])

BankId = Annotated[int, Path(description="Identificador do banco")]


@banks_router.get(
    "",
    response_model=BankRoomDTO,
    summary="Listar os bancos da partida",
    description="O que a sala vê de cada banco (nome, dono, Basileia, crédito e captação), o capital mínimo para fundar e até quando quem consulta não pode fundar.",
)
def get_banks(simulation: ActiveSimulation, player: CurrentPlayer):
    return simulation.get_banks(player)


@banks_router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=BankPanelDTO,
    summary="Fundar um banco",
    description="O ticker tem quatro letras e o 3. O capital sai do caixa pessoal e vira as ações do dono na mesma operação. Um banco por jogador.",
)
def found_bank(
    simulation: ActiveSimulation, player: CurrentPlayer, payload: BankFoundRequest
):
    return simulation.found_bank(player, payload)


@banks_router.get(
    "/ticker-check",
    response_model=FundTickerCheckDTO,
    summary="Conferir a sigla de um banco",
    description="Diz se a sigla está livre, fora do formato (quatro letras e 3) ou é de um ativo, o de outro banco incluído. Não altera nada.",
)
def check_bank_ticker(simulation: ActiveSimulation, player: CurrentPlayer, ticker: str):
    return simulation.check_bank_ticker(player, ticker)


@banks_router.get(
    "/{bank_id}",
    response_model=BankPanelDTO,
    summary="Ler o painel do banco",
    description="Balanço, Basileia, crédito por linha e nota com os juros de hoje, emissões, mês corrente e o que prende o crédito novo. Só o dono.",
)
def get_bank(simulation: ActiveSimulation, player: CurrentPlayer, bank_id: BankId):
    return simulation.get_bank(player, bank_id)


@banks_router.get(
    "/{bank_id}/months",
    response_model=BankHistoryDTO,
    summary="Ler o histórico mensal do banco",
    description="Os meses fechados, do mais antigo ao mais novo, e o retorno sobre o patrimônio dos últimos 12 deles, sem anualizar. Só o dono.",
)
def get_bank_months(
    simulation: ActiveSimulation, player: CurrentPlayer, bank_id: BankId
):
    return simulation.get_bank_months(player, bank_id)


@banks_router.get(
    "/{bank_id}/capture-preview",
    response_model=BankCapturePreviewDTO,
    summary="Simular a taxa de um título",
    description="Quanto o público de fora quer ter no título a esta taxa, quanto já tem e quanto entraria ou sairia em um mês, com os outros bancos de hoje disputando e sem contar o volume do plano, o lastro nem a Basileia do banco. Não altera nada. Só o dono.",
)
def preview_bank_capture(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    bank_id: BankId,
    product: BankProduct,
    rate: Annotated[Decimal, Query(ge=0, description="Fração do CDI")],
):
    return simulation.preview_bank_capture(player, bank_id, product, rate)


@banks_router.post(
    "/{bank_id}/contributions",
    response_model=BankContributionResponse,
    summary="Aportar no banco",
    description="O dono passa caixa da própria carteira ao banco e recebe ações ao patrimônio por ação do dia. Recusado enquanto o dono governa.",
)
def contribute_to_bank(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    bank_id: BankId,
    payload: BankContributionRequest,
):
    return simulation.contribute_to_bank(player, bank_id, payload)


@banks_router.put(
    "/{bank_id}/capture",
    response_model=BankPanelDTO,
    summary="Mudar a captação",
    description="Os quatro títulos: à venda ou não, taxa em fração do CDI (CDB até 1,30; LCI e LCA até 1,10) e volume por mês. Vale do próximo pregão em diante, com emissão nova. Recusado enquanto o dono governa.",
)
def change_bank_capture(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    bank_id: BankId,
    payload: BankCaptureRequest,
):
    return simulation.change_bank_capture(player, bank_id, payload)


@banks_router.put(
    "/{bank_id}/credit",
    response_model=BankPanelDTO,
    summary="Mudar o crédito",
    description="A divisão do crédito novo por nota e por linha (cada uma soma 1), a Basileia mirada (a partir de 0,105) e o caixa guardado em fração do CDB diário. Recusado enquanto o dono governa.",
)
def change_bank_credit(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    bank_id: BankId,
    payload: BankCreditRequest,
):
    return simulation.change_bank_credit(player, bank_id, payload)


@banks_router.get(
    "/{bank_id}/lending-preview",
    response_model=BankLendingPreviewDTO,
    summary="Simular o empréstimo aos jogadores",
    description="O juro de hoje de cada nota no crédito comum e num banco com este desconto, o mínimo do dia e o caixa que a reserva separa. Não altera nada. Só o dono.",
)
def preview_bank_lending(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    bank_id: BankId,
    discount: Annotated[
        Decimal, Query(ge=0, description="Pontos ao ano em fração: 0.02 é 2 pontos")
    ],
    reserve: Annotated[
        Decimal,
        Query(ge=0, le=1, description="Fração do patrimônio: 0.25 é um quarto"),
    ],
):
    return simulation.preview_bank_lending(player, bank_id, discount, reserve)


@banks_router.put(
    "/{bank_id}/lending",
    response_model=BankPanelDTO,
    summary="Mudar o empréstimo aos jogadores",
    description="Se o banco empresta a quem joga, o desconto, em pontos ao ano, sobre o juro da nota de quem pede e a parte do patrimônio reservada em caixa a esses pedidos. O juro vale para os pedidos feitos dali em diante, e a reserva, a partir do próximo pregão. Recusado enquanto o dono governa.",
)
def change_bank_lending(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    bank_id: BankId,
    payload: BankLendingRequest,
):
    return simulation.change_bank_lending(player, bank_id, payload)


@banks_router.put(
    "/{bank_id}/payout",
    response_model=BankPanelDTO,
    summary="Mudar a retirada do lucro",
    description="A fração do lucro de cada mês que o dono retira, de 0 a 1. Recusado enquanto o dono governa.",
)
def change_bank_payout(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    bank_id: BankId,
    payload: BankPayoutRequest,
):
    return simulation.change_bank_payout(player, bank_id, payload)


# =========================
# Ações na bolsa
# =========================


@banks_router.get(
    "/{bank_id}/shares",
    response_model=BankSharesDTO,
    summary="Ver as ações de um banco",
    description="O preço com a conta do prêmio (patrimônio por ação, retorno sobre o patrimônio e SELIC), quem tem as ações e a oferta, a emissão e a recompra em curso. Qualquer jogador da partida consulta.",
)
def get_bank_shares(
    simulation: ActiveSimulation, player: CurrentPlayer, bank_id: BankId
):
    return simulation.get_bank_shares(player, bank_id)


@banks_router.post(
    "/{bank_id}/offer",
    response_model=BankSharesDTO,
    summary="Abrir o capital do banco",
    description="O dono põe ações novas à venda ao patrimônio por ação do dia, por 5 pregões. Abre uma vez só.",
)
def open_bank_offer(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    bank_id: BankId,
    payload: FundOfferRequest,
):
    return simulation.open_bank_offer(player, bank_id, payload)


@banks_router.delete(
    "/{bank_id}/offer",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Encerrar a oferta do banco",
    description="O que não vendeu não é emitido. Só o dono.",
)
def close_bank_offer(
    simulation: ActiveSimulation, player: CurrentPlayer, bank_id: BankId
):
    simulation.close_bank_offer(player, bank_id)


@banks_router.get(
    "/{bank_id}/offer/preview",
    response_model=BankOfferPreviewDTO,
    summary="Prever a abertura de capital",
    description="O que entra no caixa, o que o formador de mercado subscreve, o controle do dono e a Basileia depois. Só o dono consulta; não altera nada.",
)
def preview_bank_offer(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    bank_id: BankId,
    quotas: Annotated[int, Query(gt=0)],
):
    return simulation.watch_fund_preview(BANK_OFFER, player, bank_id, (quotas,))


@banks_router.post(
    "/{bank_id}/issuance",
    status_code=status.HTTP_201_CREATED,
    response_model=FundIssuanceDTO,
    summary="Emitir ações",
    description="Ações novas ao patrimônio por ação do dia: os acionistas compram primeiro e a sobra abre a todos. Só o dono.",
)
def announce_bank_issuance(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    bank_id: BankId,
    payload: FundIssuanceRequest,
):
    return simulation.announce_bank_issuance(player, bank_id, payload)


@banks_router.get(
    "/{bank_id}/issuance/preview",
    response_model=BankIssuancePreviewDTO,
    summary="Prever uma emissão de ações",
    description="O que entra no caixa, o controle do dono, a Basileia depois e quanto o público de fora compra da sobra. Só o dono consulta; não altera nada.",
)
def preview_bank_issuance(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    bank_id: BankId,
    quotas: Annotated[int, Query(gt=0)],
):
    return simulation.watch_fund_preview(BANK_ISSUANCE, player, bank_id, (quotas,))


@banks_router.post(
    "/{bank_id}/issuance/subscriptions",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Comprar ações com preferência",
    description="O acionista compra dentro do direito que resta, ao preço fixo do anúncio, com o caixa pessoal.",
)
def subscribe_bank_issuance(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    bank_id: BankId,
    payload: FundIssuanceSubscriptionRequest,
):
    simulation.subscribe_bank_issuance(player, bank_id, payload)


@banks_router.get(
    "/{bank_id}/issuance/subscription-preview",
    response_model=FundIssuanceSubscriptionPreviewDTO,
    summary="Prever a compra na preferência",
    description="O custo, o teto que o caixa paga e a parte de quem consulta depois; não altera nada.",
)
def preview_bank_subscription(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    bank_id: BankId,
    quotas: Annotated[int, Query(gt=0)],
):
    return simulation.watch_fund_preview(BANK_SUBSCRIPTION, player, bank_id, (quotas,))


@banks_router.post(
    "/{bank_id}/buyback",
    status_code=status.HTTP_201_CREATED,
    response_model=FundBuybackDTO,
    summary="Abrir uma recompra de ações",
    description="Uma ordem de compra do banco no livro; as ações compradas deixam de existir. O gasto cabe no capital acima da Basileia mínima e no caixa além do guardado. Só o dono.",
)
def open_bank_buyback(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    bank_id: BankId,
    payload: FundBuybackRequest,
):
    return simulation.open_bank_buyback(player, bank_id, payload)


@banks_router.delete(
    "/{bank_id}/buyback",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Cancelar a recompra",
    description="O caixa reservado volta; o que já foi comprado segue queimado. Só o dono.",
)
def cancel_bank_buyback(
    simulation: ActiveSimulation, player: CurrentPlayer, bank_id: BankId
):
    simulation.cancel_bank_buyback(player, bank_id)


@banks_router.get(
    "/{bank_id}/buyback/preview",
    response_model=BankBuybackPreviewDTO,
    summary="Prever uma recompra de ações",
    description="O custo ao preço máximo, o quanto o banco pode gastar, a Basileia depois e o controle do dono. Só o dono consulta; não altera nada.",
)
def preview_bank_buyback(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    bank_id: BankId,
    quantity: Annotated[int, Query(gt=0)],
    max_price: Annotated[Decimal, Query(gt=0, decimal_places=2)],
):
    return simulation.watch_fund_preview(
        BANK_BUYBACK, player, bank_id, (quantity, max_price)
    )


@banks_router.post(
    "/{bank_id}/assembly",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Convocar a assembleia de troca de dono",
    description="Quem tem 10% ou mais das ações convoca, indicando a si mesmo ou um aliado jogador para o comando. Quem já tem um banco não pode ser indicado. Indicado o próprio convocador, a votação abre já por 5 pregões; um aliado tem 5 pregões para aceitar. Uma assembleia a cada 3 meses por banco.",
)
def convene_bank_assembly(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    bank_id: BankId,
    payload: FundAssemblyConveneRequest,
):
    simulation.convene_bank_assembly(player, bank_id, payload)


@banks_router.delete(
    "/{bank_id}/assembly",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Cancelar o convite da assembleia de um banco",
    description="Quem convocou cancela o convite que o aliado ainda não respondeu. O cancelamento não conta no intervalo entre assembleias.",
)
def cancel_bank_assembly(
    simulation: ActiveSimulation, player: CurrentPlayer, bank_id: BankId
):
    simulation.cancel_bank_assembly(player, bank_id)


@banks_router.post(
    "/{bank_id}/assembly/acceptance",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Aceitar o convite da assembleia de um banco",
    description="O aliado indicado aceita e a votação abre, com quem convocou a favor. Quem já tem um banco não assume outro.",
)
def accept_bank_assembly_invite(
    simulation: ActiveSimulation, player: CurrentPlayer, bank_id: BankId
):
    simulation.answer_bank_assembly_invite(player, bank_id, True)


@banks_router.post(
    "/{bank_id}/assembly/refusal",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Recusar o convite da assembleia de um banco",
    description="O aliado indicado recusa e a assembleia se encerra, sem contar no intervalo entre assembleias.",
)
def refuse_bank_assembly_invite(
    simulation: ActiveSimulation, player: CurrentPlayer, bank_id: BankId
):
    simulation.answer_bank_assembly_invite(player, bank_id, False)


@banks_router.put(
    "/{bank_id}/assembly/vote",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Votar na assembleia de um banco",
    description="O acionista vota a favor ou contra a troca de dono, e muda o voto até o fim da votação. O peso é o das ações dele no fechamento do último pregão. O dono não vota e as ações dele contam contra.",
)
def vote_bank_assembly(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    bank_id: BankId,
    payload: FundAssemblyVoteRequest,
):
    simulation.vote_bank_assembly(player, bank_id, payload)
