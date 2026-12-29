from datetime import date
from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Path, Query, Response, status

from backend.core import repository
from backend.core.dto.fund import (
    ClosedFundSummaryDTO,
    DistributionRate,
    FundAccountDTO,
    FundAssemblyConveneRequest,
    FundAssemblyFeeProposalRequest,
    FundAssemblyVoteRequest,
    FundAudiencesDTO,
    FundBuybackPreviewDTO,
    FundBuybackRequest,
    FundComanagerInviteRequest,
    FundComanagerShareRequest,
    FundContributionRequest,
    FundContributionResponse,
    FundDirectedIssuanceDTO,
    FundDirectedIssuancePreviewDTO,
    FundDirectedIssuanceRequest,
    FundDistributionRequest,
    FundFeesRequest,
    FundFoundRequest,
    FundIssuancePreviewDTO,
    FundIssuanceRequest,
    FundIssuanceSubscriptionPreviewDTO,
    FundIssuanceSubscriptionRequest,
    FundLeverageRulesDTO,
    FundMergePreviewDTO,
    FundMergeProposalRequest,
    FundMonthlyReportDTO,
    FundOfferRequest,
    FundOffersDTO,
    FundPageDTO,
    FundReturnsDTO,
    FundRiskTypeRequest,
    FundRoomItemDTO,
    FundSummaryDTO,
    FundTickerCheckDTO,
    FundYearDTO,
)
from backend.core.dto.strategy import (
    MyStrategyDTO,
    SetStrategyRequestDTO,
    StrategyLogPageDTO,
    StrategyViewDTO,
    StrategyViewRequestDTO,
)
from backend.core.dto.venture import (
    FundBuybackDTO,
    FundIssuanceDTO,
)
from backend.core.repository.strategy import LogFilter
from backend.features.funds.leverage_limit import leverage_rules
from backend.features.simulation.fund_preview_kinds import (
    AUDIENCES,
    BUYBACK,
    DIRECTED,
    ISSUANCE,
    MERGE,
    SUBSCRIPTION,
)
from backend.features.simulation.strategy_preview_kinds import STRATEGY_VIEW
from backend.features.ventures.assembly import ASSEMBLY_SESSIONS, INVITE_SESSIONS
from backend.features.ventures.offer import OFFER_SESSIONS
from backend.routes.dependencies import ActiveSimulation, CurrentPlayer, CurrentUser
from backend.routes.tags import ApiTag

funds_router = APIRouter(prefix="/api/funds", tags=[ApiTag.FUNDS])


@funds_router.get(
    "",
    response_model=list[FundRoomItemDTO],
    summary="Listar as gestoras da partida",
    description="Cada gestora com os termos, o PL por cota de agora, o preço de ranking e as cotas de quem consulta.",
)
def get_funds(simulation: ActiveSimulation, player: CurrentPlayer):
    return simulation.get_funds(player)


@funds_router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=FundSummaryDTO,
    summary="Fundar uma gestora",
    description="O ticker tem quatro letras e o sufixo 11 e fica reservado ao fundador. A gestora nasce sem cotas: o gestor integraliza antes de abrir a oferta.",
)
def found_fund(
    simulation: ActiveSimulation, player: CurrentPlayer, payload: FundFoundRequest
):
    return simulation.found_fund(player, payload)


@funds_router.get(
    "/accounts",
    response_model=list[FundAccountDTO],
    summary="Listar as contas com que o jogador opera",
    description="A conta pessoal primeiro e depois cada gestora que o jogador gere, com o caixa de cada uma e o último dia do congelamento, quando o gestor governa o país.",
)
def get_fund_accounts(simulation: ActiveSimulation, player: CurrentPlayer):
    return simulation.get_fund_accounts(player)


@funds_router.get(
    "/offers",
    response_model=FundOffersDTO,
    summary="Listar as ofertas públicas",
    description="A preferência de quem consulta nas emissões abertas, as vendas abertas a qualquer investidor (oferta de abertura de gestora nova e sobra de emissão) e as encerradas com o preço da cota hoje ao lado do preço da oferta.",
)
def get_fund_offers(simulation: ActiveSimulation, player: CurrentPlayer):
    return simulation.get_fund_offers(player)


@funds_router.get(
    "/ticker-check",
    response_model=FundTickerCheckDTO,
    summary="Conferir a sigla de uma gestora",
    description="Diz se a sigla está livre, fora do formato (quatro letras e 11), é de um ativo ou já é de uma gestora (com o nome do dono). Não altera nada.",
)
def check_fund_ticker(simulation: ActiveSimulation, player: CurrentPlayer, ticker: str):
    return simulation.check_fund_ticker(player, ticker)


@funds_router.get(
    "/leverage-rules",
    response_model=FundLeverageRulesDTO,
    summary="Ler os tipos de gestora e o limite de cada um",
    description="A fração do patrimônio que cada tipo deixa prender em venda a descoberto e compra com margem, e a fração das cotas que o gestor e os co-gestores precisam ter juntos para alavancar. Vale em toda partida, inclusive antes de ela começar.",
)
def get_fund_leverage_rules():
    return leverage_rules()


@funds_router.get(
    "/closed",
    response_model=list[ClosedFundSummaryDTO],
    summary="Listar as gestoras encerradas",
    description="As gestoras da partida que quebraram ou foram incorporadas, da saída mais recente à mais antiga, para abrir a página de consulta de cada uma. Só quem joga a partida.",
)
def get_closed_funds(simulation: ActiveSimulation, _player: CurrentPlayer):
    return simulation.get_closed_funds()


@funds_router.get(
    "/{fund_id}",
    response_model=FundPageDTO,
    summary="Detalhar uma gestora",
    description="Quem tem as cotas, a composição, o desempenho de 12 meses contra o CDI, a série de preço e PL, o último relatório mensal, as taxas, os movimentos, a oferta em andamento e as cotas de quem consulta. A carteira posição a posição e o quanto o gestor vende sem perder o controle só vêm para o gestor. A gestora que quebrou ou foi incorporada responde só para consulta, com a situação em `status`: o dia, quem geria, o que aconteceu com as cotas de quem consulta e a série da cota.",
)
def get_fund(simulation: ActiveSimulation, player: CurrentPlayer, fund_id: int):
    return simulation.get_fund(player, fund_id)


@funds_router.get(
    "/{fund_id}/reports/{month}",
    response_model=FundMonthlyReportDTO,
    summary="Ler o relatório de um mês da gestora",
    description="O relatório do mês fechado (formato aaaa-mm): as posições do último pregão, o PL por cota contra o CDI, o rendimento, as taxas pagas e as operações do mês. Qualquer jogador da sala lê; o mês só existe depois da virada seguinte à oferta.",
)
def get_fund_report(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    fund_id: int,
    month: Annotated[str, Path(pattern=r"^\d{4}-(0[1-9]|1[0-2])$")],
):
    return simulation.get_fund_report(fund_id, date.fromisoformat(f"{month}-01"))


@funds_router.get(
    "/{fund_id}/months",
    response_model=FundYearDTO | None,
    summary="Ler o lucro da gestora num ano",
    description="Os meses fechados do ano (sem `year`, o do último mês fechado): o lucro realizado, o que foi pago e a parte distribuída, em reais e por cota, os totais do ano e do anterior e os anos que existem. Vazio antes do primeiro mês fechado; qualquer jogador da sala lê.",
)
def get_fund_year(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    fund_id: int,
    year: Annotated[int | None, Query()] = None,
):
    return simulation.get_fund_year(fund_id, year)


@funds_router.get(
    "/{fund_id}/returns",
    response_model=FundReturnsDTO,
    summary="Ler o retorno da gestora contra o CDI",
    description="Quanto R$ 100 viraram na gestora (patrimônio por cota mais rendimentos pagos) e no CDI, no fim de cada mês fechado, nos últimos 12 meses e desde a abertura da oferta, com o lucro e o pago por cota dos últimos 12 meses. Qualquer jogador da sala lê.",
)
def get_fund_returns(simulation: ActiveSimulation, player: CurrentPlayer, fund_id: int):
    return simulation.get_fund_returns(fund_id)


@funds_router.post(
    "/{fund_id}/contributions",
    response_model=FundContributionResponse,
    summary="Integralizar a gestora",
    description="O gestor passa caixa e ações da própria carteira à gestora e recebe cotas ao patrimônio líquido do dia (100 por cota na primeira integralização). Só vale antes da oferta pública.",
)
def contribute_to_fund(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    fund_id: int,
    payload: FundContributionRequest,
):
    return simulation.contribute_to_fund(player, fund_id, payload)


@funds_router.post(
    "/{fund_id}/offer",
    response_model=FundSummaryDTO,
    summary="Abrir a oferta pública",
    description=f"Põe à venda, ao patrimônio líquido do dia, a quantidade de cotas informada. A oferta abre uma vez só, lista a cota no mercado e dura {OFFER_SESSIONS} pregões, contando o da abertura.",
)
def open_fund_offer(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    fund_id: int,
    payload: FundOfferRequest,
):
    return simulation.open_fund_offer(player, fund_id, payload.quotas)


@funds_router.delete(
    "/{fund_id}/offer",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Encerrar a oferta pública",
    description="Retira do mercado as cotas da oferta que ainda não foram vendidas. A oferta também fecha sozinha ao fim do quinto pregão.",
)
def close_fund_offer(simulation: ActiveSimulation, player: CurrentPlayer, fund_id: int):
    simulation.close_fund_offer(player, fund_id)


@funds_router.post(
    "/{fund_id}/issuance",
    status_code=status.HTTP_201_CREATED,
    response_model=FundIssuanceDTO,
    summary="Anunciar a emissão de cotas",
    description="Emite cotas novas ao patrimônio líquido por cota do dia, com o preço fixo até o fim. Os cotistas jogadores têm dez pregões de preferência, na proporção que tinham no anúncio; depois a sobra abre a todos por cinco pregões e o que não vender não nasce. O dinheiro entra no caixa da gestora.",
)
def announce_fund_issuance(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    fund_id: int,
    payload: FundIssuanceRequest,
):
    return simulation.announce_fund_issuance(player, fund_id, payload)


@funds_router.post(
    "/{fund_id}/issuance/subscriptions",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Comprar na preferência da emissão",
    description="O cotista compra cotas novas ao preço fixo da emissão, até o direito que a proporção dele no anúncio deu. Vale só nos pregões da preferência.",
)
def subscribe_fund_issuance(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    fund_id: int,
    payload: FundIssuanceSubscriptionRequest,
):
    simulation.subscribe_fund_issuance(player, fund_id, payload)


@funds_router.get(
    "/{fund_id}/issuance/preview",
    response_model=FundIssuancePreviewDTO,
    summary="Prever uma emissão",
    description="Ao PL por cota de hoje: o caixa que a emissão traz, o direito de preferência do gestor e o controle dele se comprar ou não. Só o gestor consulta; não altera nada.",
)
def preview_fund_issuance(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    fund_id: int,
    quotas: Annotated[int, Query(gt=0)],
):
    return simulation.watch_preview(ISSUANCE, player, str(fund_id), (quotas,))


@funds_router.post(
    "/{fund_id}/directed-issuance",
    status_code=status.HTTP_201_CREATED,
    response_model=FundDirectedIssuanceDTO,
    responses={
        status.HTTP_204_NO_CONTENT: {
            "description": "Emissão para o próprio principal, já liquidada"
        }
    },
    summary="Emitir cotas novas dirigidas",
    description="Depois da oferta pública, o gestor principal emite cotas novas a um só comprador, ao maior entre o PL por cota e o preço de ranking, sem comissão. Sem `buyer_nickname` ele compra para si: a emissão liquida na hora e a resposta é 204. Com o apelido de um co-gestor ativo, a oferta guarda só a quantidade, espera a resposta dele por 7 dias (201) e o preço e o teto valem na aceitação. O dinheiro quita primeiro a taxa a pagar da gestora. Vale só com a gestora sem oferta, emissão, recompra ou assembleia em andamento; fora do modo aquisição hostil a emissão vai até o total de cotas, e nele o principal e os co-gestores somados não passam do teto de participação.",
)
def issue_fund_directed(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    fund_id: int,
    payload: FundDirectedIssuanceRequest,
):
    offer = simulation.issue_fund_directed(player, fund_id, payload)
    if offer is None:
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    return offer


@funds_router.post(
    "/{fund_id}/directed-issuance/acceptance",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Aceitar a oferta de cotas novas",
    description="O co-gestor compra as cotas ao preço e dentro do teto de agora, pagando do caixa pessoal. Sem saldo, 409.",
)
def accept_fund_directed(
    simulation: ActiveSimulation, player: CurrentPlayer, fund_id: int
):
    simulation.accept_fund_directed(player, fund_id)


@funds_router.post(
    "/{fund_id}/directed-issuance/refusal",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Recusar a oferta de cotas novas",
    description="A oferta se encerra sem emitir cotas.",
)
def refuse_fund_directed(
    simulation: ActiveSimulation, player: CurrentPlayer, fund_id: int
):
    simulation.decline_fund_directed(player, fund_id)


@funds_router.delete(
    "/{fund_id}/directed-issuance",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Cancelar a oferta de cotas novas",
    description="O gestor principal retira a oferta que espera resposta.",
)
def cancel_fund_directed(
    simulation: ActiveSimulation, player: CurrentPlayer, fund_id: int
):
    simulation.cancel_fund_directed(player, fund_id)


@funds_router.get(
    "/{fund_id}/directed-issuance/preview",
    response_model=FundDirectedIssuancePreviewDTO,
    summary="Prever uma emissão dirigida",
    description="Vista de quem consulta como comprador: preço (o maior entre o PL por cota e o preço de ranking), custo, caixa pessoal, parte que quita a taxa a pagar e a que fica no caixa, teto de cotas, participação antes e depois e PL por cota depois. Consultam o principal e os co-gestores ativos; não altera nada.",
)
def preview_fund_directed(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    fund_id: int,
    quotas: Annotated[int, Query(gt=0)],
):
    return simulation.watch_preview(DIRECTED, player, str(fund_id), (quotas,))


@funds_router.get(
    "/{fund_id}/issuance/subscription-preview",
    response_model=FundIssuanceSubscriptionPreviewDTO,
    summary="Prever a compra na preferência",
    description="O custo, o caixa pessoal e a parte do jogador depois de comprar a quantidade de cotas informada. Não altera nada.",
)
def preview_fund_subscription(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    fund_id: int,
    quotas: Annotated[int, Query(gt=0)],
):
    return simulation.watch_preview(SUBSCRIPTION, player, str(fund_id), (quotas,))


@funds_router.post(
    "/{fund_id}/buyback",
    status_code=status.HTTP_201_CREATED,
    response_model=FundBuybackDTO,
    summary="Abrir a recompra de cotas",
    description="Põe no livro uma ordem de compra da gestora pela quantidade e até o preço máximo informados, paga com o caixa dela. As cotas compradas deixam de existir. Uma recompra por vez, e a ordem não casa com cotas do próprio gestor.",
)
def open_fund_buyback(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    fund_id: int,
    payload: FundBuybackRequest,
):
    return simulation.open_fund_buyback(player, fund_id, payload)


@funds_router.delete(
    "/{fund_id}/buyback",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Cancelar o resto da recompra",
    description="Tira do livro o que a recompra ainda não comprou e devolve o caixa reservado. O que já foi comprado fica queimado.",
)
def cancel_fund_buyback(
    simulation: ActiveSimulation, player: CurrentPlayer, fund_id: int
):
    simulation.cancel_fund_buyback(player, fund_id)


@funds_router.post(
    "/{fund_id}/assembly",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Convocar a assembleia de troca de gestor",
    description=f"Quem tem 10% ou mais das cotas convoca, indicando a si mesmo ou um aliado jogador para a gestão. Indicado o próprio convocador, a votação abre já por {ASSEMBLY_SESSIONS} pregões; um aliado tem {INVITE_SESSIONS} pregões para aceitar. Uma assembleia a cada 3 meses por gestora; durante ela a gestora não emite cotas.",
)
def convene_fund_assembly(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    fund_id: int,
    payload: FundAssemblyConveneRequest,
):
    simulation.convene_fund_assembly(player, fund_id, payload)


@funds_router.post(
    "/{fund_id}/assembly/fee-increase",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Levar um aumento de taxa à assembleia",
    description=f"Só o gestor principal propõe, sem exigir cotas. A votação abre já por {ASSEMBLY_SESSIONS} pregões entre os cotistas que não operam a gestora; os bots cotistas e o formador de mercado votam com o peso das cotas, a favor quando a gestora bateu o CDI nos últimos 126 pregões e contra quando não. Vence quem tem mais cotas a favor que contra, e sem voto nenhum a proposta cai. Aprovada, a taxa nova vale no primeiro dia útil do mês seguinte ao resultado. Uma votação aberta por vez, sem intervalo entre propostas.",
)
def propose_fund_fee_increase(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    fund_id: int,
    payload: FundAssemblyFeeProposalRequest,
):
    simulation.propose_fund_fee_increase(player, fund_id, payload)


@funds_router.post(
    "/{fund_id}/assembly/risk-type",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Levar a troca de tipo à assembleia",
    description=f"Só o gestor principal propõe, sem exigir cotas, para mais ou para menos risco. A votação segue a do aumento de taxa: abre já por {ASSEMBLY_SESSIONS} pregões entre os cotistas que não operam a gestora, com os bots cotistas e o formador de mercado a favor quando a gestora bateu o CDI nos últimos 126 pregões. Aprovada, a troca vale no próprio fechamento; a operação já aberta acima do limite novo continua aberta.",
)
def propose_fund_risk_type(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    fund_id: int,
    payload: FundRiskTypeRequest,
):
    simulation.propose_fund_risk_type(player, fund_id, payload)


@funds_router.post(
    "/{fund_id}/assembly/merge",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Levar a fusão de duas gestoras às assembleias",
    description=f"O gestor principal das duas propõe que a gestora do caminho incorpore a outra. A votação abre já nas duas assembleias, por {ASSEMBLY_SESSIONS} pregões, entre os cotistas jogadores (o gestor e os co-gestores votam; bots e formador de mercado não). Cada assembleia aprova por mais cotas a favor que contra. Aprovada nas duas, a incorporada passa tudo à incorporadora e os cotistas dela trocam as cotas pela relação dos patrimônios por cota; quem votou contra na incorporada sai pelo patrimônio por cota. Se o caixa e a renda fixa de liquidez diária das duas somados não cobrem a saída, a fusão não passa.",
)
def propose_fund_merge(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    fund_id: int,
    payload: FundMergeProposalRequest,
):
    simulation.propose_fund_merge(player, fund_id, payload)


@funds_router.get(
    "/{fund_id}/assembly/merge/preview",
    response_model=FundMergePreviewDTO,
    summary="Prévia da fusão de duas gestoras",
    description="A relação de troca de cotas pelos patrimônios por cota de hoje, e a incorporadora depois da fusão. Só o gestor principal das duas consulta.",
)
def preview_fund_merge(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    fund_id: int,
    daughter_fund_id: int,
):
    return simulation.watch_preview(MERGE, player, str(fund_id), (daughter_fund_id,))


@funds_router.delete(
    "/{fund_id}/assembly",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Cancelar o convite da assembleia",
    description="Quem convocou cancela o convite que o aliado ainda não respondeu. O cancelamento não conta no intervalo entre assembleias.",
)
def cancel_fund_assembly(
    simulation: ActiveSimulation, player: CurrentPlayer, fund_id: int
):
    simulation.cancel_fund_assembly(player, fund_id)


@funds_router.post(
    "/{fund_id}/assembly/acceptance",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Aceitar o convite da assembleia",
    description="O aliado indicado aceita e a votação abre, com quem convocou a favor.",
)
def accept_fund_assembly_invite(
    simulation: ActiveSimulation, player: CurrentPlayer, fund_id: int
):
    simulation.answer_fund_assembly_invite(player, fund_id, True)


@funds_router.post(
    "/{fund_id}/assembly/refusal",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Recusar o convite da assembleia",
    description="O aliado indicado recusa e a assembleia se encerra, sem contar no intervalo entre assembleias.",
)
def refuse_fund_assembly_invite(
    simulation: ActiveSimulation, player: CurrentPlayer, fund_id: int
):
    simulation.answer_fund_assembly_invite(player, fund_id, False)


@funds_router.put(
    "/{fund_id}/assembly/vote",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Votar na assembleia",
    description="O cotista vota a favor ou contra a pauta, e muda o voto até o fim da votação. O peso é o das cotas dele no fechamento do último pregão. Na troca de gestor o gestor não vota e as cotas dele contam contra, e os co-gestores votam como qualquer cotista; no aumento de taxa o gestor e os co-gestores não votam e não pesam, e os bots e o formador de mercado votam pelo desempenho. Cada pauta tem a sua votação.",
)
def vote_fund_assembly(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    fund_id: int,
    payload: FundAssemblyVoteRequest,
):
    simulation.vote_fund_assembly(player, fund_id, payload)


@funds_router.post(
    "/{fund_id}/comanagers",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Convidar um co-gestor",
    description="O gestor principal convida um jogador (bot não) a operar a carteira e dividir as taxas. O convite reserva a parte, vale por 7 dias e a gestora aceita até 3 co-gestores, contando os convites. O co-gestor só opera a carteira.",
)
def invite_fund_comanager(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    fund_id: int,
    payload: FundComanagerInviteRequest,
):
    simulation.invite_fund_comanager(player, fund_id, payload)


@funds_router.post(
    "/{fund_id}/comanagers/acceptance",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Aceitar o convite de co-gestão",
    description="O convidado passa a operar a carteira da gestora na hora; a parte dele vale nas taxas do mês seguinte.",
)
def accept_fund_comanager_invite(
    simulation: ActiveSimulation, player: CurrentPlayer, fund_id: int
):
    simulation.answer_fund_comanager_invite(player, fund_id, True)


@funds_router.post(
    "/{fund_id}/comanagers/refusal",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Recusar o convite de co-gestão",
    description="O convite some e a parte reservada volta ao gestor principal.",
)
def refuse_fund_comanager_invite(
    simulation: ActiveSimulation, player: CurrentPlayer, fund_id: int
):
    simulation.answer_fund_comanager_invite(player, fund_id, False)


@funds_router.delete(
    "/{fund_id}/comanagers/me",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Sair da co-gestão",
    description="O co-gestor deixa a gestão e o acesso à carteira cai no mesmo pregão. A parte dele volta ao gestor principal na próxima divisão de taxa.",
)
def leave_fund_comanagement(
    simulation: ActiveSimulation, player: CurrentPlayer, fund_id: int
):
    simulation.leave_fund_comanagement(player, fund_id)


@funds_router.put(
    "/{fund_id}/comanagers/{comanager_player_id}/share",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Mudar a parte de um co-gestor",
    description="A parte nova vale nas taxas do mês seguinte; as partes dos co-gestores precisam deixar parte para o gestor principal. Pedir a parte de hoje desfaz a mudança agendada.",
)
def change_fund_comanager_share(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    fund_id: int,
    comanager_player_id: int,
    payload: FundComanagerShareRequest,
):
    simulation.change_fund_comanager_share(
        player, fund_id, comanager_player_id, payload
    )


@funds_router.delete(
    "/{fund_id}/comanagers/{comanager_player_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Remover um co-gestor ou retirar o convite",
    description="O gestor principal tira o co-gestor e o acesso cai no mesmo pregão; a parte volta a ele na próxima divisão de taxa. Num convite pendente, só o retira.",
)
def remove_fund_comanager(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    fund_id: int,
    comanager_player_id: int,
):
    simulation.remove_fund_comanager(player, fund_id, comanager_player_id)


@funds_router.get(
    "/{fund_id}/buyback/preview",
    response_model=FundBuybackPreviewDTO,
    summary="Prever uma recompra",
    description="O custo ao preço máximo, quanto dele é ágio sobre o PL por cota, o caixa que sobra, o PL por cota de quem fica e o controle do gestor. Só o gestor consulta; não altera nada.",
)
def preview_fund_buyback(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    fund_id: int,
    quantity: Annotated[int, Query(gt=0)],
    max_price: Annotated[Decimal, Query(gt=0, decimal_places=2)],
):
    return simulation.watch_preview(
        BUYBACK, player, str(fund_id), (quantity, max_price)
    )


@funds_router.get(
    "/{fund_id}/distribution/preview",
    response_model=FundAudiencesDTO,
    summary="Prever o público das emissões com outra parte distribuída",
    description="Quem o formador de mercado mais atrai se a gestora distribuir `distribution_rate` do lucro, com o rendimento já pago como está. Só o gestor consulta; não altera nada. Recusa com a cota ainda não negociada.",
)
def preview_fund_audiences(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    fund_id: int,
    distribution_rate: Annotated[DistributionRate, Query()],
):
    return simulation.watch_preview(
        AUDIENCES, player, str(fund_id), (distribution_rate,)
    )


@funds_router.put(
    "/{fund_id}/distribution",
    response_model=FundSummaryDTO,
    summary="Mudar a parte do lucro que a gestora distribui",
    description="A parte do lucro realizado do mês que vira rendimento aos cotistas, de 0% a 100%. A nova parte fica pendente e vale a partir do primeiro dia útil do mês seguinte, junto das taxas.",
)
def set_fund_distribution(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    fund_id: int,
    payload: FundDistributionRequest,
):
    return simulation.set_fund_distribution(player, fund_id, payload)


@funds_router.put(
    "/{fund_id}/risk-type",
    response_model=FundSummaryDTO,
    summary="Mudar o tipo da gestora antes de listar",
    description="O tipo limita o dinheiro da gestora preso em operações alavancadas e vale na hora. Só o gestor principal muda, e só antes da listagem: com cotistas a troca vai à assembleia.",
)
def set_fund_risk_type(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    fund_id: int,
    payload: FundRiskTypeRequest,
):
    return simulation.set_fund_risk_type(player, fund_id, payload)


@funds_router.put(
    "/{fund_id}/fees",
    response_model=FundSummaryDTO,
    summary="Mudar as taxas da gestora",
    description="As taxas novas ficam pendentes e valem a partir do primeiro dia útil do mês seguinte, dentro dos tetos da partida. Em gestora com cotistas só a baixa passa por aqui: subir taxa vai à assembleia.",
)
def set_fund_fees(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    fund_id: int,
    payload: FundFeesRequest,
):
    return simulation.set_fund_fees(player, fund_id, payload)


@funds_router.get(
    "/{fund_id}/strategy",
    response_model=MyStrategyDTO,
    summary="Obter o automático da gestora",
    description="Retorna a estratégia que opera a carteira da gestora (ou nenhuma, no manual), o erro que a devolveu ao manual e o painel desde que ligou. O principal e os co-gestores ativos consultam.",
)
def get_fund_strategy(
    simulation: ActiveSimulation, player: CurrentPlayer, fund_id: int
):
    return simulation.get_fund_strategy(player, fund_id)


@funds_router.put(
    "/{fund_id}/strategy",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Ligar, ajustar ou desligar o automático da gestora",
    description="Liga a estratégia na carteira da gestora, troca por outra, ajusta os parâmetros ou, sem chave, volta ao manual. Os parâmetros aceitos ficam salvos no perfil do jogador, como no automático pessoal. A estratégia opera pela conta da gestora e não compra cota de gestora. O principal e os co-gestores ativos ligam, inclusive na presidência do principal, quando a estratégia descongela a carteira.",
)
def set_fund_strategy(
    simulation: ActiveSimulation,
    user: CurrentUser,
    player: CurrentPlayer,
    fund_id: int,
    payload: SetStrategyRequestDTO,
):
    simulation.set_fund_strategy(player, fund_id, payload.key, payload.params)
    if payload.key is not None:
        repository.settings.set_strategy_params(user.id, payload.key, payload.params)


@funds_router.post(
    "/{fund_id}/strategy/{key}/view",
    response_model=StrategyViewDTO,
    summary="Calcular o que a estratégia faria na carteira da gestora",
    description="Valida os parâmetros e devolve o ranking ou a alocação da estratégia sobre a carteira da gestora de hoje, sem salvar nem executar nada.",
)
def get_fund_strategy_view(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    fund_id: int,
    key: str,
    payload: StrategyViewRequestDTO,
):
    return simulation.watch_preview(
        STRATEGY_VIEW, player, key, (key, payload.params), account=fund_id
    )


@funds_router.get(
    "/{fund_id}/strategy/log",
    response_model=StrategyLogPageDTO,
    summary="Listar o registro do automático da gestora",
    description="Retorna, da mais recente para a mais antiga, as ordens enviadas pela estratégia da gestora e as mudanças de modo dela. Com `before`, devolve as linhas mais antigas que a linha de id `before`.",
)
def get_fund_strategy_log(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    fund_id: int,
    kind: Annotated[LogFilter, Query()] = "all",
    before: Annotated[int | None, Query(ge=1)] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
):
    return simulation.get_fund_strategy_log(player, fund_id, kind, before, limit)
