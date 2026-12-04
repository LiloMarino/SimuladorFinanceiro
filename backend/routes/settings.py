from pathlib import Path
from typing import Any, Literal

from fastapi import APIRouter, Request
from pydantic import BaseModel, ConfigDict

from backend import config
from backend.config.paths import app_files_dir
from backend.core import repository
from backend.core.dto.leverage import ShareLendingDTO
from backend.core.dto.preparation import (
    FundIdentityDTO,
    PartyContributionDTO,
    PartyIdentityDTO,
)
from backend.core.dto.strategy import StrategyParamValue
from backend.core.dto.technical_indicators import IndicatorSettingsDTO
from backend.core.dto.treasury import TreasuryCoverDTO
from backend.core.enum import (
    NewsLevel,
    NewsPosition,
    NewsSection,
    NewsType,
    ToastType,
)
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    ForbiddenError,
    UnprocessableEntityError,
)
from backend.core.repository.settings import PROFILE_KEYS
from backend.core.runtime.settings_manager import SettingsManager
from backend.core.runtime.user_manager import UserManager
from backend.core.utils.file_manager import open_in_file_manager
from backend.features.government import voters
from backend.features.notifications import registry
from backend.features.strategy import catalog
from backend.features.strategy.registry import get_strategy
from backend.routes.dependencies import ClientID, HostVerified

settings_router = APIRouter(prefix="/api/settings", tags=["Settings"])


class NotificationSettings(BaseModel):
    """Onde o jornal aparece, o nível de cada tipo de manchete e quais avisos sobem."""

    news_position: NewsPosition = registry.DEFAULT_POSITION
    news: dict[NewsType, NewsLevel] = {}
    # Os tipos com filtro que só mostram manchetes de ativos da carteira
    news_held_only: dict[NewsType, bool] = {}
    toasts: dict[ToastType, bool] = {}


class CompleteNotificationSettings(NotificationSettings):
    # A resposta traz todos os tipos do registro, com o padrão onde o jogador não escolheu
    model_config = ConfigDict(json_schema_serialization_defaults_required=True)


class SettingsRequest(BaseModel):
    notifications: NotificationSettings = NotificationSettings()
    # O que o jogador liga no gráfico das ações; quem gravou antes dele nasce com o padrão
    indicators: IndicatorSettingsDTO = IndicatorSettingsDTO()

    model_config = ConfigDict(extra="allow")


class SettingsResponse(BaseModel):
    """As preferências do usuário mais o modo debug do servidor, só leitura."""

    notifications: CompleteNotificationSettings
    indicators: IndicatorSettingsDTO
    debug: bool

    # A resposta sempre traz todas as preferências: o schema de saída as marca como obrigatórias
    model_config = ConfigDict(
        extra="allow", json_schema_serialization_defaults_required=True
    )


DEFAULT_SETTINGS = SettingsRequest()


def _with_debug(settings: dict[str, Any]) -> SettingsResponse:
    """Sobrepõe o `debug` do config.toml, mesmo que o banco tenha um valor antigo, e completa as notificações pelo registro."""
    chosen = SettingsRequest.model_validate(settings).notifications
    complete = CompleteNotificationSettings(
        news_position=chosen.news_position,
        news=registry.news_levels(chosen.news),
        news_held_only=registry.news_held_only(chosen.news_held_only),
        toasts=registry.toasts_on(chosen.toasts),
    )
    return SettingsResponse.model_validate(
        {**settings, "notifications": complete, "debug": config.toml.debug.enabled}
    )


@settings_router.get(
    "",
    response_model=SettingsResponse,
    summary="Obter configurações do usuário",
    description=(
        "Retorna as configurações pessoais do usuário (notificações de ordens, etc.) "
        "e se o servidor está em modo debug, definido no boot (`--debug` ou config.toml)."
    ),
)
def get_settings(client_id: ClientID):
    """
    Retorna as configurações do usuário.
    """
    settings = repository.settings.get_by_user_id(UserManager.get_user_id(client_id))
    return _with_debug(
        {
            **DEFAULT_SETTINGS.model_dump(mode="json"),
            **settings,
        }
    )


@settings_router.put(
    "",
    response_model=SettingsResponse,
    summary="Atualizar configurações do usuário",
    description="Atualiza as configurações pessoais do usuário.",
)
def update_settings(client_id: ClientID, data: SettingsRequest):
    """
    Atualiza as configurações do usuário.
    """
    user_id = UserManager.get_user_id(client_id)

    # O debug é do servidor: o cliente não o grava (`extra="allow"` deixaria passar);
    # as chaves do perfil têm rotas próprias e atravessam a gravação das preferências
    kept = {
        key: value
        for key, value in repository.settings.get_by_user_id(user_id).items()
        if key in PROFILE_KEYS
    }
    repository.settings.update_by_user_id(
        user_id, {**data.model_dump(mode="json", exclude={"debug"}), **kept}
    )
    settings = repository.settings.get_by_user_id(user_id)

    return _with_debug(settings)


@settings_router.get(
    "/party",
    response_model=PartyIdentityDTO | None,
    summary="Obter o Meu partido",
    description="A identidade do partido que o jogador funda nas partidas (nome, sigla, cor e 3 bandeiras); nulo enquanto não salvou um.",
)
def get_my_party(client_id: ClientID):
    return repository.settings.get_my_party(UserManager.get_user_id(client_id))


@settings_router.put(
    "/party",
    response_model=PartyIdentityDTO,
    summary="Salvar o Meu partido",
    description="Grava a identidade do partido do jogador no perfil. As bandeiras seguem a regra de fundar um partido: 3 diferentes, sem Mercado livre com Justiça social.",
)
def put_my_party(client_id: ClientID, data: PartyIdentityDTO):
    if not voters.is_valid_flags(data.flags):
        raise UnprocessableEntityError(
            "Escolha 3 bandeiras diferentes; Mercado livre e Justiça social não "
            "andam juntas."
        )
    repository.settings.set_my_party(UserManager.get_user_id(client_id), data)
    return data


@settings_router.get(
    "/fund",
    response_model=FundIdentityDTO | None,
    summary="Obter a Minha gestora",
    description="O nome e a sigla da gestora que o jogador funda nas partidas com a expansão Gestoras; nulo enquanto não salvou uma.",
)
def get_my_fund(client_id: ClientID):
    return repository.settings.get_my_fund(UserManager.get_user_id(client_id))


@settings_router.put(
    "/fund",
    response_model=FundIdentityDTO,
    summary="Salvar a Minha gestora",
    description="Grava o nome (3 a 40 letras) e a sigla (4 letras e 11, como ABCD11) da gestora do jogador no perfil. Valem a partir da próxima sala; na partida, nome e sigla não mudam depois de fundada.",
)
def put_my_fund(client_id: ClientID, data: FundIdentityDTO):
    repository.settings.set_my_fund(UserManager.get_user_id(client_id), data)
    return data


@settings_router.get(
    "/party/contribution",
    response_model=PartyContributionDTO,
    summary="Obter a contribuição salva",
    description="A contribuição mensal que o jogador leva a cada partido em que funda ou entra; zero enquanto não salvou uma.",
)
def get_party_contribution(client_id: ClientID):
    amount = repository.settings.get_party_contribution(
        UserManager.get_user_id(client_id)
    )
    return PartyContributionDTO(amount=amount)


@settings_router.put(
    "/party/contribution",
    response_model=PartyContributionDTO,
    summary="Salvar a contribuição",
    description="Grava no perfil a contribuição mensal ao partido. Mudar a contribuição dentro da partida também grava aqui.",
)
def put_party_contribution(client_id: ClientID, data: PartyContributionDTO):
    repository.settings.set_party_contribution(
        UserManager.get_user_id(client_id), data.amount
    )
    return data


@settings_router.get(
    "/treasury-cover",
    response_model=TreasuryCoverDTO,
    summary="Obter a opção de cobertura com o Tesouro",
    description="Se o resgate automático também vende Prefixado e IPCA+ (a mercado) para cobrir despesas; desligada até o jogador ligar. Os títulos sem perda (liquidez diária e Tesouro Selic) são sempre vendidos.",
)
def get_treasury_cover(client_id: ClientID):
    enabled = repository.settings.get_cover_with_treasury(
        UserManager.get_user_id(client_id)
    )
    return TreasuryCoverDTO(enabled=enabled)


@settings_router.put(
    "/treasury-cover",
    response_model=TreasuryCoverDTO,
    summary="Salvar a opção de cobertura com o Tesouro",
    description="Liga ou desliga a venda de Prefixado e IPCA+ na cobertura automática de despesas.",
)
def put_treasury_cover(client_id: ClientID, data: TreasuryCoverDTO):
    repository.settings.set_cover_with_treasury(
        UserManager.get_user_id(client_id), data.enabled
    )
    return data


@settings_router.get(
    "/share-lending",
    response_model=ShareLendingDTO,
    summary="Obter a chave de empréstimo das ações",
    description="Se as ações do jogador ficam disponíveis para aluguel a quem vende a descoberto, rendendo o ganho de empréstimo da sala; desligada até o jogador ligar.",
)
def get_share_lending(client_id: ClientID):
    enabled = repository.settings.get_lend_shares(UserManager.get_user_id(client_id))
    return ShareLendingDTO(enabled=enabled)


@settings_router.put(
    "/share-lending",
    response_model=ShareLendingDTO,
    summary="Salvar a chave de empréstimo das ações",
    description="Liga ou desliga o empréstimo das ações do jogador a quem vende a descoberto.",
)
def put_share_lending(client_id: ClientID, data: ShareLendingDTO):
    repository.settings.set_lend_shares(
        UserManager.get_user_id(client_id), data.enabled
    )
    return data


@settings_router.get(
    "/strategy-params",
    response_model=dict[str, dict[str, StrategyParamValue]],
    summary="Obter os parâmetros salvos das estratégias",
    description="Os últimos parâmetros de cada estratégia, pela chave dela; só as que o jogador já ajustou. O formulário do automático nasce com eles.",
)
def get_strategy_params(client_id: ClientID):
    return repository.settings.get_strategy_params(UserManager.get_user_id(client_id))


@settings_router.put(
    "/strategy-params/{key}",
    response_model=dict[str, StrategyParamValue],
    summary="Salvar os parâmetros de uma estratégia",
    description="Grava no perfil os parâmetros de uma estratégia, validados pela faixa de cada um e contra as ações cadastradas. Ligar o automático na partida também grava aqui.",
)
def put_strategy_params(
    client_id: ClientID, key: str, params: dict[str, StrategyParamValue]
):
    cls = get_strategy(key)
    known = catalog.known_tickers()
    resolved = catalog.with_defaults(
        cls, params, SettingsManager.get().start_date, None, known
    )
    errors = cls.validate(resolved, known)
    if errors:
        raise UnprocessableEntityError(" ".join(errors.values()))
    repository.settings.set_strategy_params(
        UserManager.get_user_id(client_id), key, params
    )
    return params


class NewsSectionInfo(BaseModel):
    section: NewsSection
    label: str
    note: str | None


class NewsTypeInfo(BaseModel):
    type: NewsType
    section: NewsSection
    label: str
    description: str
    default_level: NewsLevel
    fixed: bool
    portfolio_filter: bool


class ToastTypeInfo(BaseModel):
    type: ToastType
    label: str
    description: str
    default_on: bool


class NotificationCatalogResponse(BaseModel):
    """O registro dos tipos de notificação; as listas vêm na ordem da importância."""

    sections: list[NewsSectionInfo]
    news: list[NewsTypeInfo]
    toasts: list[ToastTypeInfo]
    default_position: NewsPosition


@settings_router.get(
    "/notification-types",
    response_model=NotificationCatalogResponse,
    summary="Tipos de notificação",
    description=(
        "As seções do jornal, os tipos de manchete e os avisos do jogador, com o texto "
        "da configuração e o padrão de cada um."
    ),
)
def get_notification_types():
    return NotificationCatalogResponse(
        sections=[
            NewsSectionInfo(section=s.section, label=s.label, note=s.note)
            for s in registry.SECTIONS
        ],
        news=[
            NewsTypeInfo(
                type=n.type,
                section=n.section,
                label=n.label,
                description=n.description,
                default_level=n.default_level,
                fixed=n.fixed,
                portfolio_filter=n.portfolio_filter,
            )
            for n in registry.NEWS
        ],
        toasts=[
            ToastTypeInfo(
                type=t.type,
                label=t.label,
                description=t.description,
                default_on=t.default_on,
            )
            for t in registry.TOASTS
        ],
        default_position=registry.DEFAULT_POSITION,
    )


LOCAL_HOSTS = {"127.0.0.1", "::1"}


class AppFoldersResponse(BaseModel):
    config: str
    logs: str


def _app_folders() -> dict[Literal["config", "logs"], Path]:
    """A pasta do config.toml e do .env, e a dos logs, sempre em caminho absoluto."""
    return {
        "config": app_files_dir().resolve(),
        "logs": (app_files_dir() / config.toml.logging.logs_path).resolve(),
    }


@settings_router.get(
    "/folders",
    response_model=AppFoldersResponse,
    summary="Caminho das pastas do app",
    description="Onde ficam o config.toml e os logs no computador do host.",
)
def get_app_folders(_: HostVerified):
    return AppFoldersResponse.model_validate(
        {name: str(path) for name, path in _app_folders().items()}
    )


@settings_router.post(
    "/open-folder",
    status_code=204,
    summary="Abrir uma pasta do app no computador do host",
    description=(
        "Abre a pasta de configurações (`target=config`) ou de logs (`target=logs`) no "
        "gerenciador de arquivos. Só atende o próprio computador do host; sem interface "
        "gráfica responde 409 com o caminho."
    ),
)
def open_app_folder(
    _: HostVerified, request: Request, target: Literal["config", "logs"] = "config"
):
    # A janela abre na máquina do servidor: só quem está nela pode pedir
    if request.client is None or request.client.host not in LOCAL_HOSTS:
        raise ForbiddenError("A pasta só abre no computador do host.")

    folder = _app_folders()[target]
    if not open_in_file_manager(folder):
        raise ConflictError(f"Este computador não abriu a pasta. O caminho é {folder}")
