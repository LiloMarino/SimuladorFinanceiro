"""Os bots e os bancos: quais fundam banco e com que nome, e a mesa que leva os bots aos
títulos de banco."""

from __future__ import annotations

import random
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date
from decimal import ROUND_DOWN, Decimal
from functools import cache
from typing import TYPE_CHECKING
from uuid import UUID

from backend.core.dto.fixed_income_asset import (
    FixedIncomeAssetDTO,
    FixedIncomeOfferDTO,
)
from backend.core.dto.player import PlayerDTO
from backend.core.enum import PlayerKind, RateIndexType
from backend.core.money import CENT
from backend.core.utils import required
from backend.features.banks.rules import (
    BANKER_STYLES,
    BOT_ISSUANCE_SHARE,
    FGC_LIMIT,
    BankerRules,
)
from backend.features.fixed_income.accrual import income_tax_rate, redemption_date

if TYPE_CHECKING:
    from backend.features.banks.book import BankBook
    from backend.features.simulation.simulation_engine import SimulationEngine

# Nomes de árvores, frutas e pássaros, que não lembram banco de verdade
BOT_BANK_NAMES: tuple[tuple[str, str], ...] = (
    ("JQTB3", "Banco Jequitibá"),
    ("SBIA3", "Banco Sabiá"),
    ("CUMA3", "Banco Cumaru"),
    ("TCMA3", "Banco Tucumã"),
    ("SRGL3", "Banco Seriguela"),
    ("UMBZ3", "Banco Umbuzeiro"),
    ("AROE3", "Banco Aroeira"),
    ("JTBA3", "Banco Jatobá"),
)


@cache
def _draw(seed: int, nickname: str) -> float:
    return random.Random(f"{seed}:bot-banks:{nickname}").random()


def founders(seed: int, bots: Sequence[PlayerDTO], count: int) -> list[PlayerDTO]:
    """Os bots que fundam banco nesta partida: o sorteio sai da semente, e o bot que entra
    depois não muda a ordem dos que já estavam."""
    return sorted(bots, key=lambda bot: _draw(seed, bot.nickname))[:count]


def styles(seed: int, bots: Sequence[PlayerDTO]) -> dict[int, BankerRules]:
    """O estilo de banqueiro de cada bot, por id: a ordem do sorteio os reveza."""
    return {
        bot.id: BANKER_STYLES[index % len(BANKER_STYLES)]
        for index, bot in enumerate(founders(seed, bots, len(bots)))
    }


def bank_names(seed: int) -> list[tuple[str, str]]:
    """Os tickers e nomes na ordem em que a partida os usa."""
    return random.Random(f"{seed}:bank-names").sample(
        BOT_BANK_NAMES, len(BOT_BANK_NAMES)
    )


@dataclass
class _Session:
    """O que a mesa conta uma vez por pregão e atualiza a cada compra."""

    day: date
    # Os bancos abaixo da Basileia mínima, por id, com o nome: aplicar e resgatar não mexem
    # no índice, então vale o pregão inteiro
    weak: dict[int, str]
    counted: bool = False
    # O que cada bot tem em cada banco, a valor de hoje, por (conta, banco)
    held: dict[tuple[UUID, int], Decimal] = field(default_factory=dict)
    # O que os bots somados já aplicaram em cada emissão, pelo id do título
    bought: dict[str, Decimal] = field(default_factory=dict)


class BotDesk:
    """A mesa de renda fixa dos bots nos bancos: o que da aplicação da estratégia vai para
    título de banco, dentro das travas, e o que sai do banco fraco."""

    def __init__(
        self,
        book: BankBook,
        engine: SimulationEngine,
        participants: Callable[[], list[PlayerDTO]],
    ) -> None:
        self._book = book
        self._engine = engine
        self._participants = participants
        self._session: _Session | None = None

    def serves(self, client_id: UUID) -> bool:
        return any(
            player.client_id == client_id and player.kind == PlayerKind.BOT
            for player in self._participants()
        )

    def weak_titles(self, client_id: UUID) -> Mapping[str, str]:
        """Os títulos da conta cujo banco está abaixo da Basileia mínima, pelo id do título,
        com o nome do banco."""
        banks = self._today().weak
        if not banks:
            return {}
        return {
            str(asset_uuid): banks[issuance.bank_id]
            for asset_uuid in self._engine.fixed_broker.get_fixed_positions(client_id)
            if (issuance := self._book.issuance_of(str(asset_uuid))) is not None
            and issuance.bank_id in banks
        }

    def split(
        self,
        client_id: UUID,
        asset: FixedIncomeAssetDTO,
        value: Decimal,
        offers: Sequence[FixedIncomeOfferDTO],
    ) -> list[tuple[FixedIncomeAssetDTO, Decimal]]:
        """A parte de `value`, que iria para `asset`, que vai para título de banco: o que paga
        mais depois do IR que a melhor oferta do mercado, sem travar o dinheiro por mais tempo.
        """
        if asset.rate_index is not RateIndexType.CDI:
            return []
        today = self._engine.current_date
        floor = max(
            (
                offer.interest_rate * (1 - offer.income_tax_rate_at_maturity)
                for offer in offers
                if offer.rate_index is RateIndexType.CDI
                and offer.player_cap is None
                and (offer.daily_liquidity or not asset.daily_liquidity)
            ),
            default=Decimal(0),
        )
        policy = self._engine.tax_policy_on(today)
        # No empate vale o banco mais antigo, e a mesma partida decide sempre igual
        candidates = sorted(
            (
                (net, self._age(str(title.asset_uuid)), title)
                for title in self._book.offered_assets()
                if (title.daily_liquidity or not asset.daily_liquidity)
                and (
                    title.daily_liquidity or title.maturity_date <= asset.maturity_date
                )
                and (
                    net := title.interest_rate
                    * (
                        1
                        - income_tax_rate(
                            title.investment_type,
                            (redemption_date(title.maturity_date) - today).days,
                            policy,
                        )
                    )
                )
                > floor
            ),
            key=lambda candidate: (-candidate[0], candidate[1]),
        )
        parts: list[tuple[FixedIncomeAssetDTO, Decimal]] = []
        for _, _, title in candidates:
            key = str(title.asset_uuid)
            amount = min(value, self._room(client_id, key)).quantize(CENT, ROUND_DOWN)
            if amount < 1:
                continue
            self._record(client_id, key, amount)
            parts.append((title, amount))
            value -= amount
        return parts

    def _age(self, key: str) -> tuple[int, str]:
        issuance = required(self._book.issuance_of(key))
        return issuance.bank_id, issuance.product.value

    def _record(self, client_id: UUID, key: str, amount: Decimal) -> None:
        """A compra decidida já conta para os próximos bots do pregão."""
        session = self._count()
        issuance = required(self._book.issuance_of(key))
        pair = (client_id, issuance.bank_id)
        session.held[pair] = session.held.get(pair, Decimal(0)) + amount
        session.bought[key] = session.bought.get(key, Decimal(0)) + amount

    def _room(self, client_id: UUID, key: str) -> Decimal:
        """Quanto o bot ainda pode aplicar no título: até o limite do FGC no banco, a fatia
        dos bots na emissão e o que o banco tem à venda; nada no banco dele nem no fraco."""
        issuance = self._book.issuance_of(key)
        if issuance is None:
            return Decimal(0)
        bank = self._book.market.find_by_id(issuance.bank_id)
        if bank is None or bank.terms.id in self._today().weak:
            return Decimal(0)
        if any(
            player.id == bank.terms.manager_player_id and player.client_id == client_id
            for player in self._participants()
        ):
            return Decimal(0)
        session = self._count()
        return max(
            Decimal(0),
            min(
                FGC_LIMIT - session.held.get((client_id, bank.terms.id), Decimal(0)),
                BOT_ISSUANCE_SHARE * issuance.volume
                - session.bought.get(key, Decimal(0)),
                self._book.available(bank, issuance.product),
            ),
        )

    def _today(self) -> _Session:
        today = self._engine.current_date
        if self._session is None or self._session.day != today:
            weak = {
                bank.terms.id: bank.terms.name
                for bank in self._book.market.ventures.values()
                if not self._book.balance(bank).healthy
            }
            self._session = _Session(today, weak)
        return self._session

    def _count(self) -> _Session:
        """A conta do pregão, montada uma vez: as carteiras de todos os bots."""
        session = self._today()
        if session.counted:
            return session
        for player in self._participants():
            if player.kind != PlayerKind.BOT:
                continue
            positions = self._engine.fixed_broker.get_fixed_positions(player.client_id)
            for asset_uuid, position in positions.items():
                key = str(asset_uuid)
                issuance = self._book.issuance_of(key)
                if issuance is None:
                    continue
                pair = (player.client_id, issuance.bank_id)
                session.held[pair] = (
                    session.held.get(pair, Decimal(0)) + position.current_value
                )
                session.bought[key] = (
                    session.bought.get(key, Decimal(0)) + position.total_applied
                )
        session.counted = True
        return session
