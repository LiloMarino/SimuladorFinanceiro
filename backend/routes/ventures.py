from fastapi import APIRouter

from backend.core.dto.venture import (
    MyVenturesDTO,
    VentureOffersDTO,
    VentureOffersSummaryDTO,
)
from backend.routes.dependencies import ActiveSimulation, CurrentPlayer
from backend.routes.tags import ApiTag

ventures_router = APIRouter(prefix="/api/ventures", tags=[ApiTag.OFFERS])


@ventures_router.get(
    "/offers",
    response_model=VentureOffersDTO,
    summary="Listar as ofertas públicas",
    description="Gestoras, bancos e empresas juntos: a preferência de quem consulta nas emissões abertas, as vendas abertas a qualquer investidor (oferta de abertura e sobra de emissão) e as encerradas com o preço de hoje ao lado do preço da oferta.",
)
def get_venture_offers(simulation: ActiveSimulation, player: CurrentPlayer):
    return simulation.get_venture_offers(player)


@ventures_router.get(
    "/offers/summary",
    response_model=VentureOffersSummaryDTO,
    summary="Contar as ofertas públicas do menu",
    description="As vendas abertas que ainda têm o que comprar mais as preferências que quem consulta ainda pode usar.",
)
def get_venture_offers_summary(simulation: ActiveSimulation, player: CurrentPlayer):
    return simulation.get_venture_offers_summary(player)


@ventures_router.get(
    "/mine",
    response_model=MyVenturesDTO,
    summary="Ler os negócios do jogador",
    description="O que quem consulta comanda (gestora, inclusive como co-gestor, banco e empresa) e, por expansão ligada, se ele pode fundar, já tem ou está no prazo de quem perdeu um.",
)
def get_my_ventures(simulation: ActiveSimulation, player: CurrentPlayer):
    return simulation.get_my_ventures(player)
