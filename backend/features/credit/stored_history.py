from __future__ import annotations

from bisect import bisect_left
from collections.abc import Callable
from datetime import date
from decimal import ROUND_HALF_UP, Context, Decimal, localcontext

from backend.core.decorators.transactional_method import on_rollback
from backend.core.dto.patrimonial_history import PatrimonialHistoryDTO
from backend.core.dto.snapshot import SCALE, SnapshotDTO
from backend.core.models.models import SNAPSHOT_EQUITY_COLUMNS

# As somas do patrimônio são exatas: a precisão cobre qualquer valor da coluna
_EXACT = Context(prec=60)


def _stored(value: Decimal) -> Decimal:
    """O valor na escala da coluna, arredondado como o banco arredonda ao gravar."""
    return value.quantize(SCALE, rounding=ROUND_HALF_UP)


def stored_point(snapshot: SnapshotDTO) -> PatrimonialHistoryDTO:
    """
    A linha do snapshot como o banco a devolve: cada parcela na escala da coluna e o
    patrimônio e o total de ações somados dessas parcelas, as duas colunas que o
    banco calcula.
    """
    by_class = {
        asset_class: _stored(snapshot.equity_by_class.get(asset_class, Decimal(0)))
        for asset_class in SNAPSHOT_EQUITY_COLUMNS
    }
    short_value = _stored(snapshot.short_value)
    collateral_cash = _stored(snapshot.collateral_cash)
    margin_loan = _stored(snapshot.margin_loan)
    derivative_value = _stored(snapshot.derivative_value)
    derivative_guarantee = _stored(snapshot.derivative_guarantee)
    cash = _stored(snapshot.total_cash)
    fixed = _stored(snapshot.total_fixed)
    locked = _stored(snapshot.total_locked)
    debt = _stored(snapshot.total_debt)
    with localcontext(_EXACT):
        equity = sum(by_class.values(), Decimal(0))
        equity += short_value + collateral_cash - margin_loan
        equity += derivative_value + derivative_guarantee
        networth = cash + equity + fixed + locked - debt
    return PatrimonialHistoryDTO(
        snapshot_date=snapshot.snapshot_date,
        total_networth=networth,
        total_equity=equity,
        total_fixed=fixed,
        total_cash=cash,
        total_contribution=_stored(snapshot.total_contribution),
        total_debt=debt,
        margin_loan=margin_loan,
        short_value=short_value,
        derivative_value=derivative_value,
        derivative_guarantee=derivative_guarantee,
        total_locked=locked,
        equity_by_class={c: v for c, v in by_class.items() if v > 0},
    )


class StoredHistory:
    """
    O histórico patrimonial gravado de cada jogador da partida, em memória.

    O banco é lido uma vez por jogador, na primeira consulta (a retomada de uma
    partida salva); dali em diante a memória recebe cada snapshot no instante em que
    ele é gravado, e a leitura enxerga o mesmo que o banco enxergaria: os snapshots
    já gravados, de cada dia na ordem das datas, e o do mesmo dia gravado de novo
    vale no lugar do anterior. Se a unidade de trabalho que gravou for desfeita, a
    memória esquece tudo e a consulta seguinte relê do banco.
    """

    def __init__(self, load: Callable[[int], list[PatrimonialHistoryDTO]]):
        self._load = load
        self._players: dict[int, list[PatrimonialHistoryDTO]] = {}

    def load(self, player_ids: list[int]) -> None:
        """Lê já os jogadores: quem grava só no fim (o backtest) tem na memória todos os snapshots da partida."""
        for player_id in player_ids:
            if player_id not in self._players:
                self._players[player_id] = self._load(player_id)

    def read(
        self, player_id: int, before: date | None, last: int | None
    ) -> list[PatrimonialHistoryDTO]:
        """Os snapshots em ordem de data; com `last`, só os `last` mais recentes antes de `before`."""
        if player_id not in self._players:
            self._players[player_id] = self._load(player_id)
        points = self._players[player_id]
        if before is not None:
            points = points[: bisect_left(points, before, key=_day)]
        return list(points if last is None else points[max(len(points) - last, 0) :])

    def record(self, snapshots: list[SnapshotDTO]) -> None:
        """Entra na memória o que acabou de ser gravado, de quem já tem o histórico lido."""
        for snapshot in snapshots:
            points = self._players.get(snapshot.player_id)
            if points is None:
                continue
            point = stored_point(snapshot)
            at = bisect_left(points, point.snapshot_date, key=_day)
            if at < len(points) and points[at].snapshot_date == point.snapshot_date:
                points[at] = point
            else:
                points.insert(at, point)
        on_rollback(self.forget)

    def forget(self) -> None:
        self._players.clear()


def _day(point: PatrimonialHistoryDTO) -> date:
    return point.snapshot_date
