"""Os contratos de fornecimento da partida, na memória e no banco: a proposta, a resposta, o
prazo e o fim. A conta de cada mês é a de `supply`, e o dinheiro se move no livro das
empresas."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import date, timedelta
from decimal import Decimal

from backend.core import repository
from backend.core.dates import add_months
from backend.core.dto.company import SupplyContractRecordDTO
from backend.core.enum import SupplyContractStatus
from backend.core.exceptions.http_exceptions import ConflictError, NotFoundError
from backend.core.periods import MONTHS_PER_YEAR
from backend.core.utils import required
from backend.features.companies.rules import CONTRACT_MONTHS
from backend.features.companies.supply import Contract

# A proposta que espera resposta e o contrato aceito, que ainda prende as duas pontas
_LIVE = (SupplyContractStatus.PROPOSED, SupplyContractStatus.ACTIVE)


def other_side(record: SupplyContractRecordDTO, company_id: int) -> int:
    """A outra ponta de `company_id` no contrato."""
    return record.buyer_id if company_id == record.supplier_id else record.supplier_id


def months_left(record: SupplyContractRecordDTO, day: date) -> int:
    """Quantos fechamentos faltam em `day`: a proposta tem o prazo inteiro, e o contrato
    encerrado, nenhum."""
    if record.status is SupplyContractStatus.PROPOSED:
        return CONTRACT_MONTHS
    if record.status is not SupplyContractStatus.ACTIVE:
        return 0
    first = max(day, required(record.starts_on))
    end = required(record.ends_on)
    return (end.year - first.year) * MONTHS_PER_YEAR + end.month - first.month + 1


def supply_terms(record: SupplyContractRecordDTO, day: date) -> Contract:
    """O contrato como a conta de `supply` o lê em `day`."""
    return Contract(record.units_per_month, record.price, months_left(record, day))


class SupplyLedger:
    """Os contratos de uma partida, encerrados incluídos."""

    def __init__(self, simulation_id: int) -> None:
        self._simulation_id = simulation_id
        self._records = {
            record.contract_id: record
            for record in repository.company.contracts(simulation_id)
        }

    # =========================
    # Consultas
    # =========================

    def of_company(self, company_id: int) -> list[SupplyContractRecordDTO]:
        """Os contratos da empresa, do mais antigo ao mais novo."""
        return [
            record
            for record in self._records.values()
            if company_id in (record.supplier_id, record.buyer_id)
        ]

    def proposals(self) -> list[SupplyContractRecordDTO]:
        return [
            record
            for record in self._records.values()
            if record.status is SupplyContractStatus.PROPOSED
        ]

    def in_force(self, day: date) -> list[SupplyContractRecordDTO]:
        """Os contratos que entregam no mês de `day`, do mais antigo ao mais novo."""
        return sorted(
            (
                record
                for record in self._records.values()
                if record.status is SupplyContractStatus.ACTIVE
                and required(record.starts_on) <= day
            ),
            key=lambda record: (required(record.starts_on), record.contract_id),
        )

    def find(self, company_id: int, contract_id: int) -> SupplyContractRecordDTO:
        record = self._records.get(contract_id)
        if record is None or company_id not in (record.supplier_id, record.buyer_id):
            raise NotFoundError("Contrato não encontrado")
        return record

    def proposal(self, company_id: int, contract_id: int) -> SupplyContractRecordDTO:
        record = self.find(company_id, contract_id)
        if record.status is not SupplyContractStatus.PROPOSED:
            raise ConflictError("Esta proposta já foi respondida ou venceu")
        return record

    def active(self, company_id: int, contract_id: int) -> SupplyContractRecordDTO:
        record = self.find(company_id, contract_id)
        if record.status is not SupplyContractStatus.ACTIVE:
            raise ConflictError(
                "Só um contrato aceito e não encerrado pode ser rompido"
            )
        return record

    # =========================
    # Mudanças
    # =========================

    def propose(
        self,
        *,
        supplier_id: int,
        buyer_id: int,
        proposed_by_id: int,
        price: Decimal,
        units_per_month: int,
        today: date,
    ) -> SupplyContractRecordDTO:
        record = repository.company.add_contract(
            self._simulation_id,
            supplier_id=supplier_id,
            buyer_id=buyer_id,
            proposed_by_id=proposed_by_id,
            price=price,
            units_per_month=units_per_month,
            proposed_on=today,
        )
        self._records[record.contract_id] = record
        return record

    def accept(self, record: SupplyContractRecordDTO, today: date) -> None:
        """O contrato começa no primeiro dia do mês seguinte e vale o prazo inteiro."""
        starts_on = add_months(today.replace(day=1), 1)
        self._save(
            [
                record.model_copy(
                    update={
                        "status": SupplyContractStatus.ACTIVE,
                        "starts_on": starts_on,
                        "ends_on": add_months(starts_on, CONTRACT_MONTHS)
                        - timedelta(days=1),
                    }
                )
            ]
        )

    def close(
        self,
        records: Sequence[SupplyContractRecordDTO],
        status: SupplyContractStatus,
        today: date,
    ) -> None:
        self._save(
            [
                record.model_copy(update={"status": status, "closed_on": today})
                for record in records
            ]
        )

    def expire_proposals(self, today: date) -> None:
        """Na virada do mês, a proposta sem resposta se encerra como recusada."""
        self.close(self.proposals(), SupplyContractStatus.REFUSED, today)

    def finish(self, last_day: date, today: date) -> None:
        """Encerra o contrato que fez a última entrega no mês que terminou em `last_day`."""
        self.close(
            [
                record
                for record in self.in_force(last_day)
                if required(record.ends_on) <= last_day
            ],
            SupplyContractStatus.FINISHED,
            today,
        )

    def end_company(self, company_id: int, today: date) -> None:
        """A empresa que quebrou sai dos contratos sem multa: o aceito se rompe e a
        proposta se recusa."""
        live = [r for r in self.of_company(company_id) if r.status in _LIVE]
        for status, was in (
            (SupplyContractStatus.BROKEN, SupplyContractStatus.ACTIVE),
            (SupplyContractStatus.REFUSED, SupplyContractStatus.PROPOSED),
        ):
            self.close([r for r in live if r.status is was], status, today)

    def _save(self, records: Sequence[SupplyContractRecordDTO]) -> None:
        repository.company.save_contracts(records)
        for record in records:
            self._records[record.contract_id] = record
