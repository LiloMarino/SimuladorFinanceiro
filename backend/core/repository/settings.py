from decimal import Decimal
from typing import Any

from sqlalchemy.orm import Session

from backend.core.decorators.transactional_method import transactional
from backend.core.dto.preparation import (
    BankIdentityDTO,
    CompanyIdentityDTO,
    FundIdentityDTO,
    PartyIdentityDTO,
)
from backend.core.dto.strategy import StrategyParamValue
from backend.core.enum import FundPreparationKind, PreparationKind, Profession
from backend.core.exceptions.http_exceptions import NotFoundError
from backend.core.models.models import Users

MY_PARTY_KEY = "my_party"
MY_FUND_KEY = "my_fund"
FUND_CHOICE_KEY = "fund_choice"
MY_BANK_KEY = "my_bank"
BANK_CHOICE_KEY = "bank_choice"
MY_COMPANY_KEY = "my_company"
COMPANY_CHOICE_KEY = "company_choice"
PARTY_CONTRIBUTION_KEY = "party_contribution"
STRATEGY_PARAMS_KEY = "strategy_params"
PREPARATION_CHOICE_KEY = "preparation_choice"
COVER_WITH_TREASURY_KEY = "cover_with_treasury"
PROFESSION_KEY = "profession"
PARTY_CHOICE_KEY = "commissioned_party"
# O que o bot, que não tem conta nem perfil, usa dos ajustes de conta
DEFAULT_COVER_WITH_TREASURY = False
DEFAULT_PARTY_CONTRIBUTION = Decimal(0)
# As chaves que o jogador grava pelas rotas próprias do perfil, e que as preferências atravessam
PROFILE_KEYS = frozenset(
    {
        MY_PARTY_KEY,
        MY_FUND_KEY,
        FUND_CHOICE_KEY,
        MY_BANK_KEY,
        BANK_CHOICE_KEY,
        MY_COMPANY_KEY,
        COMPANY_CHOICE_KEY,
        PARTY_CONTRIBUTION_KEY,
        STRATEGY_PARAMS_KEY,
        PREPARATION_CHOICE_KEY,
        COVER_WITH_TREASURY_KEY,
        PROFESSION_KEY,
        PARTY_CHOICE_KEY,
    }
)


class SettingsRepository:
    @transactional
    def get_by_user_id(self, session: Session, user_id: int) -> dict[str, Any]:
        settings = session.query(Users.settings).filter(Users.id == user_id).scalar()
        if settings is None:
            raise NotFoundError("Usuário não encontrado.")
        return settings

    @transactional
    def update_by_user_id(
        self, session: Session, user_id: int, settings: dict[str, Any]
    ) -> None:
        (
            session.query(Users)
            .filter(Users.id == user_id)
            .update(
                {"settings": settings},
                synchronize_session=False,
            )
        )

    def get_my_party(self, user_id: int) -> PartyIdentityDTO | None:
        """O Meu partido salvo no perfil; nulo enquanto o jogador não salvou um."""
        raw = self.get_by_user_id(user_id).get(MY_PARTY_KEY)
        return None if raw is None else PartyIdentityDTO.model_validate(raw)

    def set_my_party(self, user_id: int, party: PartyIdentityDTO) -> None:
        self._set_key(user_id, MY_PARTY_KEY, party.model_dump(mode="json"))

    def get_my_fund(self, user_id: int) -> FundIdentityDTO | None:
        """A Minha gestora salva no perfil; nula enquanto o jogador não salvou uma."""
        raw = self.get_by_user_id(user_id).get(MY_FUND_KEY)
        return None if raw is None else FundIdentityDTO.model_validate(raw)

    def set_my_fund(self, user_id: int, fund: FundIdentityDTO) -> None:
        self._set_key(user_id, MY_FUND_KEY, fund.model_dump(mode="json"))

    def get_fund_choice(self, user_id: int) -> FundPreparationKind:
        """A última escolha da gestora no lobby; sem escolha salva, o jogador fica sem gestora."""
        raw = self.get_by_user_id(user_id).get(FUND_CHOICE_KEY)
        return (
            FundPreparationKind.FOUND
            if raw == FundPreparationKind.FOUND.value
            else FundPreparationKind.NONE
        )

    def set_fund_choice(self, user_id: int, kind: FundPreparationKind) -> None:
        self._set_key(user_id, FUND_CHOICE_KEY, kind.value)

    def get_my_bank(self, user_id: int) -> BankIdentityDTO | None:
        """O Meu banco salvo no perfil; nulo enquanto o jogador não salvou um."""
        raw = self.get_by_user_id(user_id).get(MY_BANK_KEY)
        return None if raw is None else BankIdentityDTO.model_validate(raw)

    def set_my_bank(self, user_id: int, bank: BankIdentityDTO) -> None:
        self._set_key(user_id, MY_BANK_KEY, bank.model_dump(mode="json"))

    def get_my_company(self, user_id: int) -> CompanyIdentityDTO | None:
        """A Minha empresa salva no perfil; nula enquanto o jogador não salvou uma."""
        raw = self.get_by_user_id(user_id).get(MY_COMPANY_KEY)
        return None if raw is None else CompanyIdentityDTO.model_validate(raw)

    def set_my_company(self, user_id: int, company: CompanyIdentityDTO) -> None:
        self._set_key(user_id, MY_COMPANY_KEY, company.model_dump(mode="json"))

    def get_bank_choice(self, user_id: int) -> bool:
        """Se a última escolha no lobby foi fundar o banco."""
        return bool(self.get_by_user_id(user_id).get(BANK_CHOICE_KEY, False))

    def set_bank_choice(self, user_id: int, found: bool) -> None:
        self._set_key(user_id, BANK_CHOICE_KEY, found)

    def get_company_choice(self, user_id: int) -> bool:
        """Se a última escolha no lobby foi fundar a empresa."""
        return bool(self.get_by_user_id(user_id).get(COMPANY_CHOICE_KEY, False))

    def set_company_choice(self, user_id: int, found: bool) -> None:
        self._set_key(user_id, COMPANY_CHOICE_KEY, found)

    def get_party_contribution(self, user_id: int) -> Decimal:
        """A contribuição mensal que o jogador leva a cada partido; zero enquanto não salvou uma."""
        raw = self.get_by_user_id(user_id).get(PARTY_CONTRIBUTION_KEY)
        return DEFAULT_PARTY_CONTRIBUTION if raw is None else Decimal(str(raw))

    def set_party_contribution(self, user_id: int, amount: Decimal) -> None:
        self._set_key(user_id, PARTY_CONTRIBUTION_KEY, str(amount))

    def get_cover_with_treasury(self, user_id: int) -> bool:
        """Se o resgate automático também vende Prefixado e IPCA+ (a mercado) para cobrir despesas; desligado até o jogador ligar."""
        return bool(
            self.get_by_user_id(user_id).get(
                COVER_WITH_TREASURY_KEY, DEFAULT_COVER_WITH_TREASURY
            )
        )

    def set_cover_with_treasury(self, user_id: int, enabled: bool) -> None:
        self._set_key(user_id, COVER_WITH_TREASURY_KEY, enabled)

    def get_profession(self, user_id: int) -> Profession | None:
        """A profissão que o jogador levou da última sala; nula enquanto ele não escolheu uma."""
        raw = self.get_by_user_id(user_id).get(PROFESSION_KEY)
        return None if raw is None else Profession(raw)

    def set_profession(self, user_id: int, profession: Profession) -> None:
        self._set_key(user_id, PROFESSION_KEY, profession.value)

    def get_party_choice(self, user_id: int) -> str | None:
        """A sigla do partido que o jogador escolheu como Comissionado na última sala; nula sem escolha."""
        return self.get_by_user_id(user_id).get(PARTY_CHOICE_KEY)

    def set_party_choice(self, user_id: int, party: str | None) -> None:
        self._set_key(user_id, PARTY_CHOICE_KEY, party)

    def get_strategy_params(
        self, user_id: int
    ) -> dict[str, dict[str, StrategyParamValue]]:
        """Os últimos parâmetros de cada estratégia, pela chave dela; só as que o jogador já ajustou."""
        return self.get_by_user_id(user_id).get(STRATEGY_PARAMS_KEY, {})

    def set_strategy_params(
        self, user_id: int, key: str, params: dict[str, StrategyParamValue]
    ) -> None:
        """Os parâmetros enviados entram sobre os salvos: o que o formulário daquela conta ou partida não mostra continua como o jogador deixou."""
        saved = self.get_strategy_params(user_id)
        merged = {**saved.get(key, {}), **params}
        self._set_key(user_id, STRATEGY_PARAMS_KEY, {**saved, key: merged})

    def get_preparation_choice(self, user_id: int) -> PreparationKind:
        """A última escolha da preparação; quem entrou no partido de outro volta sem partido."""
        raw = self.get_by_user_id(user_id).get(PREPARATION_CHOICE_KEY)
        return (
            PreparationKind.FOUND
            if raw == PreparationKind.FOUND.value
            else PreparationKind.NONE
        )

    def set_preparation_choice(self, user_id: int, kind: PreparationKind) -> None:
        self._set_key(user_id, PREPARATION_CHOICE_KEY, kind.value)

    def _set_key(self, user_id: int, key: str, value: object) -> None:
        settings = self.get_by_user_id(user_id)
        self.update_by_user_id(user_id, {**settings, key: value})
