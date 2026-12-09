import random
import uuid
from abc import ABC, abstractmethod
from collections.abc import Callable
from datetime import date, timedelta
from decimal import Decimal

from backend.core.dto.fixed_income_asset import FixedIncomeAssetDTO
from backend.core.enum import IndicatorSeries, RateIndexType
from backend.core.indicators import annual_index_rate


def offer_uuid(rng: random.Random) -> uuid.UUID:
    """O id de uma oferta sai do gerador do mês, então a mesma semente dá os mesmos ids."""
    return uuid.UUID(int=rng.getrandbits(128), version=4)


class AbstractFixedIncomeFactory(ABC):
    """
    Factory abstrato para criação de ativos de renda fixa.

    Responsável por:
    - Definir interface para factories concretos (CDB, LCA, LCI)
    - Fornecer métodos utilitários para geração de taxas aleatórias
    - Calcular datas de vencimento dentro de ranges configurados
    - Gerar taxas CDI, IPCA spread e prefixadas baseadas em indicadores econômicos
    """

    @property
    def valid_indexes(self) -> list[RateIndexType]:
        return list(self._strategies.keys())

    def create_asset(
        self, rate_index: RateIndexType, current_date: date, rng: random.Random
    ) -> FixedIncomeAssetDTO:
        try:
            return self._strategies[rate_index](current_date, rng)
        except KeyError as e:
            raise ValueError(
                f"Indexador {rate_index} não suportado por {self.__class__.__name__}"
            ) from e

    @property
    @abstractmethod
    def _strategies(
        self,
    ) -> dict[RateIndexType, Callable[[date, random.Random], FixedIncomeAssetDTO]]:
        """Mapeia indexadores para funções de criação de ativos."""
        pass

    def _generate_maturity(
        self, current_date: date, min_years: int, max_years: int, rng: random.Random
    ) -> date:
        """Gera uma data de vencimento aleatória entre N e M anos."""
        delta_years = rng.randint(min_years, max_years)
        days_extra = rng.randint(0, 365)
        return current_date + timedelta(days=delta_years * 365 + days_extra)

    # =========================================================
    # ======== GERADOR BASE (baixo nível)
    # =========================================================
    def _random_rate(
        self,
        base_value: float | Decimal,
        delta: float,
        rng: random.Random,
        multiplier: float = 1.0,
        step: float | None = None,
        precision: int = 4,
    ) -> Decimal:
        """
        Gera uma taxa aleatória em torno de base ± delta.

        - step: se informado, força múltiplos (ex: 0.05)
        - precision: casas decimais finais (no máximo as 6 do NUMERIC do banco,
          para a taxa em memória ser a mesma que volta do banco na retomada)
        """
        base = float(base_value)
        raw = rng.uniform(base - delta, base + delta)
        rate = raw * multiplier

        if step is not None:
            rate = round(rate / step) * step

        return Decimal(str(round(rate, precision)))

    # =========================================================
    # ======== GERADORES POR INDEXADOR (alto nível)
    # =========================================================
    def _generate_cdi_rate(
        self,
        rng: random.Random,
        multiplier: float = 1.0,
    ) -> Decimal:
        upper_bound = 1.2
        lower_bound = 1.0
        base_value = (upper_bound + lower_bound) / 2

        return self._random_rate(
            base_value=base_value,
            delta=base_value - lower_bound,
            rng=rng,
            multiplier=multiplier,
            step=0.005,
        )

    def _generate_ipca_spread(
        self,
        current_date: date,
        spread_index: Callable[[date], Decimal],
        rng: random.Random,
        multiplier: float = 1.0,
    ) -> Decimal:
        """
        Retorna spread real (ex: 0.045 = IPCA + 4.5%)
        """
        spread_base = spread_index(current_date) - annual_index_rate(
            IndicatorSeries.IPCA, current_date
        )
        return self._random_rate(spread_base, 0.01, rng, multiplier)

    def _generate_prefixado_rate(
        self,
        current_date: date,
        base_index: Callable[[date], Decimal],
        rng: random.Random,
        multiplier: float = 1.0,
    ) -> Decimal:
        """
        Retorna taxa anual do prefixado (ex: 0.15 = 15% ao ano)
        """
        base_rate = base_index(current_date)

        return self._random_rate(base_rate, 0.01, rng, multiplier, step=0.0005)
