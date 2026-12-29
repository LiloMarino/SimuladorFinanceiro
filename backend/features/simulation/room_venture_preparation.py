"""
A preparação do banco e da empresa de cada jogador no lobby, só em memória, ao lado da
gestora (`RoomFundPreparation`): quem escolhe fundar leva o que está no perfil e o negócio
nasce no 1º dia da partida, com o capital tirado do caixa dele. O capital é uma parte do
caixa inicial da sala, e a soma dos três cabe no caixa de quem funda. A sigla vale uma vez na sala, entre os três tipos, e na aquisição
hostil a carteira inteira entra na gestora, sem banco nem empresa.
"""

from decimal import ROUND_UP, Decimal
from itertools import combinations
from threading import Lock
from typing import ClassVar

from backend.core import repository
from backend.core.dto.preparation import (
    BankIdentityDTO,
    CompanyIdentityDTO,
    FundIdentityDTO,
    MyPreparationDTO,
    PreparationsDTO,
    PreparedVentureDTO,
)
from backend.core.dto.simulation import SimulationSettingsDTO
from backend.core.dto.user import UserDTO
from backend.core.enum import AssetClass, VentureKind
from backend.core.exceptions.http_exceptions import ConflictError
from backend.core.life_budget import LifeBudget
from backend.core.runtime.settings_manager import SettingsManager
from backend.core.runtime.user_manager import UserManager
from backend.core.utils import format_money
from backend.features.banks.rules import MIN_CAPITAL_SHARE as BANK_MIN_SHARE
from backend.features.companies.rules import MIN_CAPITAL_SHARE as COMPANY_MIN_SHARE
from backend.features.simulation.room_fund_preparation import RoomFundPreparation
from backend.features.ventures.founding import FIRST_NAV

type VentureIdentity = BankIdentityDTO | CompanyIdentityDTO

TAKEOVER_REASON = (
    "Na aquisição hostil, a carteira inteira entra na gestora no 1º dia. "
    "Banco e empresa ficam de fora."
)
_LABELS = {
    VentureKind.FUND: "a gestora",
    VentureKind.BANK: "o banco",
    VentureKind.COMPANY: "a empresa",
}
_MIN_SHARES = {
    VentureKind.BANK: BANK_MIN_SHARE,
    VentureKind.COMPANY: COMPANY_MIN_SHARE,
}
_CENT = Decimal("0.01")


class RoomVenturePreparation:
    # tipo -> user_id -> o negócio que o jogador funda; quem fica sem ele não tem entrada
    _entries: ClassVar[dict[VentureKind, dict[int, VentureIdentity]]] = {
        VentureKind.BANK: {},
        VentureKind.COMPANY: {},
    }
    _lock = Lock()

    @classmethod
    def unavailable_reason(
        cls, kind: VentureKind, settings: SimulationSettingsDTO
    ) -> str | None:
        """Por que as regras deixam o banco ou a empresa de fora da partida; nulo quando entram."""
        if settings.is_fund_takeover:
            return TAKEOVER_REASON
        if kind is VentureKind.BANK and not settings.bank_enabled:
            return "Os bancos estão desligados nas regras."
        if kind is VentureKind.COMPANY and not settings.company_enabled:
            return "As empresas estão desligadas nas regras."
        return None

    @staticmethod
    def minimum_capital(kind: VentureKind, settings: SimulationSettingsDTO) -> Decimal:
        """O menor capital do negócio na sala: a parte mínima do caixa inicial, e pelo menos uma ação."""
        return max(_MIN_SHARES[kind] * settings.starting_cash, FIRST_NAV)

    @classmethod
    def capital_of(
        cls,
        kind: VentureKind,
        identity: VentureIdentity,
        settings: SimulationSettingsDTO,
    ) -> Decimal:
        """O capital em reais que o banco ou a empresa leva nesta sala; abaixo do mínimo, entra no mínimo."""
        chosen = identity.capital_share * settings.starting_cash
        return max(chosen, cls.minimum_capital(kind, settings)).quantize(
            _CENT, rounding=ROUND_UP
        )

    @staticmethod
    def fund_capital_of(
        identity: FundIdentityDTO, settings: SimulationSettingsDTO
    ) -> Decimal:
        """O caixa que o jogador leva para a gestora nesta sala; o que não chega a uma cota não sai dele."""
        chosen = (identity.capital_share * settings.starting_cash).quantize(
            _CENT, rounding=ROUND_UP
        )
        return chosen if chosen >= FIRST_NAV else Decimal(0)

    @staticmethod
    def first_day_cash(user: UserDTO, settings: SimulationSettingsDTO) -> Decimal:
        """O caixa com que o jogador começa: o da sala, ajustado pela profissão dele."""
        profession = UserManager.get_profession(user.client_id)
        if profession is None:
            return settings.starting_cash
        return (
            LifeBudget.of(settings)
            .for_profession(profession)
            .starting_capital(
                settings.starting_cash, settings.start_date, settings.end_date
            )
        )

    @classmethod
    def choose(
        cls,
        me: UserDTO,
        kind: VentureKind,
        found: bool,
        identity: VentureIdentity | None,
    ) -> None:
        """Liga ou desliga o "Fundar no 1º dia" de `me`; ligar pede que os capitais caibam no caixa dele."""
        reason = RoomFundPreparation.locked_reason()
        if reason is not None:
            raise ConflictError(reason)
        if not found:
            with cls._lock:
                cls._entries[kind].pop(me.id, None)
            return
        settings = SettingsManager.get()
        reason = cls.unavailable_reason(kind, settings)
        if reason is not None:
            raise ConflictError(reason)
        if identity is None:
            raise ConflictError(
                "Salve o seu banco antes de fundá-lo."
                if kind is VentureKind.BANK
                else "Salve a sua empresa antes de fundá-la."
            )
        fund = RoomFundPreparation.identity_of(me.id)
        others = (
            cls.fund_capital_of(fund, settings)
            if fund is not None and settings.funds_enabled
            else Decimal(0)
        )
        with cls._lock:
            # Quem já está ligado só troca a identidade; a soma se confere ao ligar
            if me.id not in cls._entries[kind]:
                others += cls._capitals(me, settings, besides=kind)
                cls._ensure_fits(
                    me, settings, others + cls.capital_of(kind, identity, settings)
                )
            cls._entries[kind][me.id] = identity

    @classmethod
    def ensure_fund_fits(cls, me: UserDTO, identity: FundIdentityDTO) -> None:
        """Conferido ao ligar a gestora: o capital dela cabe no caixa de `me` junto com o do banco e o da empresa."""
        settings = SettingsManager.get()
        if not settings.funds_enabled or settings.is_fund_takeover:
            return
        with cls._lock:
            others = cls._capitals(me, settings)
        cls._ensure_fits(me, settings, others + cls.fund_capital_of(identity, settings))

    @classmethod
    def _capitals(
        cls,
        me: UserDTO,
        settings: SimulationSettingsDTO,
        besides: VentureKind | None = None,
    ) -> Decimal:
        """Quanto o banco e a empresa ligados de `me` tiram do caixa dele. Chamado com o lock tomado."""
        return sum(
            (
                cls.capital_of(kind, entries[me.id], settings)
                for kind, entries in cls._entries.items()
                if kind is not besides
                and me.id in entries
                and cls.unavailable_reason(kind, settings) is None
            ),
            Decimal(0),
        )

    @classmethod
    def _ensure_fits(
        cls, me: UserDTO, settings: SimulationSettingsDTO, total: Decimal
    ) -> None:
        cash = cls.first_day_cash(me, settings)
        if total > cash:
            raise ConflictError(
                f"Os capitais somam {format_money(total)} e o seu caixa no "
                f"1º dia é {format_money(cash)}."
            )

    @classmethod
    def restore(cls, me: UserDTO, kind: VentureKind, identity: VentureIdentity) -> bool:
        """Quem fundou na última sala volta fundando; diz se recriou."""
        if RoomFundPreparation.locked_reason() is not None:
            return False
        with cls._lock:
            if me.id in cls._entries[kind]:
                return False
            cls._entries[kind][me.id] = identity
        return True

    @classmethod
    def drop(cls, user_id: int) -> None:
        """O jogador saiu da sala de vez: somem as escolhas dele."""
        with cls._lock:
            for entries in cls._entries.values():
                entries.pop(user_id, None)

    @classmethod
    def clear(cls) -> None:
        """A partida começou: a próxima sala começa sem preparação."""
        with cls._lock:
            for entries in cls._entries.values():
                entries.clear()

    @classmethod
    def prepared(
        cls,
        kind: VentureKind,
        humans: list[UserDTO],
        settings: SimulationSettingsDTO,
    ) -> list[tuple[UserDTO, VentureIdentity]]:
        """Quem funda o banco ou a empresa: só quem está na sala, em ordem de usuário, e só com o tipo valendo nas regras."""
        if cls.unavailable_reason(kind, settings) is not None:
            return []
        with cls._lock:
            entries = dict(cls._entries[kind])
        return [
            (u, entries[u.id])
            for u in sorted(humans, key=lambda u: u.id)
            if u.id in entries
        ]

    @classmethod
    def conflicts(
        cls, humans: list[UserDTO], settings: SimulationSettingsDTO
    ) -> list[str]:
        """Sigla de banco ou empresa com as letras de um ativo, e as quatro letras repetidas entre os negócios da sala."""
        ventures: list[tuple[UserDTO, VentureKind, str]] = []
        if settings.funds_enabled:
            ventures.extend(
                (user, VentureKind.FUND, fund.ticker)
                for user, fund in RoomFundPreparation.prepared(humans)
            )
        messages: list[str] = []
        for kind in (VentureKind.BANK, VentureKind.COMPANY):
            for user, identity in cls.prepared(kind, humans, settings):
                ventures.append((user, kind, identity.ticker))
                if repository.venture.letters_taken(identity.ticker, AssetClass.STOCK):
                    messages.append(
                        f"{user.nickname}: as letras {identity.ticker[:4]} da sigla "
                        f"{identity.ticker} já são de um ativo."
                    )
        for (user, kind, ticker), (other, other_kind, other_ticker) in combinations(
            ventures, 2
        ):
            letters = ticker[:4]
            # Duas gestoras com a mesma sigla já são conflito da preparação delas
            if letters != other_ticker[:4] or kind is other_kind is VentureKind.FUND:
                continue
            if user.id == other.id:
                messages.append(
                    f"{user.nickname}: {_LABELS[kind]} e {_LABELS[other_kind]} usam "
                    f"as mesmas letras de sigla, {letters}."
                )
            else:
                messages.append(
                    f"{user.nickname} e {other.nickname} usam as mesmas letras de "
                    f"sigla, {letters} ({_LABELS[kind]} de {user.nickname} e "
                    f"{_LABELS[other_kind]} de {other.nickname})."
                )
        return messages

    @classmethod
    def apply(cls, snapshot: PreparationsDTO, humans: list[UserDTO]) -> PreparationsDTO:
        """A preparação da sala acrescida dos bancos, das empresas e dos conflitos de sigla."""
        settings = SettingsManager.get()

        def listed(kind: VentureKind) -> list[PreparedVentureDTO]:
            return [
                PreparedVentureDTO(
                    nickname=user.nickname,
                    name=identity.name,
                    ticker=identity.ticker,
                )
                for user, identity in cls.prepared(kind, humans, settings)
            ]

        return snapshot.model_copy(
            update={
                "banks": listed(VentureKind.BANK),
                "companies": listed(VentureKind.COMPANY),
                "venture_conflicts": cls.conflicts(humans, settings),
            }
        )

    @classmethod
    def with_mine(cls, mine: MyPreparationDTO, me: UserDTO) -> MyPreparationDTO:
        """A preparação privada acrescida do caixa do 1º dia de `me` e do capital mínimo da sala."""
        settings = SettingsManager.get()
        return mine.model_copy(
            update={
                "first_day_cash": cls.first_day_cash(me, settings),
                "minimum_capital": max(
                    cls.minimum_capital(kind, settings)
                    for kind in (VentureKind.BANK, VentureKind.COMPANY)
                ),
            }
        )

    @classmethod
    def ensure_ready(
        cls, humans: list[UserDTO], settings: SimulationSettingsDTO
    ) -> None:
        """Conferido ao iniciar: a sigla de banco e de empresa está livre no catálogo e na sala."""
        conflicts = cls.conflicts(humans, settings)
        if conflicts:
            raise ConflictError(
                "Há negócios em conflito na preparação: " + " ".join(conflicts)
            )
