"""
O catálogo de imprevistos de fábrica da vida financeira: família, peso, efeito, valor em
despesas mensais e o texto que cada profissão lê. O catálogo é dado puro: o sorteio
mora no `life_events.py` da simulação e a lista da partida, em `dto/life.py`.

Os pesos dos tipos bons somam 10 dos 40 do catálogo: com as três famílias em Normal,
um imprevisto em cada quatro é bom. O valor esperado do bom fica abaixo do ruim, e o
imprevisto segue sendo, na média, um custo que pede reserva de emergência.
"""

from dataclasses import dataclass, field
from decimal import Decimal

from backend.core.enum import LifeEventEffect, LifeEventFamily, LifeEventKey, Profession


@dataclass(frozen=True)
class LifeEventSpec:
    key: LifeEventKey
    label: str
    family: LifeEventFamily
    effect: LifeEventEffect
    # Chance relativa entre os tipos quando sai um imprevisto
    weight: int
    # Quantas despesas mensais saem (ou entram) do caixa
    expense_multiple: Decimal
    # O nome do tipo para quem tem a profissão, quando difere do genérico
    by_profession: dict[Profession, str] = field(default_factory=dict)


def _out(
    key: LifeEventKey,
    label: str,
    weight: int,
    multiple: str,
    **by_profession: str,
) -> LifeEventSpec:
    return LifeEventSpec(
        key,
        label,
        LifeEventFamily.EXPENSES,
        LifeEventEffect.CASH_OUT,
        weight,
        Decimal(multiple),
        _texts(by_profession),
    )


def _in(
    key: LifeEventKey,
    label: str,
    weight: int,
    multiple: str,
    **by_profession: str,
) -> LifeEventSpec:
    return LifeEventSpec(
        key,
        label,
        LifeEventFamily.GOOD,
        LifeEventEffect.CASH_IN,
        weight,
        Decimal(multiple),
        _texts(by_profession),
    )


def _texts(by_profession: dict[str, str]) -> dict[Profession, str]:
    return {Profession[name]: text for name, text in by_profession.items()}


LIFE_EVENT_CATALOG: tuple[LifeEventSpec, ...] = (
    # Despesas
    _out(LifeEventKey.REPAIR, "Conserto do carro", 3, "1"),
    _out(LifeEventKey.HEALTH, "Despesa de saúde", 2, "2"),
    _out(LifeEventKey.HOME_REPAIR, "Conserto da casa", 2, "1.5"),
    _out(LifeEventKey.APPLIANCE, "Eletrodoméstico queimado", 3, "0.75"),
    _out(LifeEventKey.PHONE, "Celular quebrado", 3, "0.5"),
    _out(LifeEventKey.TRAFFIC_FINE, "Multa de trânsito", 3, "0.25"),
    _out(LifeEventKey.VET, "Veterinário", 2, "0.5"),
    _out(LifeEventKey.DENTIST, "Dentista de urgência", 2, "0.75"),
    _out(LifeEventKey.CARD_SCAM, "Golpe no cartão", 2, "1"),
    _out(LifeEventKey.EMERGENCY_TRIP, "Viagem de emergência", 1, "1"),
    _out(LifeEventKey.CONDO_FEE, "Rateio extra do condomínio", 3, "0.5"),
    _out(LifeEventKey.RELATIVE_HELP, "Ajuda a um parente", 1, "1"),
    # Renda e emprego
    LifeEventSpec(
        LifeEventKey.LAYOFF,
        "Demissão",
        LifeEventFamily.INCOME,
        LifeEventEffect.SKIP_NEXT_SALARY,
        1,
        Decimal(0),
    ),
    LifeEventSpec(
        LifeEventKey.SETBACK,
        "Revés da profissão",
        LifeEventFamily.INCOME,
        LifeEventEffect.CASH_OUT,
        2,
        Decimal(1),
        _texts(
            {
                "CLT": "Curso exigido pago do bolso",
                "PUBLIC_SERVANT": "Desconto extra na folha",
                "ENTREPRENEUR": "Máquina quebrada",
                "RETIREE": "Reajuste do plano de saúde",
                "WELFARE": "Ferramenta do bico quebrada",
                "LANDLORD": "Reforma entre inquilinos",
                "EXPORTER": "Carga retida no porto",
                "BANKER": "Multa por erro de conformidade",
                "FREELANCER": "Notebook quebrado",
                "BROKER": "Operação estornada",
                "HEIR": "Taxa do inventário",
                "NEW_GRADUATE": "Mudança de cidade pelo emprego",
                "ADMINISTRATOR": "Curso de reciclagem pago do bolso",
                "COMMISSIONED": "Contribuição extra ao partido",
                "OFFERS_BANKER": "Oferta cancelada sem comissão",
            }
        ),
    ),
    # Eventos bons
    _in(LifeEventKey.TAX_REFUND, "Restituição do imposto de renda", 2, "1"),
    _in(
        LifeEventKey.WORK_BONUS,
        "Bônus do trabalho",
        2,
        "1",
        CLT="PLR",
        PUBLIC_SERVANT="Gratificação",
        ENTREPRENEUR="Cliente pagou adiantado",
        RETIREE="Cota antiga do PIS/Pasep",
        WELFARE="Bico extra",
        LANDLORD="Multa por atraso do inquilino",
        EXPORTER="Embarque pago adiantado",
        BANKER="PLR do banco",
        FREELANCER="Cliente pagou adiantado",
        BROKER="Comissão extra",
        HEIR="Distribuição do fundo da família",
        NEW_GRADUATE="Bônus de contratação",
        ADMINISTRATOR="Bônus por metas de gestão",
        COMMISSIONED="Gratificação de função comissionada",
        OFFERS_BANKER="Bônus da oferta bem-sucedida",
    ),
    _in(LifeEventKey.RAFFLE, "Prêmio de sorteio", 1, "0.5"),
    _in(LifeEventKey.SMALL_INHERITANCE, "Herança pequena", 1, "3"),
    _in(LifeEventKey.USED_SALE, "Venda de um bem usado", 2, "0.75"),
    _in(LifeEventKey.FAMILY_GIFT, "Presente de família", 1, "0.5"),
    LifeEventSpec(
        LifeEventKey.BOOM,
        "Boa fase da profissão",
        LifeEventFamily.GOOD,
        LifeEventEffect.CASH_IN,
        1,
        Decimal(1),
        _texts(
            {
                "CLT": "Hora extra paga",
                "PUBLIC_SERVANT": "Auxílio de função",
                "ENTREPRENEUR": "Contrato grande",
                "RETIREE": "Revisão da aposentadoria",
                "WELFARE": "Cliente novo no bico",
                "LANDLORD": "Multa de rescisão recebida",
                "EXPORTER": "Contrato de exportação novo",
                "BANKER": "Bônus por metas batidas",
                "FREELANCER": "Projeto grande fechado",
                "BROKER": "Comissão de uma grande operação",
                "HEIR": "Venda de um imóvel da família",
                "NEW_GRADUATE": "Promoção inesperada",
                "ADMINISTRATOR": "Convite para liderar um projeto",
                "COMMISSIONED": "Nomeação para um cargo melhor",
                "OFFERS_BANKER": "Oferta recorde fechada",
            }
        ),
    ),
)

TEXTS_BY_KEY: dict[LifeEventKey, dict[Profession, str]] = {
    spec.key: spec.by_profession for spec in LIFE_EVENT_CATALOG if spec.by_profession
}


def life_event_label(
    key: LifeEventKey, label: str, profession: Profession | None
) -> str:
    """O nome do imprevisto para quem tem a profissão; sem profissão (ou sem texto dela), o nome genérico do tipo."""
    if profession is None:
        return label
    return TEXTS_BY_KEY.get(key, {}).get(profession, label)
