"""O que fica de um calote: o título sai da carteira e vira crédito, que se vende à vista
enquanto a oferta vale ou espera o acordo."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from datetime import date
from decimal import ROUND_DOWN, Decimal
from typing import TYPE_CHECKING
from uuid import UUID

from backend.core import repository
from backend.core.dates import add_months
from backend.core.dto.debenture import DebentureClaimRecordDTO, DebentureIssuanceDTO
from backend.core.enum import CashflowEventType
from backend.core.exceptions.http_exceptions import ConflictError, NotFoundError
from backend.core.money import CENT
from backend.core.runtime.user_manager import UserManager
from backend.core.utils import required
from backend.features.debentures.rules import (
    AGREEMENT_MONTHS,
    CASH_OFFER_MONTHS,
    CASH_OFFER_SHARE,
    PAID_CLAIM_MONTHS,
)
from backend.features.fixed_income.accrual import redemption_breakdown

if TYPE_CHECKING:
    from backend.features.simulation.simulation_engine import SimulationEngine

PAID_ALREADY = "Este crédito já foi pago."


def claim_value(owed: Decimal) -> Decimal:
    """A fração do devido que o crédito vale à vista e no patrimônio."""
    return (owed * CASH_OFFER_SHARE).quantize(CENT, ROUND_DOWN)


def _sold(claim: DebentureClaimRecordDTO) -> bool:
    # O acordo paga muito depois do fim da oferta: o pagamento dentro dela é a venda à vista
    return (
        claim.paid_on is not None
        and claim.cash_offer_until is not None
        and claim.paid_on <= claim.cash_offer_until
    )


class Claims:
    """Os créditos de calote de uma partida; todos os métodos rodam com o lock da simulação."""

    def __init__(
        self,
        simulation_id: int,
        engine: SimulationEngine,
        accounts: Callable[[], list[UUID]],
    ) -> None:
        self._simulation_id = simulation_id
        self._engine = engine
        # As contas de pessoas, bots e gestoras vivas
        self._accounts = accounts
        self._claims = {
            required(claim.id): claim
            for claim in repository.debenture.claims(simulation_id)
        }

    def value_of(self, client_id: UUID) -> Decimal:
        """Quanto os créditos abertos da conta valem no patrimônio."""
        return sum(
            (
                claim_value(claim.owed)
                for claim in self._claims.values()
                if claim.client_id == client_id and claim.paid_on is None
            ),
            Decimal(0),
        )

    def listed(self, client_id: UUID) -> list[DebentureClaimRecordDTO]:
        """Os créditos que a tela da conta mostra: os abertos e, por um tempo, os que o acordo
        pagou."""
        today = self._engine.current_date
        return [
            claim
            for claim in self._claims.values()
            if claim.client_id == client_id
            and (
                claim.paid_on is None
                or (
                    not _sold(claim)
                    and today <= add_months(claim.paid_on, PAID_CLAIM_MONTHS)
                )
            )
        ]

    def due(self, today: date) -> list[DebentureClaimRecordDTO]:
        """Os créditos abertos cujo dia do acordo chegou."""
        return [
            claim
            for claim in self._claims.values()
            if claim.paid_on is None and today >= claim.settles_on
        ]

    def claim_titles(
        self, issuances: Sequence[DebentureIssuanceDTO], *, offered: bool = True
    ) -> list[DebentureClaimRecordDTO]:
        """Cada título das emissões em carteira sai dela e vira crédito pelo valor do dia na
        curva. Com `offered`, o crédito tem a oferta à vista e espera o acordo; sem, ele é
        pago no próprio dia."""
        today = self._engine.current_date
        by_uuid = {str(issuance.asset.asset_uuid): issuance for issuance in issuances}
        claims: list[DebentureClaimRecordDTO] = []
        for client_id in self._accounts():
            titles = self._engine.fixed_broker.lose_titles(client_id, set(by_uuid))
            if not titles:
                continue
            player_id = UserManager.get_player_id(client_id)
            claims.extend(
                DebentureClaimRecordDTO(
                    id=None,
                    debenture_id=by_uuid[str(title.asset.asset_uuid)].id,
                    player_id=player_id,
                    client_id=client_id,
                    asset_uuid=title.asset.asset_uuid,
                    asset_id=title.asset_id,
                    investment_type=title.asset.investment_type,
                    owed=title.value,
                    applied=title.applied,
                    applied_since=title.applied_since,
                    defaulted_on=today,
                    cash_offer=claim_value(title.value) if offered else None,
                    cash_offer_until=add_months(today, CASH_OFFER_MONTHS)
                    if offered
                    else None,
                    settles_on=add_months(today, AGREEMENT_MONTHS)
                    if offered
                    else today,
                )
                for title in titles
            )
        claims = repository.debenture.add_claims(self._simulation_id, claims)
        self._claims.update({required(claim.id): claim for claim in claims})
        return claims

    def sell(self, client_id: UUID, claim_id: int) -> None:
        """Aceita a oferta à vista: paga na hora e encerra o crédito."""
        claim = self._claims.get(claim_id)
        if claim is None or claim.client_id != client_id:
            raise NotFoundError("Crédito não encontrado")
        if claim.paid_on is not None:
            raise ConflictError(PAID_ALREADY)
        until = claim.cash_offer_until
        if claim.cash_offer is None or until is None:
            raise ConflictError("Este crédito não tem oferta à vista.")
        if self._engine.current_date > until:
            raise ConflictError(
                f"A oferta à vista venceu em {until:%d/%m/%Y}: o crédito espera o acordo."
            )
        if self.pay(claim, claim.cash_offer) is None:
            raise ConflictError(PAID_ALREADY)

    def pay(self, claim: DebentureClaimRecordDTO, received: Decimal) -> Decimal | None:
        """
        Encerra o crédito pagando `received` e devolve o IR retido; nulo quando nada entra na
        conta: o crédito que já estava pago ou a conta que fechou.

        O IR é sobre o que passa do aplicado, pelo prazo até o calote, sem IOF.
        """
        engine = self._engine
        today = engine.current_date
        breakdown = redemption_breakdown(
            received,
            claim.applied,
            claim.investment_type,
            (claim.defaulted_on - claim.applied_since).days,
            None,
            engine.tax_policy_on(claim.defaulted_on),
        )
        tax = received - breakdown.net
        claim_id = required(claim.id)
        if not repository.debenture.pay_claim(
            claim_id, paid_on=today, received=received, tax=tax
        ):
            return None
        self._claims[claim_id] = claim.model_copy(
            update={"paid_on": today, "received": received, "tax": tax}
        )
        if claim.client_id not in self._accounts():
            return None
        if breakdown.net > 0:
            engine.add_cash(
                claim.client_id,
                breakdown.net,
                CashflowEventType.DEBENTURE_CLAIM_PAYMENT,
            )
        engine.fixed_broker.record_settlement(
            claim.client_id, claim.asset_id, received, tax, today
        )
        engine.record_realized(
            claim.client_id, "interest", received - claim.applied - tax
        )
        return tax

    def move(self, source: UUID, target: UUID) -> None:
        """Os créditos abertos de uma conta passam a outra, na incorporação de gestora."""
        claims = [
            claim
            for claim in self._claims.values()
            if claim.client_id == source and claim.paid_on is None
        ]
        if not claims:
            return
        player_id = UserManager.get_player_id(target)
        repository.debenture.move_claims(UserManager.get_player_id(source), player_id)
        for claim in claims:
            self._claims[required(claim.id)] = claim.model_copy(
                update={"client_id": target, "player_id": player_id}
            )
