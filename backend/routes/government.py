from datetime import date

from fastapi import APIRouter, status

from backend.core import repository
from backend.core.dto.budget import BudgetDTO, InitialAccountDTO
from backend.core.dto.campaign import (
    CampaignActionRequest,
    CampaignHistoryDTO,
    CampaignPanelDTO,
    CampaignRollDTO,
)
from backend.core.dto.government import (
    AnswerDealRequest,
    AnswerFederationRequest,
    CongressBaseDTO,
    ContributionRequest,
    DealPreviewDTO,
    DonationRequest,
    ElectionPanelDTO,
    EndorsementRequest,
    ExpelRequest,
    FederationPreviewDTO,
    FoundPartyRequest,
    GovernmentPanelDTO,
    GovernmentStatusDTO,
    GuidanceRequest,
    GuidanceRuleRequest,
    JoinPartyRequest,
    MapPanelDTO,
    MapTimelineDTO,
    MeasurePreviewDTO,
    PreviewFederationRequest,
    PromisesPanelDTO,
    ProposeDealRequest,
    ProposeFederationRequest,
    ProposeMeasureRequest,
    RunoffContributionRequest,
    SelicRequest,
    TicketRequest,
    ViceAnswerRequest,
    ViceInviteRequest,
)
from backend.core.dto.promises import BalanceDTO, PromisesPreviewDTO, PromisesRequest
from backend.features.government.budget_panel import build_initial_account
from backend.routes.dependencies import ActiveSimulation, CurrentPlayer, CurrentUser
from backend.routes.tags import ApiTag

government_router = APIRouter(prefix="/api/government", tags=[ApiTag.GOVERNMENT])


@government_router.get(
    "/election",
    response_model=ElectionPanelDTO,
    summary="Obter a eleição",
    description="Retorna as datas, os grupos de eleitores, os partidos com chapa, filiados, verba, bandeiras e perfil, as pesquisas com a margem de erro (no total e por grupo), o apoio e a rejeição do partido de quem vê em cada grupo, a disputa do 2º turno (pesquisa semanal, para onde foram os votos de quem saiu, declarações e contribuições), as doações, o resultado dos turnos, o governo em vigor e o ranking de jogadores e de partidos. Recusa com 409 quando a partida não usa a expansão Governo & Política.",
)
def get_election(simulation: ActiveSimulation, player: CurrentPlayer):
    return simulation.get_election(player)


@government_router.get(
    "/map",
    response_model=MapPanelDTO,
    summary="Obter o mapa do Brasil",
    description="Retorna os 27 estados e as 5 regiões, cada um com o eleitorado, a margem da pesquisa e a mistura de grupos de eleitores; a pesquisa atual em cada lugar (com a variação desde a anterior; entre os turnos, só os finalistas), o resultado do último turno, a rejeição de cada partido e a aprovação do governo. A região é a soma dos estados pesada pelo eleitorado. Recusa com 409 quando a partida não usa a expansão Governo & Política.",
)
def get_map(simulation: ActiveSimulation, player: CurrentPlayer):
    return simulation.get_map(player)


@government_router.get(
    "/map/timeline",
    response_model=MapTimelineDTO,
    summary="Obter a linha do tempo do mapa",
    description="Retorna os anos de eleição, os pontos da régua do ano escolhido (as pesquisas mensais, o 1º turno, as pesquisas semanais e o 2º turno, com o que cada um mostrou no mapa) e os marcos entre dois pontos (promessas, campanha e alianças). Sem `year`, vale o ciclo em curso. Recusa com 409 quando a partida não usa a expansão Governo & Política.",
)
def get_map_timeline(
    simulation: ActiveSimulation, player: CurrentPlayer, year: int | None = None
):
    return simulation.get_map_timeline(year)


@government_router.post(
    "/parties",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Fundar um partido",
    description="Funda um partido com nome, sigla de 2 a 8 letras, cor, 3 bandeiras diferentes (Mercado livre e Justiça social não andam juntas) e a contribuição mensal de quem funda, que pode ser zero e fica salva no perfil. Desde o 1º dia da partida, menos entre os turnos; um partido por jogador.",
)
def found_party(
    simulation: ActiveSimulation,
    user: CurrentUser,
    player: CurrentPlayer,
    payload: FoundPartyRequest,
):
    simulation.found_party(player, payload)
    repository.settings.set_party_contribution(user.id, payload.contribution)


@government_router.post(
    "/parties/{party_id}/members",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Filiar-se a um partido",
    description="Entra no partido escolhendo quanto contribui por mês, que pode ser zero e fica salva no perfil. Um partido por vez.",
)
def join_party(
    simulation: ActiveSimulation,
    user: CurrentUser,
    player: CurrentPlayer,
    party_id: int,
    payload: JoinPartyRequest,
):
    simulation.join_party(player, party_id, payload.contribution, payload.congress)
    repository.settings.set_party_contribution(user.id, payload.contribution)


@government_router.delete(
    "/membership",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Sair do partido",
    description="A contribuição para na hora e o que já saiu do caixa não volta. A fundadora que sai passa o partido ao filiado mais antigo; o último a sair desfaz o partido.",
)
def leave_party(simulation: ActiveSimulation, player: CurrentPlayer):
    simulation.leave_party(player)


@government_router.put(
    "/membership/contribution",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Mudar a contribuição",
    description="Troca a contribuição mensal ao partido; vale a partir do próximo dia 1º e fica salva no perfil. Pode ser zero.",
)
def set_contribution(
    simulation: ActiveSimulation,
    user: CurrentUser,
    player: CurrentPlayer,
    payload: ContributionRequest,
):
    simulation.set_contribution(player, payload.contribution, payload.congress)
    repository.settings.set_party_contribution(user.id, payload.contribution)


@government_router.put(
    "/congress/guidance",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Orientar a bancada numa votação",
    description="O líder do partido (o fundador; se ele sai, o filiado mais antigo) orienta a bancada com Sim ou Não numa medida da fila, ou no pedido de impeachment aberto quando `measure_id` vem nulo. Vale até o fim do dia da votação; sem orientação, a bancada segue a orientação padrão do partido. Com acordo de apoio em vigor, orientar Não numa medida rompe o acordo e exige `break_deal` verdadeiro. Recusa com 403 para quem não é líder e com 409 quando o partido não tem bancada, a votação já fechou ou falta a confirmação da quebra.",
)
def guide_bloc(
    simulation: ActiveSimulation, player: CurrentPlayer, payload: GuidanceRequest
):
    simulation.guide_bloc(player, payload.measure_id, payload.yes, payload.break_deal)


@government_router.post(
    "/congress/impeachment",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Pedir o impeachment do presidente",
    description="O líder do partido (o fundador; se ele sai, o filiado mais antigo) abre o pedido de impeachment; a casa vota no dia de votação do mês seguinte. Só abre contra o governo de um presidente jogador, com a aprovação abaixo do piso e depois da carência, para um partido com bancada que não seja o do presidente, e cada partido pede uma vez por mandato. Se a casa rejeitar, o partido que pediu ganha rejeição nos grupos que ainda aprovam o presidente. Recusa com 403 para quem não é líder e com 409 quando alguma dessas condições falha.",
)
def request_impeachment(simulation: ActiveSimulation, player: CurrentPlayer):
    simulation.request_impeachment(player)


@government_router.get(
    "/base",
    response_model=CongressBaseDTO,
    summary="Obter a base do governo no Congresso",
    description="Retorna o partido do governo, as bancadas da casa com a situação de cada uma (na base, esperando resposta, o que impede propor), os acordos de apoio por emenda em vigor ou esperando resposta (preço, prazo, medidas orientadas Sim, cadeiras da base se acabar), o total das emendas e a última votação com a desobediência da base. Pública: a sala inteira vê. Recusa com 409 quando a partida não usa a expansão Governo & Política.",
)
def get_base(simulation: ActiveSimulation, player: CurrentPlayer):
    return simulation.get_base(player)


@government_router.get(
    "/deals/preview",
    response_model=DealPreviewDTO,
    summary="Ver a prévia de uma proposta de acordo",
    description="Para a bancada `bloc_key`, retorna a emenda (fração do PIB por ano e reais por mês), o prazo, as cadeiras da base antes e depois, a dívida no fim do mandato sem e com o acordo, os grupos do aliado e, no partido do computador, se ele deve aceitar e quantas bandeiras divide com o governo. Recusa com 404 quando a bancada não tem cadeira.",
)
def preview_deal(simulation: ActiveSimulation, player: CurrentPlayer, bloc_key: int):
    return simulation.preview_deal(bloc_key)


@government_router.post(
    "/deals",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Propor um acordo de apoio",
    description="O presidente propõe à bancada entrar na base até a véspera da posse do novo Congresso: a emenda é 0,005% do PIB por ano por cadeira (o centrão, 1,5 vez; com a aprovação abaixo de 35, mais 50%) e a bancada orienta Sim em tudo o que o governo propuser. O partido de jogador tem 15 dias para responder; o do computador responde no pregão seguinte. Com `ministry`, o partido de jogador leva também a pasta: o líder dele passa a propor as medidas dela e leva 15% dos pontos do mês da presidência; o governo entrega no máximo duas. Recusa com 403 para quem não preside, com 422 quando a pasta vai a partido do computador e com 409 quando o partido já está na base, tem proposta esperando, recusou há menos de 30 dias, a pasta já saiu, as duas vagas acabaram ou o impeachment está em votação.",
)
def propose_deal(
    simulation: ActiveSimulation, player: CurrentPlayer, payload: ProposeDealRequest
):
    simulation.propose_deal(player, payload.bloc_key, payload.ministry)


@government_router.put(
    "/deals/answer",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Responder a proposta de acordo",
    description="O líder do partido aceita ou recusa a proposta que espera resposta; o acordo vale a partir de hoje. Ao aceitar, pode endereçar a emenda a um setor (e segmento), cujas ações sobem enquanto o acordo valer. Recusar não custa nada e não leva endereço (422). Recusa com 404 sem proposta ou setor desconhecido e com 409 depois do prazo.",
)
def answer_deal(
    simulation: ActiveSimulation, player: CurrentPlayer, payload: AnswerDealRequest
):
    simulation.answer_deal(player, payload.accept, payload.sector, payload.segment)


@government_router.put(
    "/deals/{deal_id}/demand",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Responder a cobrança da bancada",
    description="Com a aprovação abaixo de 35 no fechamento do mês, cada bancada da base cobra 50% a mais por 15 dias. O presidente aceita (o acordo segue até o fim do mandato, no preço novo) ou recusa (a bancada sai da base, sem rejeição). Recusa com 403 para quem não preside e com 409 sem cobrança aberta ou depois do prazo.",
)
def answer_demand(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    deal_id: int,
    payload: AnswerDealRequest,
):
    simulation.answer_demand(player, deal_id, payload.accept)


@government_router.post(
    "/deals/leave",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Sair da base do governo",
    description="O líder do partido aliado rompe o acordo: a emenda para e os grupos do governo somam rejeição ao partido dele. Recusa com 403 para quem não lidera o partido e com 409 quando o partido não está na base.",
)
def leave_base(simulation: ActiveSimulation, player: CurrentPlayer):
    simulation.leave_base(player)


@government_router.delete(
    "/deals/{deal_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Cancelar a proposta de acordo",
    description="O presidente cancela a proposta antes da resposta. Recusa com 403 para quem não preside e com 409 quando a proposta já foi respondida.",
)
def withdraw_deal(simulation: ActiveSimulation, player: CurrentPlayer, deal_id: int):
    simulation.withdraw_deal(player, deal_id)


@government_router.post(
    "/deals/{deal_id}/break",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Romper o acordo de apoio",
    description="O presidente para de pagar a emenda: o acordo acaba na hora e os grupos do aliado somam rejeição ao partido do governo. Recusa com 403 para quem não preside e com 409 quando o acordo não está em vigor.",
)
def break_deal(simulation: ActiveSimulation, player: CurrentPlayer, deal_id: int):
    simulation.break_deal(player, deal_id)


@government_router.post(
    "/deals/resign",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Entregar o ministério",
    description="O líder do partido aliado entrega a pasta e segue na base: as medidas dela voltam ao presidente, sem rejeição para ninguém. Recusa com 403 para quem não lidera o partido e com 409 quando o partido não tem ministério.",
)
def resign_ministry(simulation: ActiveSimulation, player: CurrentPlayer):
    simulation.resign_ministry(player)


@government_router.post(
    "/deals/{deal_id}/dismiss",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Demitir o ministro",
    description="O presidente tira a pasta do aliado, que segue na base: os grupos do aliado somam rejeição ao partido do governo, metade da de um rompimento. Recusa com 403 para quem não preside e com 409 quando o acordo não tem ministro.",
)
def dismiss_minister(simulation: ActiveSimulation, player: CurrentPlayer, deal_id: int):
    simulation.dismiss_minister(player, deal_id)


@government_router.put(
    "/parties/guidance",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Mudar a orientação padrão do partido",
    description="O líder troca a orientação padrão da bancada para um valor: Sim ou Não nas medidas que mais puxam esse valor. Vale quando o líder não orienta a votação.",
)
def set_guidance_rule(
    simulation: ActiveSimulation, player: CurrentPlayer, payload: GuidanceRuleRequest
):
    simulation.set_guidance_rule(player, payload.value, payload.yes)


@government_router.post(
    "/parties/expel",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Expulsar um filiado",
    description="Só a fundadora expulsa. A expulsão é pública; se o expulso era candidato ou vice, a vaga abre.",
)
def expel_member(
    simulation: ActiveSimulation, player: CurrentPlayer, payload: ExpelRequest
):
    simulation.expel_member(player, payload.nickname)


@government_router.put(
    "/parties/ticket",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Montar a chapa",
    description="Só a fundadora inscreve o candidato, entre os filiados, até o fim da inscrição (último dia do mês anterior ao 1º turno). Não vale quem já é vice de outra chapa nem quem é igual ao vice convidado. Inscrever não convida ninguém: o convite do vice é outro comando.",
)
def set_ticket(
    simulation: ActiveSimulation, player: CurrentPlayer, payload: TicketRequest
):
    simulation.set_ticket(player, payload.candidate)


@government_router.post(
    "/parties/vice",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Convidar o vice",
    description="Só a fundadora convida um jogador da sala (de outro partido ou sem partido) para vice, na mesma janela da chapa. O mesmo jogador pode receber convites de várias chapas e aceita uma só. A chapa tem uma vaga: o convite novo ocupa o lugar do anterior, que é avisado. Não vale quem já aceitou ser vice de outra chapa nem quem é candidato de outra.",
)
def invite_vice(
    simulation: ActiveSimulation, player: CurrentPlayer, payload: ViceInviteRequest
):
    simulation.invite_vice(player, payload.vice)


@government_router.delete(
    "/parties/vice",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Retirar o convite de vice",
    description="Retira o convite aguardando, o vice já aceito ou a marca de convite recusado; o vice é avisado. Recusa com 409 sem convite.",
)
def withdraw_vice(simulation: ActiveSimulation, player: CurrentPlayer):
    simulation.withdraw_vice(player)


@government_router.post(
    "/vice/answer",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Responder ao convite de vice",
    description="Aceita ou recusa o convite de uma chapa (`party_id`). Aceitar recusa os outros convites abertos de quem responde, e as outras chapas são avisadas. Recusar não muda o partido de quem responde: a vaga volta para a fundadora indicar outro jogador.",
)
def answer_vice(
    simulation: ActiveSimulation, player: CurrentPlayer, payload: ViceAnswerRequest
):
    simulation.answer_vice(player, payload.party_id, payload.accept)


@government_router.post(
    "/federations/preview",
    response_model=FederationPreviewDTO,
    summary="Ver o que a federação muda antes de propor",
    description="Para o parceiro `partner_id` e o partido do candidato `candidate_party_id`, retorna a fatia de cada um nos votos da casa e a barreira, o partido que orienta a bancada, quantas promessas saem sem custo, a verba de cada um, as datas em que a federação vale e a rejeição de cada grupo hoje, a do parceiro e a federada. Só o fundador. Recusa com 409 quando os dois não podem se federar.",
)
def preview_federation(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    payload: PreviewFederationRequest,
):
    return simulation.preview_federation(
        player, payload.partner_id, payload.candidate_party_id
    )


@government_router.post(
    "/federations",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Propor uma federação",
    description="O fundador propõe a outro partido que os dois concorram numa lista e numa chapa só: o candidato é de um dos dois, e o partido dele lidera. A federação vale na eleição em curso (ou na seguinte, se um dos dois já tem federação) e até a posse depois da eleição seguinte. A proposta vence em 7 dias, ou antes se o outro partido se federar; o partido do computador responde no pregão seguinte. Recusa com 409 quando o proponente já tem proposta enviada aberta, um dos dois já está federado nas duas eleições, saiu de uma federação ou entre os turnos.",
)
def propose_federation(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    payload: ProposeFederationRequest,
):
    simulation.propose_federation(
        player,
        payload.partner_id,
        payload.name,
        payload.candidate_party_id,
        payload.candidate,
    )


@government_router.delete(
    "/federations/proposal",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Retirar a proposta de federação",
    description="O fundador retira a proposta que enviou antes da resposta. Recusa com 409 sem proposta enviada.",
)
def withdraw_federation(simulation: ActiveSimulation, player: CurrentPlayer):
    simulation.withdraw_federation(player)


@government_router.put(
    "/federations/answer",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Responder a proposta de federação",
    description="O fundador do partido convidado aceita ou recusa uma das propostas recebidas (`proposal_id`); recusar não custa nada. Aceitar forma a federação na hora, o jornal noticia, e as outras propostas abertas dos dois partidos caem com aviso. Recusa com 404 sem essa proposta e com 409 quando ela deixou de valer.",
)
def answer_federation(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    payload: AnswerFederationRequest,
):
    simulation.answer_federation(player, payload.proposal_id, payload.accept)


@government_router.delete(
    "/federations",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Sair da federação",
    description="Sair antes do prazo desfaz a federação na hora para os dois partidos. Quem saiu fica impedido de se federar até a eleição seguinte. O jornal noticia. Recusa com 404 quando o partido não está numa federação.",
)
def leave_federation(simulation: ActiveSimulation, player: CurrentPlayer):
    simulation.leave_federation(player)


@government_router.post(
    "/donations",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Doar a um finalista",
    description="Entre os turnos, quem ficou de fora doa a um dos finalistas, até a véspera do 2º turno. A doação é pública, sai do caixa de uma vez e vira apoio do finalista.",
)
def donate(
    simulation: ActiveSimulation, player: CurrentPlayer, payload: DonationRequest
):
    simulation.donate_to_party(player, payload.party_id, payload.amount)


@government_router.post(
    "/runoff/endorsement",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Declarar apoio no 2º turno",
    description="A fundadora do partido que ficou de fora declara apoio a um dos finalistas, ou neutralidade (sem partido no pedido). A declaração é uma só e não se desfaz: os indecisos que vieram do partido seguem o apoio na medida da confiança de cada grupo nele. Vale até a véspera do 2º turno; o partido do computador declara sozinho.",
)
def endorse(
    simulation: ActiveSimulation, player: CurrentPlayer, payload: EndorsementRequest
):
    simulation.endorse(player, payload.party_id)


@government_router.post(
    "/runoff/contribution",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Contribuir na campanha do 2º turno",
    description="Cada filiado de finalista faz uma contribuição única, paga na hora da própria carteira. O valor rende pela raiz do total do partido, igual em todos os grupos, e sai primeiro dos indecisos de cada grupo. Vale até a véspera do 2º turno.",
)
def contribute_runoff(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    payload: RunoffContributionRequest,
):
    simulation.contribute_runoff(player, payload.amount)


@government_router.get(
    "/campaign",
    response_model=CampaignPanelDTO,
    summary="Obter as ações de campanha do meu partido",
    description="Retorna, para o partido de quem vê, o preço de cada ação (TV, evento, comício e ataque), o que o dado rola em cada grupo e quanto a ação rende hoje pelo retorno decrescente, o apoio e a rejeição do partido, os rivais, as últimas ações, a verba de base e quanto do apoio de hoje ainda vale no 1º turno. Só os filiados veem; recusa com 409 a quem não tem partido.",
)
def get_campaign(simulation: ActiveSimulation, player: CurrentPlayer):
    return simulation.get_campaign(player)


@government_router.get(
    "/campaign/history",
    response_model=CampaignHistoryDTO,
    summary="Obter o histórico de campanha do meu partido",
    description="Cada ação dos filiados com o dado e o efeito no dia, a verba de base e os ataques recebidos (sem o dado do rival), com quanto cada um vale hoje depois da queda pela metade a cada 3 meses. Só os filiados do partido veem.",
)
def get_campaign_history(simulation: ActiveSimulation, player: CurrentPlayer):
    return simulation.get_campaign_history(player)


@government_router.post(
    "/campaign/actions",
    response_model=CampaignRollDTO,
    summary="Disparar uma ação de campanha",
    description="Qualquer filiado dispara TV, evento com um grupo, comício ou ataque a um rival e paga na hora, da própria carteira. O dado sai da semente da partida e a resposta traz o número tirado, a faixa e o efeito. Vale da abertura da campanha até a véspera do 1º turno; a ação que falha antes do dado não cobra nada.",
)
def campaign_action(
    simulation: ActiveSimulation, player: CurrentPlayer, payload: CampaignActionRequest
):
    return simulation.campaign_action(player, payload)


@government_router.get(
    "/promises",
    response_model=PromisesPanelDTO,
    summary="Obter as promessas da minha chapa",
    description="Retorna, para a fundadora do partido, as promessas anunciadas, as medidas gerais que se prometem com o que valem hoje e o passo de referência, os setores e até quando a lista aceita mudança (o último dia de inscrição das chapas). Recusa com 403 a quem não funda o partido.",
)
def get_promises(simulation: ActiveSimulation, player: CurrentPlayer):
    return simulation.get_promises(player)


@government_router.post(
    "/promises/preview",
    response_model=PromisesPreviewDTO,
    summary="Simular as promessas da chapa",
    description="Mostra a lista de promessas como ficaria, sem anunciá-la: em cada grupo de eleitores, o apoio que cada promessa rende hoje (já descontado pela rejeição do partido), a afinidade e a reparação de rejeição se for cumprida e a rejeição que soma se for descumprida, mais a rejeição que voltar atrás nas já anunciadas custaria.",
)
def preview_promises(
    simulation: ActiveSimulation, player: CurrentPlayer, payload: PromisesRequest
):
    return simulation.preview_promises(player, payload)


@government_router.put(
    "/promises",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Anunciar as promessas da chapa",
    description="Só a fundadora define a lista (até 3 medidas), da abertura da campanha até o fim da inscrição das chapas. Medida com valor leva um alvo; medida de setor é sim ou não. A promessa rende apoio desde o anúncio; retirar, trocar ou baixar o alvo depois dele soma rejeição nos grupos que queriam a medida. A lista substitui a anterior.",
)
def set_promises(
    simulation: ActiveSimulation, player: CurrentPlayer, payload: PromisesRequest
):
    simulation.set_promises(player, payload)


@government_router.get(
    "/balances",
    response_model=list[BalanceDTO],
    summary="Obter os balanços de promessas",
    description="O balanço das promessas de cada governo que acabou, do mais recente ao mais antigo: o estado de cada promessa (cumprida, em andamento, descumprida ou na direção contrária) e a fração do caminho andada. Os números por grupo (afinidade somada e rejeição somada ou reparada) só chegam aos filiados do partido da chapa.",
)
def get_balances(simulation: ActiveSimulation, player: CurrentPlayer):
    return simulation.get_balances(player)


@government_router.get(
    "",
    response_model=GovernmentPanelDTO,
    summary="Obter o governo",
    description="Retorna o governo em vigor, a aprovação com o histórico e os fatores, os impostos de hoje, as medidas por setor, a fila do Congresso (pública) com o efeito de cada medida no orçamento e o da fila inteira, o próximo voto e a carteira congelada do presidente. Recusa com 409 quando a partida não usa a expansão Governo & Política.",
)
def get_government(simulation: ActiveSimulation, player: CurrentPlayer):
    return simulation.get_governance(player)


@government_router.get(
    "/status",
    response_model=GovernmentStatusDTO,
    summary="Obter o resumo do governo",
    description="Retorna o que as telas de qualquer página leem do governo: quem governa, a aprovação geral com o histórico, quantas medidas esperam o próximo voto e a data dele, e, para o presidente, até quando a carteira fica congelada e o salário do cargo. Recusa com 409 quando a partida não usa a expansão Governo & Política.",
)
def get_government_status(simulation: ActiveSimulation, player: CurrentPlayer):
    return simulation.get_government_status(player)


@government_router.get(
    "/budget",
    response_model=BudgetDTO,
    summary="Obter o orçamento",
    description="Retorna a conta do governo no último fechamento de mês (receita, gasto, juros, resultado e dívida, em % do PIB por ano e em reais), a receita de cada imposto do jogo contra a política padrão, os fechamentos já feitos, a projeção da dívida até o fim do mandato e a curva do prêmio de risco. Pública: a sala inteira vê. Recusa com 409 quando a partida não usa a expansão Governo & Política.",
)
def get_budget(simulation: ActiveSimulation, player: CurrentPlayer):
    return simulation.get_budget()


@government_router.get(
    "/initial-account",
    response_model=InitialAccountDTO,
    summary="Obter a conta inicial do governo",
    description="Para uma data de início, mostra o que a partida herda nas duas contas iniciais: a dívida do fim do ano anterior em % do PIB, o resultado primário (zero na jogável, o real do ano de início na realista) e o prêmio de risco que a dívida já cobra. Antes de a sala existir, o lobby usa para explicar a escolha.",
)
def get_initial_account(player: CurrentPlayer, start: date):
    return build_initial_account(start)


@government_router.post(
    "/measures",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Propor uma medida",
    description="O presidente propõe, e nas medidas de uma pasta entregue quem propõe é o ministro (403 para os demais). A medida entra na fila do Congresso na hora, sem pausar a partida; no último dia útil do mês o Congresso vota a fila com chance igual à aprovação, e a aprovada vale 90 dias depois.",
)
def propose_measure(
    simulation: ActiveSimulation, player: CurrentPlayer, payload: ProposeMeasureRequest
):
    simulation.propose_measure(player, payload)


@government_router.post(
    "/measures/preview",
    response_model=MeasurePreviewDTO,
    summary="Simular uma medida",
    description="Mostra o que a medida faria sem propô-la: faixa na régua, marca do governo antes e depois, pontos na aprovação, chance no próximo voto, quando passaria a valer, o efeito estimado no orçamento (imposto atingido, receita, resultado e dívida no fim do mandato) e, nas medidas de setor, quem tem os ativos atingidos.",
)
def preview_measure(
    simulation: ActiveSimulation, player: CurrentPlayer, payload: ProposeMeasureRequest
):
    return simulation.preview_measure(player, payload)


@government_router.post(
    "/selic",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Marcar a Selic da próxima reunião do Copom",
    description="Só o presidente marca, e só na partida com a Selic nas mãos do governo. A taxa anda em passos de 0,25 ponto e no máximo o teto de hoje a partir da atual; a reunião re-limita pelo teto do dia dela, e a nova Selic vale do dia seguinte. Nula desmarca: sem decisão, a Selic fica.",
)
def set_selic(
    simulation: ActiveSimulation, player: CurrentPlayer, payload: SelicRequest
):
    simulation.set_selic(player, payload.selic)


@government_router.delete(
    "/measures/{measure_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Retirar uma medida da fila",
    description="Retira quem propõe aquela medida hoje (o presidente ou o ministro da pasta), e só antes do voto do Congresso.",
)
def withdraw_measure(
    simulation: ActiveSimulation, player: CurrentPlayer, measure_id: int
):
    simulation.withdraw_measure(player, measure_id)


@government_router.post(
    "/measures/{measure_id}/repropose",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Propor de novo uma medida rejeitada",
    description="A medida rejeitada deste governo volta à fila do Congresso para o próximo voto, por quem propõe aquela medida hoje (o presidente ou o ministro da pasta).",
)
def repropose_measure(
    simulation: ActiveSimulation, player: CurrentPlayer, measure_id: int
):
    simulation.repropose_measure(player, measure_id)
