"""Rotas da expansão Banco: a sala vê o que é público de cada banco; só o dono vê o painel e
muda o plano."""

from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Path, Query, status

from backend.core.dto.bank import (
    BankCapturePreviewDTO,
    BankCaptureRequest,
    BankContributionRequest,
    BankContributionResponse,
    BankCreditRequest,
    BankFoundRequest,
    BankHistoryDTO,
    BankPanelDTO,
    BankPayoutRequest,
    BankRoomDTO,
)
from backend.core.dto.fund import FundTickerCheckDTO
from backend.core.enum import BankProduct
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
