import logging
import tomllib

import tomli_w
from pydantic import BaseModel, field_validator

from backend.config.paths import app_files_dir
from backend.features.tunnel.network_utils.network_types import NetworkType
from backend.features.tunnel.providers import AVAILABLE_PROVIDERS

logger = logging.getLogger(__name__)

CONFIG_PATH = app_files_dir() / "config.toml"


class SimulationConfig(BaseModel):
    start_date: str = "2000-01-01"
    end_date: str = "2026-01-01"
    starting_cash: float = 10000.00
    monthly_contribution: float = 0.0
    price_impact_enabled: bool = False
    price_impact_k: float = 0.02
    price_impact_decay_days: int = 20
    victory_criterion: str = "SCORE"
    # Meta padrão da corrida à meta, em múltiplos do saldo inicial
    goal_multiple: int = 10
    # Vida e profissão
    monthly_salary: float = 8000.0
    monthly_expense: float = 5000.0
    unexpected_per_year: int = 3
    withdrawal_rate: float = 0.04
    # Juro do cheque especial ao mês: a SELIC da partida, em taxa mensal, mais este spread.
    # Na SELIC média de 2000 a 2026 (12,36% ao ano, 0,976% ao mês) o juro fecha em 8% ao mês.
    overdraft_monthly_spread: float = 0.0702


class HostConfig(BaseModel):
    nickname: str = "host"


class ServerConfig(BaseModel):
    port: int = 8000
    provider: str = "lan"
    preferred_vpn: NetworkType | None = None

    @field_validator("provider")
    @classmethod
    def validate_provider(cls, v: str) -> str:
        if v not in AVAILABLE_PROVIDERS:
            available = ", ".join(AVAILABLE_PROVIDERS.keys())
            raise ValueError(
                f"Provider '{v}' não é válido. Providers disponíveis: {available}"
            )
        return v


class LoggingConfig(BaseModel):
    logs_path: str = "logs"


class DebugConfig(BaseModel):
    enabled: bool = False
    sql: bool = False


class TomlSettings(BaseModel):
    simulation: SimulationConfig = SimulationConfig()
    host: HostConfig = HostConfig()
    server: ServerConfig = ServerConfig()
    logging: LoggingConfig = LoggingConfig()
    debug: DebugConfig = DebugConfig()


def load_toml_settings() -> TomlSettings:
    if not CONFIG_PATH.exists():
        # O TOML não tem nulo: o campo sem valor fica fora do arquivo
        defaults = TomlSettings().model_dump(mode="json", exclude_none=True)

        with CONFIG_PATH.open("wb") as f:
            tomli_w.dump(defaults, f)

        logger.info("config.toml criado com defaults")

        return TomlSettings()

    with CONFIG_PATH.open("rb") as f:
        data = tomllib.load(f)

    return TomlSettings(**data)
