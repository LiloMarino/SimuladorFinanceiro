"""As migrations chegam exatamente no schema dos models, o `migrate` guarda só os
backups mais recentes e recomeça o banco que a linha de revisões não cobre."""

from __future__ import annotations

import json
import uuid
from collections.abc import Iterator
from datetime import date
from decimal import Decimal

import pytest
from alembic import command
from sqlalchemy import Connection, create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.pool import NullPool

from backend.core.migration import (
    alembic_config,
    backups_to_drop,
    current_revision,
    drop_databases,
    ensure_database,
    head_revision,
    schema_diff,
)
from backend.core.migration import (
    migrate as migrate_database,
)


def test_schema_matches_models(migrated_template: URL) -> None:
    """O banco modelo da sessão subiu até o head, e o `schema_diff` não acha diferença."""
    # Sem pool: o modelo só aceita ser copiado sem nenhuma conexão aberta nele.
    engine = create_engine(migrated_template, poolclass=NullPool)
    try:
        assert schema_diff(engine) == []
        assert current_revision(engine) == head_revision()
    finally:
        engine.dispose()


def test_only_the_latest_backups_are_kept() -> None:
    backups = [
        "db_bkp_20261003_101500",
        "db_bkp_20261001_090000",
        "db_bkp_20261009_120000",
        "db_bkp_20261005_080000",
    ]

    assert backups_to_drop(backups, keep=3) == ["db_bkp_20261001_090000"]
    assert backups_to_drop(backups[:2], keep=3) == []


@pytest.fixture
def scratch_url(pg_server: URL) -> Iterator[URL]:
    """Banco novo e vazio, apagado com os backups que o teste gerar."""
    url = pg_server.set(database=f"simfin_mig_{uuid.uuid4().hex[:8]}")
    ensure_database(url)
    try:
        yield url
    finally:
        drop_databases(url, [str(url.database), *_backups_of(url)])


def _backups_of(url: URL) -> list[str]:
    admin = create_engine(
        url.set(database="postgres"), isolation_level="AUTOCOMMIT", poolclass=NullPool
    )
    try:
        with admin.connect() as connection:
            return list(
                connection.execute(
                    text(
                        "SELECT datname FROM pg_database WHERE starts_with(datname, :prefix)"
                    ),
                    {"prefix": f"{url.database}_bkp_"},
                ).scalars()
            )
    finally:
        admin.dispose()


def _scalar(url: URL, sql: str) -> object:
    engine = create_engine(url, poolclass=NullPool)
    try:
        with engine.connect() as connection:
            return connection.execute(text(sql)).scalar()
    finally:
        engine.dispose()


def test_empty_database_comes_up_with_the_built_in_presets(scratch_url: URL) -> None:
    migrate_database(scratch_url.render_as_string(hide_password=False))

    names = _scalar(
        scratch_url,
        "SELECT string_agg(name, ',' ORDER BY id) FROM preset WHERE built_in",
    )
    assert names == "Iniciante,Clássico,Realista"
    assert _scalar(scratch_url, "SELECT version_num FROM alembic_version") == (
        head_revision()
    )


def test_database_in_an_unknown_revision_goes_to_backup_and_restarts_empty(
    scratch_url: URL,
) -> None:
    engine = create_engine(scratch_url, poolclass=NullPool)
    with engine.begin() as connection:
        connection.execute(text("CREATE TABLE old_game (id int)"))
        connection.execute(text("INSERT INTO old_game VALUES (7)"))
        connection.execute(
            text("CREATE TABLE alembic_version (version_num varchar(32) NOT NULL)")
        )
        connection.execute(text("INSERT INTO alembic_version VALUES ('ffffffffffff')"))
    engine.dispose()

    migrate_database(scratch_url.render_as_string(hide_password=False))

    assert _scalar(scratch_url, "SELECT to_regclass('old_game')") is None
    assert _scalar(scratch_url, "SELECT version_num FROM alembic_version") == (
        head_revision()
    )
    (backup,) = _backups_of(scratch_url)
    assert _scalar(scratch_url.set(database=backup), "SELECT id FROM old_game") == 7


def test_database_without_revision_and_unlike_the_models_restarts_empty(
    scratch_url: URL,
) -> None:
    engine = create_engine(scratch_url, poolclass=NullPool)
    with engine.begin() as connection:
        connection.execute(text("CREATE TABLE old_game (id int)"))
    engine.dispose()

    migrate_database(scratch_url.render_as_string(hide_password=False))

    assert _scalar(scratch_url, "SELECT to_regclass('old_game')") is None
    assert len(_backups_of(scratch_url)) == 1
    assert _scalar(scratch_url, "SELECT count(*) FROM preset") == 3


# A última revisão antes de a carteira nascer
BEFORE_PORTFOLIOS = "a6d3c8f14e27"

# Ana e Bia jogam a partida 1; só a Ana joga a 2; o Caio tem evento na 1 sem estar
# entre os jogadores
PLAYERS = ((1, 1), (1, 2), (2, 1))
OWNERS = (*PLAYERS, (1, 3))
NOW = "2026-01-01T00:00:00+00"
# Tabela, coluna que guarda um valor múltiplo do id do jogador e o fator
VALUES_BY_OWNER = (
    ("event_cashflow", "amount", 1000),
    ("event_equity", "quantity", 1),
    ("event_fixed_income", "amount", 100),
    ("event_credit", "amount", 500),
    ("snapshots", "total_cash", 1000),
)


def _seed_saved_match(connection: Connection) -> None:
    """Uma partida no schema anterior à carteira, com eventos dos 4 tipos e snapshots."""
    for nickname in ("ana", "bia", "caio"):
        connection.execute(
            text(
                "INSERT INTO users (client_id, nickname, created_at) "
                "VALUES (gen_random_uuid(), :nickname, :now)"
            ),
            {"nickname": nickname, "now": NOW},
        )
    for name, rules in (
        ("Partida 1", '{"starting_cash": "10000"}'),
        ("Partida 2", '{"starting_cash": "25000.5"}'),
    ):
        connection.execute(
            text(
                "INSERT INTO simulations (name, random_seed, rules, created_at, "
                "last_simulated_at) VALUES (:name, 7, CAST(:rules AS jsonb), :now, :now)"
            ),
            {"name": name, "rules": rules, "now": NOW},
        )
    for simulation_id, user_id in PLAYERS:
        connection.execute(
            text(
                "INSERT INTO simulation_players (simulation_id, user_id, color) "
                "VALUES (:simulation_id, :user_id, :color)"
            ),
            {
                "simulation_id": simulation_id,
                "user_id": user_id,
                "color": f"color{simulation_id}{user_id}",
            },
        )
    connection.execute(
        text(
            "INSERT INTO stock (ticker, name, asset_class) "
            "VALUES ('AAA3', 'Empresa A', 'STOCK')"
        )
    )
    connection.execute(
        text(
            "INSERT INTO fixed_income_asset (simulation_id, asset_uuid, name, issuer, "
            "investment_type, rate_type, maturity_date, interest_rate) VALUES "
            "(1, gen_random_uuid(), 'CDB', 'Banco', 'CDB', 'CDI', '2030-01-01', 1)"
        )
    )
    for simulation_id, user_id in OWNERS:
        owner = {"simulation_id": simulation_id, "user_id": user_id, "now": NOW}
        connection.execute(
            text(
                "INSERT INTO event_cashflow (simulation_id, user_id, event_type, "
                "amount, event_date, created_at) VALUES (:simulation_id, :user_id, "
                "'CAPITAL_INCOME', 1000 * :user_id, '2000-01-03', :now)"
            ),
            owner,
        )
        for day in ("2000-01-03", "2000-01-04"):
            connection.execute(
                text(
                    "INSERT INTO snapshots (simulation_id, user_id, snapshot_date, "
                    "total_equity, total_fixed, total_cash, total_contribution, "
                    "total_debt, total_networth, equity_by_class, created_at) VALUES "
                    "(:simulation_id, :user_id, :day, 0, 0, 1000 * :user_id, 0, 0, 0, "
                    "'{}', :now)"
                ),
                {**owner, "day": day},
            )
        if (simulation_id, user_id) not in PLAYERS or simulation_id == 2:
            continue
        connection.execute(
            text(
                "INSERT INTO event_equity (simulation_id, user_id, stock_id, event_type, "
                "quantity, price, event_date, created_at) VALUES (:simulation_id, "
                ":user_id, 1, 'BUY', :user_id, 5, '2000-01-04', :now)"
            ),
            owner,
        )
        connection.execute(
            text(
                "INSERT INTO event_fixed_income (simulation_id, user_id, asset_id, "
                "event_type, amount, tax_withheld, event_date, created_at) VALUES "
                "(:simulation_id, :user_id, 1, 'BUY', 100 * :user_id, 0, "
                "'2000-01-04', :now)"
            ),
            owner,
        )
        connection.execute(
            text(
                "INSERT INTO event_credit (simulation_id, user_id, loan_id, event_type, "
                "amount, event_date, created_at) VALUES (:simulation_id, :user_id, "
                "gen_random_uuid(), 'CONTRACT', 500 * :user_id, '2000-01-05', :now)"
            ),
            owner,
        )


def _row_counts(connection: Connection) -> dict[str, int]:
    return {
        table: connection.execute(text(f"SELECT count(*) FROM {table}")).scalar_one()  # noqa: S608
        for table, _, _ in VALUES_BY_OWNER
    }


def test_saved_match_gets_one_portfolio_per_player(scratch_url: URL) -> None:
    """
    A partida salva no schema anterior chega ao head com uma carteira por jogador, e
    cada evento e cada snapshot aponta para a carteira do `(partida, jogador)` dele.
    """
    url = scratch_url.render_as_string(hide_password=False)
    command.upgrade(alembic_config(url), BEFORE_PORTFOLIOS)
    engine = create_engine(scratch_url, poolclass=NullPool)
    with engine.begin() as connection:
        _seed_saved_match(connection)
        counts = _row_counts(connection)
    engine.dispose()

    migrate_database(url)

    engine = create_engine(scratch_url, poolclass=NullPool)
    with engine.connect() as connection:
        portfolios = [
            (simulation_id, user_id)
            for simulation_id, user_id in connection.execute(
                text("SELECT simulation_id, user_id FROM portfolios")
            )
        ]
        assert sorted(portfolios) == sorted(OWNERS)
        # O capital inicial de cada carteira é o `starting_cash` da partida em que ela abriu
        cash = {
            simulation_id: starting_cash
            for simulation_id, starting_cash in connection.execute(
                text("SELECT DISTINCT simulation_id, starting_cash FROM portfolios")
            )
        }
        assert cash == {1: 10000, 2: Decimal("25000.5")}
        assert _row_counts(connection) == counts
        for table, column, factor in VALUES_BY_OWNER:
            # A carteira é da mesma partida e do jogador de quem o valor da linha era
            misplaced = connection.execute(
                text(
                    f"SELECT count(*) FROM {table} AS t JOIN portfolios AS p "  # noqa: S608
                    "ON p.id = t.portfolio_id WHERE p.simulation_id <> t.simulation_id "
                    f"OR t.{column} <> p.user_id * {factor}"
                )
            ).scalar_one()
            assert misplaced == 0
        assert schema_diff(engine) == []
    engine.dispose()

    command.downgrade(alembic_config(url), BEFORE_PORTFOLIOS)

    engine = create_engine(scratch_url, poolclass=NullPool)
    with engine.connect() as connection:
        assert (
            connection.execute(text("SELECT to_regclass('portfolios')")).scalar()
            is None
        )
        assert _row_counts(connection) == counts
        for table, column, factor in VALUES_BY_OWNER:
            wrong_owner = connection.execute(
                text(
                    f"SELECT count(*) FROM {table} "  # noqa: S608
                    f"WHERE {column} <> user_id * {factor}"
                )
            ).scalar_one()
            assert wrong_owner == 0
    engine.dispose()


BEFORE_PROFESSION_MECHANICS = "e2a9c4b7d531"


def test_saved_match_gets_the_profession_state_and_the_first_period_per_player(
    scratch_url: URL,
) -> None:
    """
    A partida salva antes das mecânicas chega ao head com o estado vazio e um período
    por jogador, que começa no início da partida e traz a profissão da coluna (CLT
    quando ela é nula).
    """
    url = scratch_url.render_as_string(hide_password=False)
    command.upgrade(alembic_config(url), BEFORE_PROFESSION_MECHANICS)
    engine = create_engine(scratch_url, poolclass=NullPool)
    with engine.begin() as connection:
        for nickname in ("ana", "bia"):
            connection.execute(
                text(
                    "INSERT INTO users (client_id, nickname, created_at) "
                    "VALUES (gen_random_uuid(), :nickname, :now)"
                ),
                {"nickname": nickname, "now": NOW},
            )
        connection.execute(
            text(
                "INSERT INTO simulations (name, random_seed, rules, created_at, "
                "last_simulated_at) VALUES ('Partida', 7, "
                'CAST(\'{"start_date": "2004-03-29"}\' AS jsonb), :now, :now)'
            ),
            {"now": NOW},
        )
        for user_id, profession in ((1, "RETIREE"), (2, None)):
            connection.execute(
                text(
                    "INSERT INTO simulation_players (simulation_id, user_id, color, "
                    "profession) VALUES (1, :user_id, :color, :profession)"
                ),
                {
                    "user_id": user_id,
                    "color": f"color{user_id}",
                    "profession": profession,
                },
            )
    engine.dispose()

    migrate_database(url)

    engine = create_engine(scratch_url, poolclass=NullPool)
    with engine.connect() as connection:
        states = connection.execute(
            text("SELECT user_id, state FROM profession_states ORDER BY user_id")
        ).all()
        periods = connection.execute(
            text(
                "SELECT user_id, profession, start_date::text FROM profession_periods "
                "ORDER BY user_id"
            )
        ).all()
        assert schema_diff(engine) == []
    engine.dispose()

    assert [tuple(row) for row in states] == [(1, {}), (2, {})]
    assert [tuple(row) for row in periods] == [
        (1, "RETIREE", "2004-03-29"),
        (2, "CLT", "2004-03-29"),
    ]


BEFORE_REBALANCE_BY_TARGETS = "5b7e2f91c4a3"
OLD_REBALANCE = {
    "asset": "BOVA11",
    "stock_target": 60,
    "max_deviation": 7,
    "leverage": True,
    "target_debt": 20,
}
NEW_REBALANCE = {
    "targets": [{"ticker": "BOVA11", "target_pct": 60}],
    "max_deviation": 7,
    "max_imbalance": 10,
    "leverage": True,
    "target_debt": 20,
}


def test_rebalance_params_become_a_target_list_and_back(scratch_url: URL) -> None:
    """
    Os parâmetros gravados do rebalanceamento (o registro da estratégia e os últimos
    ajustes do jogador) viram a lista de um alvo com o desbalanceamento derivado do desvio, as outras
    estratégias ficam como estão, e o downgrade devolve o formato de um ativo.
    """
    url = scratch_url.render_as_string(hide_password=False)
    command.upgrade(alembic_config(url), BEFORE_REBALANCE_BY_TARGETS)
    engine = create_engine(scratch_url, poolclass=NullPool)
    other = {"window": 20}
    with engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO users (client_id, nickname, created_at, settings) VALUES "
                "(gen_random_uuid(), 'ana', :now, CAST(:settings AS jsonb))"
            ),
            {
                "now": NOW,
                "settings": json.dumps(
                    {
                        "strategy_params": {
                            "target_rebalance": OLD_REBALANCE,
                            "momentum": other,
                        }
                    }
                ),
            },
        )
        connection.execute(
            text(
                "INSERT INTO simulations (name, random_seed, rules, created_at, "
                "last_simulated_at) VALUES ('Partida', 7, '{}', :now, :now)"
            ),
            {"now": NOW},
        )
        for kind, key, params in (
            ("switched", "target_rebalance", OLD_REBALANCE),
            ("switched", "momentum", other),
            ("order", "target_rebalance", None),
        ):
            connection.execute(
                text(
                    "INSERT INTO strategy_log (simulation_id, user_id, event_date, "
                    "created_at, kind, strategy_key, params) VALUES (1, 1, "
                    "'2000-01-03', :now, :kind, :key, CAST(:params AS jsonb))"
                ),
                {
                    "now": NOW,
                    "kind": kind,
                    "key": key,
                    "params": None if params is None else json.dumps(params),
                },
            )
    engine.dispose()

    migrate_database(url)

    engine = create_engine(scratch_url, poolclass=NullPool)
    with engine.connect() as connection:
        assert _rebalance_rows(connection) == (
            NEW_REBALANCE,
            other,
            None,
            {"target_rebalance": NEW_REBALANCE, "momentum": other},
        )
        assert schema_diff(engine) == []
    engine.dispose()

    command.downgrade(alembic_config(url), BEFORE_REBALANCE_BY_TARGETS)

    engine = create_engine(scratch_url, poolclass=NullPool)
    with engine.connect() as connection:
        assert _rebalance_rows(connection) == (
            OLD_REBALANCE,
            other,
            None,
            {"target_rebalance": OLD_REBALANCE, "momentum": other},
        )
    engine.dispose()


@pytest.mark.parametrize(
    ("max_deviation", "max_imbalance"),
    [(5, 8), (10, 15), (20, 29), (None, 8)],
)
def test_imbalance_limit_follows_the_old_deviation_limit(
    scratch_url: URL, max_deviation: int | None, max_imbalance: int
) -> None:
    url = scratch_url.render_as_string(hide_password=False)
    command.upgrade(alembic_config(url), BEFORE_REBALANCE_BY_TARGETS)
    old = {k: v for k, v in OLD_REBALANCE.items() if k != "max_deviation"}
    if max_deviation is not None:
        old["max_deviation"] = max_deviation
    engine = create_engine(scratch_url, poolclass=NullPool)
    with engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO users (client_id, nickname, created_at, settings) VALUES "
                "(gen_random_uuid(), 'ana', :now, CAST(:settings AS jsonb))"
            ),
            {
                "now": NOW,
                "settings": json.dumps({"strategy_params": {"target_rebalance": old}}),
            },
        )
    engine.dispose()

    migrate_database(url)

    engine = create_engine(scratch_url, poolclass=NullPool)
    with engine.connect() as connection:
        saved = connection.execute(
            text(
                "SELECT settings -> 'strategy_params' -> 'target_rebalance' FROM users"
            )
        ).scalar_one()
    engine.dispose()
    assert saved["max_imbalance"] == max_imbalance


def test_the_downgrade_keeps_the_first_target_within_the_old_range(
    scratch_url: URL,
) -> None:
    url = scratch_url.render_as_string(hide_password=False)
    migrate_database(url)
    engine = create_engine(scratch_url, poolclass=NullPool)
    several = {
        **NEW_REBALANCE,
        "targets": [
            {"ticker": "BOVA11", "target_pct": 5},
            {"ticker": "IVVB11", "target_pct": 30},
        ],
    }
    with engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO users (client_id, nickname, created_at, settings) VALUES "
                "(gen_random_uuid(), 'ana', :now, CAST(:settings AS jsonb))"
            ),
            {
                "now": NOW,
                "settings": json.dumps(
                    {"strategy_params": {"target_rebalance": several}}
                ),
            },
        )
    engine.dispose()

    command.downgrade(alembic_config(url), BEFORE_REBALANCE_BY_TARGETS)

    engine = create_engine(scratch_url, poolclass=NullPool)
    with engine.connect() as connection:
        saved = connection.execute(
            text(
                "SELECT settings -> 'strategy_params' -> 'target_rebalance' FROM users"
            )
        ).scalar_one()
    engine.dispose()
    assert saved == {**OLD_REBALANCE, "stock_target": 10}


def _rebalance_rows(connection: Connection) -> tuple[object, ...]:
    logged = connection.execute(
        text("SELECT params FROM strategy_log ORDER BY id")
    ).scalars()
    saved = connection.execute(
        text("SELECT settings -> 'strategy_params' FROM users")
    ).scalar_one()
    return (*logged, saved)


def test_cashflow_quantity_comes_up_and_goes_down(scratch_url: URL) -> None:
    """A coluna de quantidade do lançamento de caixa nasce nula e some no downgrade."""
    url = scratch_url.render_as_string(hide_password=False)
    migrate_database(url)

    def has_quantity() -> bool:
        engine = create_engine(scratch_url, poolclass=NullPool)
        with engine.connect() as connection:
            found = connection.execute(
                text(
                    "SELECT is_nullable FROM information_schema.columns "
                    "WHERE table_name = 'event_cashflow' AND column_name = 'quantity'"
                )
            ).scalar()
        engine.dispose()
        return found == "YES"

    assert has_quantity()

    command.downgrade(alembic_config(url), "2d5ecc37603d")
    assert not has_quantity()

    command.upgrade(alembic_config(url), "head")
    assert has_quantity()


BEFORE_SHARE_LENDING_BY_POSITION = "9b4e7a1c5d20"


def _seed_lending_preference(connection: Connection) -> None:
    """
    Ana (preferência ligada) joga as partidas 1 e 2, Bia (desligada) joga a 1 e Caio (sem a
    chave) joga a 1. Na partida 1 o último dia gravado é do caixa; na 2, do snapshot. Ana tem
    uma posição com margem aberta (CCC3) e outra cuja margem já foi paga (DDD3).
    """
    for nickname, settings in (
        ("ana", {"lend_shares": True, "momentum": {"window": 20}}),
        ("bia", {"lend_shares": False}),
        ("caio", {}),
    ):
        connection.execute(
            text(
                "INSERT INTO users (client_id, nickname, created_at, settings) VALUES "
                "(gen_random_uuid(), :nickname, :now, CAST(:settings AS jsonb))"
            ),
            {"nickname": nickname, "now": NOW, "settings": json.dumps(settings)},
        )
    for name in ("Partida 1", "Partida 2"):
        connection.execute(
            text(
                "INSERT INTO simulations (name, random_seed, rules, created_at, "
                "last_simulated_at) VALUES (:name, 7, '{}', :now, :now)"
            ),
            {"name": name, "now": NOW},
        )
    for ticker, asset_class in (
        ("AAA3", "STOCK"),
        ("BBB3", "STOCK"),
        ("CCC3", "STOCK"),
        ("DDD3", "STOCK"),
        ("COIN", "CRYPTO"),
    ):
        connection.execute(
            text(
                "INSERT INTO stock (ticker, name, asset_class) "
                "VALUES (:ticker, :ticker, :asset_class)"
            ),
            {"ticker": ticker, "asset_class": asset_class},
        )
    for simulation_id, nickname in ((1, "ana"), (2, "ana"), (1, "bia"), (1, "caio")):
        connection.execute(
            text(
                "INSERT INTO portfolios (simulation_id, user_id, created_at, "
                "starting_cash) VALUES (:simulation_id, (SELECT id FROM users "
                "WHERE nickname = :nickname), :now, 1000)"
            ),
            {"simulation_id": simulation_id, "nickname": nickname, "now": NOW},
        )
    # Uma carteira de gestora, sem dono
    connection.execute(
        text(
            "INSERT INTO portfolios (simulation_id, user_id, created_at, starting_cash) "
            "VALUES (1, NULL, :now, 0)"
        ),
        {"now": NOW},
    )
    trades = (
        (1, "ana", "AAA3", "BUY", 10, "2000-01-04"),
        (1, "ana", "AAA3", "SELL", 4, "2000-01-05"),
        (1, "ana", "BBB3", "BUY", 5, "2000-01-04"),
        (1, "ana", "BBB3", "SELL", 5, "2000-01-05"),
        (1, "ana", "CCC3", "BUY", 8, "2000-01-04"),
        (1, "ana", "DDD3", "BUY", 6, "2000-01-04"),
        (1, "ana", "COIN", "BUY", 1, "2000-01-04"),
        (2, "ana", "AAA3", "BUY", 3, "2000-02-01"),
        (1, "bia", "AAA3", "BUY", 7, "2000-01-04"),
    )
    for simulation_id, nickname, ticker, kind, quantity, day in trades:
        connection.execute(
            text(
                "INSERT INTO event_equity (simulation_id, portfolio_id, stock_id, "
                "event_type, quantity, price, event_date, created_at) VALUES "
                "(:simulation_id, (SELECT p.id FROM portfolios p JOIN users u "
                "ON u.id = p.user_id WHERE p.simulation_id = :simulation_id "
                "AND u.nickname = :nickname), (SELECT id FROM stock WHERE "
                "ticker = :ticker), :kind, :quantity, 5, :day, :now)"
            ),
            {
                "simulation_id": simulation_id,
                "nickname": nickname,
                "ticker": ticker,
                "kind": kind,
                "quantity": quantity,
                "day": day,
                "now": NOW,
            },
        )
    connection.execute(
        text(
            "INSERT INTO event_cashflow (simulation_id, portfolio_id, event_type, "
            "amount, event_date, created_at) VALUES (1, 1, 'CAPITAL_INCOME', 10, "
            "'2000-01-10', :now)"
        ),
        {"now": NOW},
    )
    # O empréstimo de dinheiro da compra com margem: aberto em CCC3, pago e capitalizado em DDD3
    for ticker, kind, amount in (
        ("CCC3", "LEVERAGE_LOAN_PROCEEDS", 100),
        ("DDD3", "LEVERAGE_LOAN_PROCEEDS", 100),
        ("DDD3", "LEVERAGE_LOAN_CAPITALIZED", 5),
        ("DDD3", "LEVERAGE_LOAN_PAYMENT", 105),
    ):
        connection.execute(
            text(
                "INSERT INTO event_cashflow (simulation_id, portfolio_id, stock_id, "
                "event_type, amount, event_date, created_at) VALUES (1, 1, "
                "(SELECT id FROM stock WHERE ticker = :ticker), :kind, :amount, "
                "'2000-01-04', :now)"
            ),
            {"ticker": ticker, "kind": kind, "amount": amount, "now": NOW},
        )
    connection.execute(
        text(
            "INSERT INTO snapshots (simulation_id, portfolio_id, snapshot_date, "
            "total_equity, total_fixed, total_cash, total_contribution, total_debt, "
            "total_networth, equity_by_class, created_at) VALUES (2, 2, '2000-02-03', "
            "0, 0, 0, 0, 0, 0, '{}', :now)"
        ),
        {"now": NOW},
    )


def _lending_state(connection: Connection) -> tuple[list[tuple[object, ...]], list]:
    events = connection.execute(
        text(
            "SELECT e.simulation_id, u.nickname, s.ticker, e.event_type, e.quantity, "
            "e.price, e.event_date FROM event_equity e JOIN portfolios p "
            "ON p.id = e.portfolio_id JOIN users u ON u.id = p.user_id "
            "JOIN stock s ON s.id = e.stock_id "
            "WHERE e.event_type LIKE 'LENDING%' "
            "ORDER BY e.simulation_id, s.ticker, e.id"
        )
    ).all()
    settings = connection.execute(
        text("SELECT nickname, settings FROM users ORDER BY id")
    ).all()
    return [tuple(row) for row in events], [tuple(row) for row in settings]


def test_the_lending_preference_becomes_an_event_per_held_position_and_back(
    scratch_url: URL,
) -> None:
    """
    A preferência ligada vira um evento de empréstimo em cada posição leiloável de hoje,
    em cada partida que o jogador joga e no último dia que ela gravou, menos a posição com
    margem aberta; a chave sai de quem tinha, e o downgrade devolve a chave ligada a quem tem evento e apaga os eventos.
    """
    url = scratch_url.render_as_string(hide_password=False)
    command.upgrade(alembic_config(url), BEFORE_SHARE_LENDING_BY_POSITION)
    engine = create_engine(scratch_url, poolclass=NullPool)
    with engine.begin() as connection:
        _seed_lending_preference(connection)
    engine.dispose()

    migrate_database(url)

    engine = create_engine(scratch_url, poolclass=NullPool)
    with engine.connect() as connection:
        events, settings = _lending_state(connection)
        assert schema_diff(engine) == []
    engine.dispose()
    assert events == [
        (1, "ana", "AAA3", "LENDING_ON", Decimal(0), Decimal(0), date(2000, 1, 10)),
        (1, "ana", "DDD3", "LENDING_ON", Decimal(0), Decimal(0), date(2000, 1, 10)),
        (2, "ana", "AAA3", "LENDING_ON", Decimal(0), Decimal(0), date(2000, 2, 3)),
    ]
    assert settings == [
        ("ana", {"momentum": {"window": 20}}),
        ("bia", {}),
        ("caio", {}),
    ]

    command.downgrade(alembic_config(url), BEFORE_SHARE_LENDING_BY_POSITION)

    engine = create_engine(scratch_url, poolclass=NullPool)
    with engine.connect() as connection:
        events, settings = _lending_state(connection)
    engine.dispose()
    assert events == []
    assert settings == [
        ("ana", {"momentum": {"window": 20}, "lend_shares": True}),
        ("bia", {}),
        ("caio", {}),
    ]
