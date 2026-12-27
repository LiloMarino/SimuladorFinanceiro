"""O ranking de crédito da sala: os bancos dos jogadores contra os bancões, no mercado que o
público pode dever."""

from collections.abc import Mapping, Sequence
from decimal import ROUND_DOWN, Decimal
from typing import NamedTuple

from backend.core.dto.bank import BankRankDTO, BankSummaryDTO
from backend.core.money import CENT
from backend.features.banks.rules import BIG_BANK_CREDIT, CREDIT_DEMAND_MULTIPLE

# A fatia sai com três casas, uma casa decimal de porcentagem
_SHARE_UNITS = 1000


class _Row(NamedTuple):
    name: str
    bank_id: int | None
    owner_player_id: int | None
    owner: str | None
    credit: Decimal
    share: Decimal


def _market(base: Decimal, lent: Decimal) -> Decimal:
    """O crédito que o público pode dever, ou o que os bancos da sala emprestaram, quando
    passa disso."""
    return max(base * CREDIT_DEMAND_MULTIPLE, lent)


def _big_bank_credits(left: Decimal) -> dict[str, Decimal]:
    """O que os bancos da sala não emprestaram, repartido entre os bancões pela carteira real
    de cada um."""
    total = sum(BIG_BANK_CREDIT.values(), Decimal(0))
    return {
        bank.value: (left * weight / total).quantize(CENT, ROUND_DOWN)
        for bank, weight in BIG_BANK_CREDIT.items()
    }


def _rounded(shares: Sequence[Decimal]) -> list[Decimal]:
    """As fatias arredondadas de modo que a soma continua 100%: a sobra vai, de milésimo em
    milésimo, para quem mais perdeu no corte."""
    units = [share * _SHARE_UNITS for share in shares]
    floors = [unit.to_integral_value(ROUND_DOWN) for unit in units]
    missing = int(_SHARE_UNITS - sum(floors, Decimal(0)))
    lost = sorted(range(len(units)), key=lambda i: units[i] - floors[i], reverse=True)
    for index in lost[:missing]:
        floors[index] += 1
    return [floor / _SHARE_UNITS for floor in floors]


def credit_ranking(base: Decimal, banks: Sequence[BankSummaryDTO]) -> list[BankRankDTO]:
    """Os bancos do maior crédito para o menor, com a posição e a fatia do mercado; quem
    empata divide a posição."""
    lent = sum((bank.credit for bank in banks), Decimal(0))
    market = _market(base, lent)
    big = _big_bank_credits(market - lent)
    # Antes de a sala aportar não há mercado, e os bancões aparecem pela proporção real
    weights = sum(BIG_BANK_CREDIT.values(), Decimal(0))
    rows = [
        _Row(
            bank.name,
            bank.id,
            bank.owner_player_id,
            bank.owner,
            bank.credit,
            bank.credit / market if market else Decimal(0),
        )
        for bank in banks
    ] + [
        _Row(
            bank.value,
            None,
            None,
            None,
            big[bank.value],
            big[bank.value] / market if market else weight / weights,
        )
        for bank, weight in BIG_BANK_CREDIT.items()
    ]
    rows.sort(key=lambda row: (-row.share, row.name))
    shares = _rounded([row.share for row in rows])
    return [
        BankRankDTO(
            position=1 + sum(other.share > row.share for other in rows),
            name=row.name,
            bank_id=row.bank_id,
            owner_player_id=row.owner_player_id,
            owner=row.owner,
            credit=row.credit,
            share=share,
        )
        for row, share in zip(rows, shares, strict=True)
    ]


def tops_ranking(base: Decimal, credits: Mapping[int, Decimal], player_id: int) -> bool:
    """Se o banco do jogador, em `credits` por dono, é o 1º do ranking e passou o maior
    bancão."""
    own = credits.get(player_id, Decimal(0))
    lent = sum(credits.values(), Decimal(0))
    big = _big_bank_credits(_market(base, lent) - lent)
    return own > 0 and own > max(big.values()) and own >= max(credits.values())
