"""As migrations chegam exatamente no schema dos models, o `migrate` guarda só os
backups mais recentes e recomeça o banco que a linha de revisões não cobre."""

from __future__ import annotations

import uuid
from collections.abc import Iterator

import pytest
from alembic import command
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.pool import NullPool

from backend.core.migration import (
    VERSION_TABLE,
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
from backend.core.models.models import Base


def test_schema_matches_models(migrated_template: URL) -> None:
    """O banco modelo da sessão subiu até o head, e o `schema_diff` não acha diferença."""
    # Sem pool: o modelo só aceita ser copiado sem nenhuma conexão aberta nele.
    engine = create_engine(migrated_template, poolclass=NullPool)
    try:
        assert schema_diff(engine) == []
        assert current_revision(engine) == head_revision()
    finally:
        engine.dispose()


# Cada constraint, índice e default como o próprio Postgres os escreve: a mesma fonte
# nos dois lados torna a formatação igual, e o texto inteiro entra na comparação
# (expressão do CHECK, predicado do índice parcial, NULLS NOT DISTINCT, ON DELETE).
# O NOT NULL (contype 'n') se confere pela coluna, no `schema_diff`: o Postgres 18 o guarda
# também como constraint, com um nome automático que não acompanha a tabela renomeada.
_CATALOG = """
SELECT 'constraint', conrelid::regclass::text, conname, pg_get_constraintdef(oid)
FROM pg_constraint
WHERE connamespace = 'public'::regnamespace AND conrelid <> 0 AND contype <> 'n'
UNION ALL
SELECT 'index', tablename, indexname, indexdef
FROM pg_indexes
WHERE schemaname = 'public'
UNION ALL
SELECT 'default', adrelid::regclass::text, attname, pg_get_expr(adbin, adrelid)
FROM pg_attrdef JOIN pg_attribute ON attrelid = adrelid AND attnum = adnum
WHERE adrelid::regclass::text <> 'alembic_version'
UNION ALL
SELECT 'enum', typname, '', string_agg(enumlabel, ',' ORDER BY enumsortorder)
FROM pg_type JOIN pg_enum ON enumtypid = pg_type.oid
WHERE typnamespace = 'public'::regnamespace
GROUP BY typname
"""


def _catalog(url: URL) -> set[tuple[str, ...]]:
    engine = create_engine(url, poolclass=NullPool)
    try:
        with engine.connect() as connection:
            return {
                tuple(row)
                for row in connection.execute(text(_CATALOG))
                if row[1] != VERSION_TABLE
            }
    finally:
        engine.dispose()


def test_constraints_and_indexes_match_models(
    migrated_template: URL, scratch_url: URL
) -> None:
    """O banco das migrations tem as mesmas constraints, índices, defaults e rótulos de
    enum que o `create_all` dos models: o `schema_diff` compara colunas e tipos, e o texto
    dos CHECKs e dos índices e a ordem dos rótulos se conferem aqui."""
    engine = create_engine(scratch_url, poolclass=NullPool)
    try:
        Base.metadata.create_all(engine)
    finally:
        engine.dispose()

    migrated, declared = _catalog(migrated_template), _catalog(scratch_url)

    assert sorted(migrated - declared) == []
    assert sorted(declared - migrated) == []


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
        "SELECT string_agg(name, ',' ORDER BY id) FROM presets WHERE built_in",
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
    assert _scalar(scratch_url, "SELECT count(*) FROM presets") == 3


def test_the_last_migration_goes_back_and_forth(scratch_url: URL) -> None:
    """Descer uma revisão e subir de novo termina no schema dos models."""
    url = scratch_url.render_as_string(hide_password=False)
    migrate_database(url)
    config = alembic_config(url)

    command.downgrade(config, "-1")
    command.upgrade(config, "head")

    engine = create_engine(scratch_url, poolclass=NullPool)
    try:
        assert schema_diff(engine) == []
    finally:
        engine.dispose()


def test_the_break_events_go_down_as_events_that_move_the_same_cash(
    scratch_url: URL,
) -> None:
    """O caixa que a quebra zerou continua zerado no schema antigo, e a baixa do
    empréstimo vira quitação."""
    url = scratch_url.render_as_string(hide_password=False)
    config = alembic_config(url)
    command.upgrade(config, "head")

    engine = create_engine(scratch_url, poolclass=NullPool)
    with engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO simulations (name, random_seed, rules, created_at, last_simulated_at)"
                " VALUES ('Liga', 1, '{}'::jsonb, now(), now())"
            )
        )
        connection.execute(
            text(
                "INSERT INTO players (simulation_id, kind, client_id, starting_cash)"
                " SELECT id, 'FUND', gen_random_uuid(), 0 FROM simulations"
            )
        )
        for event_type in ("FUND_DEBT_ABSORBED", "FUND_CASH_SEIZED"):
            connection.execute(
                text(
                    "INSERT INTO event_cashflow (simulation_id, player_id, event_type, amount, event_date)"
                    " SELECT simulation_id, id, CAST(:event_type AS cashflow_event_type), 10, current_date"
                    " FROM players"
                ),
                {"event_type": event_type},
            )
    engine.dispose()

    command.downgrade(config, "5b1e7c2d9a04")

    assert (
        _scalar(
            scratch_url,
            "SELECT string_agg(event_type::text, ',' ORDER BY event_type::text)"
            " FROM event_cashflow",
        )
        == "DEBUG_DEPOSIT,DEBUG_WITHDRAW"
    )


def test_the_derivative_events_go_down_as_events_that_move_the_same_cash(
    scratch_url: URL,
) -> None:
    """O caixa que as opções e os contratos futuros moveram continua movido no schema antigo."""
    url = scratch_url.render_as_string(hide_password=False)
    config = alembic_config(url)
    command.upgrade(config, "head")

    engine = create_engine(scratch_url, poolclass=NullPool)
    with engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO simulations (name, random_seed, rules, created_at, last_simulated_at)"
                " VALUES ('Liga', 1, '{}'::jsonb, now(), now())"
            )
        )
        connection.execute(
            text(
                "INSERT INTO players (simulation_id, kind, client_id, starting_cash)"
                " SELECT id, 'FUND', gen_random_uuid(), 0 FROM simulations"
            )
        )
        connection.execute(
            text(
                "INSERT INTO stocks (ticker, name, asset_class, currency, origin)"
                " VALUES ('AAAA3', 'Aaaa', 'STOCK', enum_first(NULL::currency),"
                " enum_first(NULL::asset_origin))"
            )
        )
        for event_type, has_stock in (
            ("OPTION_BUY", True),
            ("OPTION_EXPIRY_RECEIVED", True),
            ("DERIVATIVE_GUARANTEE_LOCK", False),
            ("FUTURE_GAIN", False),
        ):
            connection.execute(
                text(
                    "INSERT INTO event_cashflow (simulation_id, player_id, event_type, amount, event_date, stock_id)"
                    " SELECT simulation_id, id, CAST(:event_type AS cashflow_event_type), 10, current_date,"
                    " CASE WHEN :has_stock THEN (SELECT max(id) FROM stocks) END FROM players"
                ),
                {"event_type": event_type, "has_stock": has_stock},
            )
    engine.dispose()

    command.downgrade(config, "5b1e7c2d9a04")

    assert (
        _scalar(
            scratch_url,
            "SELECT string_agg(event_type::text, ',' ORDER BY id) FROM event_cashflow"
            " WHERE stock_id IS NULL",
        )
        == "DEBUG_WITHDRAW,DEBUG_DEPOSIT,DEBUG_WITHDRAW,DEBUG_DEPOSIT"
    )


def test_the_new_catalog_migration_drops_the_removed_achievement_and_keeps_the_rest(
    scratch_url: URL,
) -> None:
    """A conquista que saiu do catálogo some de quem a tinha, com o progresso; as demais ficam."""
    url = scratch_url.render_as_string(hide_password=False)
    config = alembic_config(url)
    command.upgrade(config, "9390a12cb641")

    engine = create_engine(scratch_url, poolclass=NullPool)
    with engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO users (client_id, nickname, created_at)"
                " VALUES (gen_random_uuid(), 'ana', now())"
            )
        )
        for code in ("punctual", "first_buy"):
            connection.execute(
                text(
                    "INSERT INTO achievements (user_id, code, unlocked_at, game_date)"
                    " SELECT id, CAST(:code AS achievement_code), now(), current_date"
                    " FROM users"
                ),
                {"code": code},
            )
            connection.execute(
                text(
                    "INSERT INTO achievement_progress (user_id, code, best)"
                    " SELECT id, CAST(:code AS achievement_code), 1 FROM users"
                ),
                {"code": code},
            )
    engine.dispose()

    command.upgrade(config, "head")

    for query in (
        "SELECT string_agg(code::text, ',') FROM achievements",
        "SELECT string_agg(code::text, ',') FROM achievement_progress",
    ):
        assert _scalar(scratch_url, query) == "first_buy"


def test_the_new_catalog_migration_names_the_existing_match_of_each_achievement(
    scratch_url: URL,
) -> None:
    """A conquista de partida que ainda existe ganha o nome dela; a do lobby fica sem."""
    url = scratch_url.render_as_string(hide_password=False)
    config = alembic_config(url)
    command.upgrade(config, "9390a12cb641")

    engine = create_engine(scratch_url, poolclass=NullPool)
    with engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO users (client_id, nickname, created_at)"
                " VALUES (gen_random_uuid(), 'ana', now())"
            )
        )
        connection.execute(
            text(
                "INSERT INTO simulations (name, random_seed, rules, created_at, last_simulated_at)"
                " VALUES ('Liga', 1, '{}'::jsonb, now(), now())"
            )
        )
        # A do lobby aponta para um nome que não existe, e fica sem partida
        for code, simulation in (("first_buy", "Liga"), ("hands_on", "Lobby")):
            connection.execute(
                text(
                    "INSERT INTO achievements (user_id, code, simulation_id, unlocked_at, game_date)"
                    " SELECT users.id, CAST(:code AS achievement_code), simulations.id, now(), current_date"
                    " FROM users LEFT JOIN simulations ON simulations.name = :simulation"
                ),
                {"code": code, "simulation": simulation},
            )
    engine.dispose()

    command.upgrade(config, "head")

    assert (
        _scalar(
            scratch_url,
            "SELECT string_agg(code::text || ':' || coalesce(simulation_name, '-'), ',' ORDER BY code::text)"
            " FROM achievements",
        )
        == "first_buy:Liga,hands_on:-"
    )


def test_the_investor_pool_migration_turns_the_rule_off_in_the_existing_matches(
    scratch_url: URL,
) -> None:
    """A partida que já existe segue com o formador de mercado sem limite; as outras regras ficam."""
    url = scratch_url.render_as_string(hide_password=False)
    config = alembic_config(url)
    command.upgrade(config, "5b1e7c2d9a04")

    engine = create_engine(scratch_url, poolclass=NullPool)
    with engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO simulations (name, random_seed, rules, created_at, last_simulated_at)"
                " VALUES ('Liga', 1, jsonb_build_object('funds_enabled', true), now(), now())"
            )
        )
    engine.dispose()

    command.upgrade(config, "head")

    assert _scalar(scratch_url, "SELECT rules FROM simulations") == {
        "funds_enabled": True,
        "fund_investor_pool_enabled": False,
        "life_enabled": False,
    }


def test_the_investor_groups_migration_splits_the_used_money_and_sums_it_back(
    scratch_url: URL,
) -> None:
    """Na divisão de meio a meio entre os públicos: metade do aplicado é de crescimento."""
    url = scratch_url.render_as_string(hide_password=False)
    config = alembic_config(url)
    command.upgrade(config, "b7d2e4a91c05")

    engine = create_engine(scratch_url, poolclass=NullPool)
    with engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO simulations (name, random_seed, rules, created_at, last_simulated_at)"
                " VALUES ('Liga', 1, '{}'::jsonb, now(), now())"
            )
        )
        connection.execute(
            text(
                "INSERT INTO fund_investor_pools (simulation_id, total, used, returned, counted)"
                " SELECT id, 20000, 8000, 0, '{}'::jsonb FROM simulations"
            )
        )
    engine.dispose()

    command.upgrade(config, "c3a9f1d72b84")

    assert (
        _scalar(
            scratch_url,
            "SELECT concat_ws(',', used_growth, used_income_any, used_income_stock,"
            " used_income_conservative) FROM fund_investor_pools",
        )
        == "4000.000000,2000.000000,1000.000000,1000.000000"
    )

    command.downgrade(config, "b7d2e4a91c05")

    assert _scalar(scratch_url, "SELECT used FROM fund_investor_pools") == 8000


def test_the_life_expansion_migration_turns_it_on_only_for_the_income_games(
    scratch_url: URL,
) -> None:
    """Quem jogava o viver de renda segue com a vida ligada; o preset sem as expansões fica como está."""
    url = scratch_url.render_as_string(hide_password=False)
    config = alembic_config(url)
    command.upgrade(config, "5b1e7c2d9a04")

    engine = create_engine(scratch_url, poolclass=NullPool)
    with engine.begin() as connection:
        connection.execute(text("DELETE FROM presets"))
        connection.execute(
            text(
                "INSERT INTO simulations (name, random_seed, rules, created_at, last_simulated_at)"
                " VALUES ('Renda', 1, jsonb_build_object('game_type', 'FINANCIAL_INDEPENDENCE'), now(), now()),"
                " ('Liga', 1, jsonb_build_object('game_type', 'CLASSIC'), now(), now())"
            )
        )
        connection.execute(
            text(
                "INSERT INTO last_simulation_settings (id, settings)"
                " VALUES (1, jsonb_build_object('game_type', 'CLASSIC'))"
            )
        )
        connection.execute(
            text(
                "INSERT INTO presets (name, config) VALUES"
                " ('Renda', jsonb_build_object('game_type', 'FINANCIAL_INDEPENDENCE')),"
                " ('Gestoras', jsonb_build_object('funds_enabled', true)),"
                " ('Caixa', jsonb_build_object('starting_cash', '500'))"
            )
        )
    engine.dispose()

    command.upgrade(config, "head")

    assert (
        _scalar(
            scratch_url,
            "SELECT string_agg(name || ':' || (rules ->> 'life_enabled'), ',' ORDER BY name)"
            " FROM simulations",
        )
        == "Liga:false,Renda:true"
    )
    assert (
        _scalar(
            scratch_url,
            "SELECT settings ->> 'life_enabled' FROM last_simulation_settings",
        )
        == "false"
    )
    assert (
        _scalar(
            scratch_url,
            "SELECT string_agg(name || ':' || coalesce(config ->> 'life_enabled', '-'), ',' ORDER BY name)"
            " FROM presets",
        )
        == "Caixa:-,Gestoras:false,Renda:true"
    )

    command.downgrade(config, "5b1e7c2d9a04")

    assert (
        _scalar(
            scratch_url,
            "SELECT (SELECT count(*) FROM simulations WHERE rules ? 'life_enabled')"
            " + (SELECT count(*) FROM presets WHERE config ? 'life_enabled')"
            " + (SELECT count(*) FROM last_simulation_settings WHERE settings ? 'life_enabled')",
        )
        == 0
    )


def test_the_risk_type_migration_goes_down_with_the_news_of_a_change(
    scratch_url: URL,
) -> None:
    """A descida apaga as manchetes que o tipo antigo não tem; as outras ficam."""
    url = scratch_url.render_as_string(hide_password=False)
    config = alembic_config(url)
    command.upgrade(config, "head")

    engine = create_engine(scratch_url, poolclass=NullPool)
    with engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO simulations (name, random_seed, rules, created_at, last_simulated_at)"
                " VALUES ('Liga', 1, '{}'::jsonb, now(), now())"
            )
        )
        for news_type in ("FUND_FEE_CHANGED", "FUND_RISK_TYPE_CHANGED", "FUND_BROKE"):
            connection.execute(
                text(
                    "INSERT INTO news (simulation_id, news_date, news_type, headline, party_abbrs)"
                    " SELECT id, current_date, CAST(:news_type AS news_type), 'x', '{}'"
                    " FROM simulations"
                ),
                {"news_type": news_type},
            )
    engine.dispose()

    command.downgrade(config, "5b1e7c2d9a04")

    assert (
        _scalar(scratch_url, "SELECT string_agg(news_type::text, ',') FROM news")
        == "FUND_FEE_CHANGED"
    )


# Uma partida na revisão anterior com duas gestoras: oferta de abertura fechada, emissão aberta
# com direitos, recompra em curso, dias gravados, troca de gestor em votação e as pautas de
# taxa, de tipo e de fusão concluídas
_FUND_MATCH: tuple[str, ...] = (
    "INSERT INTO simulations (name, random_seed, rules, created_at, last_simulated_at)"
    " VALUES ('Liga', 1, '{}'::jsonb, now(), now())",
    "INSERT INTO users (client_id, nickname, created_at)"
    " VALUES (gen_random_uuid(), 'Ana', now()), (gen_random_uuid(), 'Beto', now())",
    "INSERT INTO players (simulation_id, kind, user_id, client_id, color, starting_cash)"
    " SELECT s.id, 'HUMAN', u.id, u.client_id,"
    " CASE u.nickname WHEN 'Ana' THEN 'chart-1' ELSE 'chart-2' END::player_color, 10000"
    " FROM simulations s, users u ORDER BY u.nickname",
    "INSERT INTO players (simulation_id, kind, client_id, starting_cash)"
    " SELECT s.id, 'FUND', gen_random_uuid(), 0 FROM simulations s, generate_series(1, 2)",
    "INSERT INTO stocks (ticker, name, asset_class, currency, origin, simulation_id)"
    " SELECT t.ticker, t.ticker, 'FUND', 'BRL', 'DOMESTIC', s.id"
    " FROM simulations s, (VALUES ('AAAA11'), ('BBBB11')) AS t (ticker)",
    # A primeira gestora opera; a segunda foi incorporada por ela
    "INSERT INTO funds (id, simulation_id, kind, stock_id, founder_player_id,"
    " manager_player_id, manager_since, quotas, maker_quotas, maker_cash,"
    " management_fee, performance_fee, management_fee_payable)"
    " SELECT f.id, f.simulation_id, 'FUND', k.id, h.id, h.id, DATE '2026-01-02',"
    " 1300, 100, 512.5, 0.02, 0.2, 10"
    " FROM players f, stocks k, players h"
    " WHERE f.kind = 'FUND' AND k.ticker = 'AAAA11' AND h.color = 'chart-1'"
    " ORDER BY f.id LIMIT 1",
    "INSERT INTO funds (id, simulation_id, kind, stock_id, founder_player_id,"
    " manager_player_id, quotas, management_fee, performance_fee, broken_on,"
    " merged_into_fund_id, merged_on)"
    " SELECT f.id, f.simulation_id, 'FUND', k.id, h.id, h.id, 200, 0.01, 0.1,"
    " DATE '2026-02-20', a.id, DATE '2026-02-10'"
    " FROM players f, stocks k, players h, funds a"
    " WHERE f.kind = 'FUND' AND f.id <> a.id AND k.ticker = 'BBBB11' AND h.color = 'chart-2'",
    "INSERT INTO fund_issuances (simulation_id, fund_id, kind, announced_on, quotas, price,"
    " ends_on, closed_on)"
    " SELECT simulation_id, id, 'opening', DATE '2026-01-02', 1000, 100,"
    " DATE '2026-01-09', DATE '2026-01-09' FROM funds WHERE merged_on IS NULL",
    "INSERT INTO fund_issuances (simulation_id, fund_id, kind, announced_on, quotas, price,"
    " preference_ends_on, ends_on, book_price)"
    " SELECT simulation_id, id, 'follow_on', DATE '2026-03-02', 300, 105,"
    " DATE '2026-03-06', DATE '2026-03-13', 104 FROM funds WHERE merged_on IS NULL",
    "INSERT INTO fund_issuance_rights (issuance_id, player_id, simulation_id, rights, bought)"
    " SELECT i.id, p.id, i.simulation_id, 150, CASE p.color WHEN 'chart-2' THEN 10 ELSE 0 END"
    " FROM fund_issuances i, players p WHERE i.kind = 'follow_on' AND p.kind = 'HUMAN'",
    "INSERT INTO fund_offer_sales (simulation_id, fund_id, day, buyer_player_id, quotas,"
    " price, issuance_id)"
    " SELECT i.simulation_id, i.fund_id, i.announced_on, f.founder_player_id, 900, 100, i.id"
    " FROM fund_issuances i JOIN funds f ON f.id = i.fund_id WHERE i.kind = 'opening'",
    "INSERT INTO fund_offer_sales (simulation_id, fund_id, day, quotas, price, issuance_id)"
    " SELECT simulation_id, fund_id, announced_on, 100, 100, id"
    " FROM fund_issuances WHERE kind = 'opening'",
    "INSERT INTO fund_buybacks (fund_id, announced_on, quantity, max_price, bought, paid, state)"
    " SELECT id, DATE '2026-03-02', 50, 110, 20, 2100, 'open'"
    " FROM funds WHERE merged_on IS NULL",
    "INSERT INTO fund_days (fund_id, day, nav, quotas, traded_quantity, traded_value,"
    " ranking_price, fee_payable, loan_debt)"
    " SELECT f.id, d.day, 101.5, f.quotas, 5, 510, 102, d.fee, d.debt"
    " FROM funds f, (VALUES (DATE '2026-01-02', 0, 0), (DATE '2026-01-05', 10, 250))"
    " AS d (day, fee, debt)",
    "INSERT INTO fund_assemblies (simulation_id, fund_id, convener_player_id,"
    " candidate_player_id, previous_manager_player_id, agenda, status, called_on,"
    " started_on, ends_on)"
    " SELECT f.simulation_id, f.id, p.id, p.id, f.manager_player_id, 'REPLACE_MANAGER',"
    " 'VOTING', DATE '2026-03-02', DATE '2026-03-03', DATE '2026-03-16'"
    " FROM funds f, players p WHERE f.merged_on IS NULL AND p.color = 'chart-2'",
    "INSERT INTO fund_assemblies (simulation_id, fund_id, convener_player_id,"
    " previous_manager_player_id, agenda, status, called_on, started_on, ends_on,"
    " closed_on, in_favor_quotas, against_quotas, abstention_quotas,"
    " previous_management_fee, previous_performance_fee, proposed_management_fee,"
    " proposed_performance_fee)"
    " SELECT simulation_id, id, manager_player_id, manager_player_id, 'FEE_INCREASE',"
    " 'APPROVED', DATE '2026-01-05', DATE '2026-01-05', DATE '2026-01-16',"
    " DATE '2026-01-16', 700, 100, 200, 0.02, 0.2, 0.03, 0.25"
    " FROM funds WHERE merged_on IS NULL",
    "INSERT INTO fund_assemblies (simulation_id, fund_id, convener_player_id,"
    " previous_manager_player_id, agenda, status, called_on, ends_on, closed_on,"
    " previous_risk_type, proposed_risk_type)"
    " SELECT simulation_id, id, manager_player_id, manager_player_id, 'RISK_TYPE_CHANGE',"
    " 'REJECTED', DATE '2026-01-19', DATE '2026-01-30', DATE '2026-01-30',"
    " 'CONSERVATIVE', 'MULTIMARKET' FROM funds WHERE merged_on IS NULL",
    "INSERT INTO fund_assemblies (simulation_id, fund_id, convener_player_id,"
    " previous_manager_player_id, agenda, status, called_on, ends_on, closed_on,"
    " partner_fund_id, absorbed, merge_shortfall)"
    " SELECT f.simulation_id, f.id, f.manager_player_id, f.manager_player_id, 'MERGE',"
    " m.status::fund_assembly_status, DATE '2026-02-02', DATE '2026-02-10',"
    " DATE '2026-02-10', o.id, m.absorbed, m.shortfall"
    " FROM funds f JOIN funds o ON o.id <> f.id"
    " JOIN (VALUES (true, true, 'APPROVED', NULL::numeric),"
    " (false, false, 'REJECTED', 12.5)) AS m (merged, absorbed, status, shortfall)"
    " ON m.merged = (f.merged_on IS NOT NULL)",
    "INSERT INTO fund_assembly_votes (assembly_id, player_id, simulation_id, in_favor,"
    " voted_on)"
    " SELECT id, candidate_player_id, simulation_id, true, DATE '2026-03-04'"
    " FROM fund_assemblies WHERE status = 'VOTING'",
)

# O histórico da gestora na revisão anterior: (tabela, tabela da entidade, ordem das linhas)
_FUND_HISTORY: tuple[tuple[str, str, str], ...] = (
    ("fund_days", "venture_days", "day, nav, quotas"),
    ("fund_offer_sales", "venture_offer_sales", "id"),
    ("fund_issuances", "venture_issuances", "id"),
    ("fund_issuance_rights", "venture_issuance_rights", "issuance_id, player_id"),
    ("fund_buybacks", "venture_buybacks", "id"),
    ("fund_assemblies", "venture_assemblies", "id"),
    ("fund_assembly_votes", "venture_assembly_votes", "assembly_id, player_id"),
)

_VENTURE_COLUMNS = (
    "id",
    "simulation_id",
    "kind",
    "stock_id",
    "founder_player_id",
    "manager_player_id",
    "manager_since",
    "quotas",
    "maker_quotas",
    "maker_cash",
    "broken_on",
)

_FUND_TERMS_COLUMNS = (
    "previous_management_fee",
    "previous_performance_fee",
    "proposed_management_fee",
    "proposed_performance_fee",
    "previous_risk_type",
    "proposed_risk_type",
    "partner_fund_id",
    "absorbed",
    "merge_shortfall",
)


def _rows(url: URL, table: str, order: str) -> list[dict[str, object]]:
    engine = create_engine(url, poolclass=NullPool)
    try:
        with engine.connect() as connection:
            query = text(f"SELECT * FROM {table} ORDER BY {order}")  # noqa: S608
            return [dict(row) for row in connection.execute(query).mappings()]
    finally:
        engine.dispose()


def test_the_venture_tables_migration_moves_the_fund_data_and_brings_it_back(
    scratch_url: URL,
) -> None:
    """A parte comum da gestora vai para as tabelas `venture*`, os campos das pautas dela
    ficam em `fund_assembly_terms`, e a descida devolve cada linha como estava."""
    url = scratch_url.render_as_string(hide_password=False)
    config = alembic_config(url)
    command.upgrade(config, "c3a9f1d72b84")

    engine = create_engine(scratch_url, poolclass=NullPool)
    with engine.begin() as connection:
        for statement in _FUND_MATCH:
            connection.execute(text(statement))
    engine.dispose()

    funds = _rows(scratch_url, "funds", "id")
    history = {
        table: _rows(scratch_url, table, order) for table, _, order in _FUND_HISTORY
    }
    assert [len(rows) for rows in history.values()] == [4, 2, 2, 2, 1, 5, 1]

    command.upgrade(config, "head")

    assert _rows(scratch_url, "ventures", "id") == [
        {column: fund[column] for column in _VENTURE_COLUMNS} for fund in funds
    ]
    assert _rows(scratch_url, "funds", "id") == [
        {
            column: value
            for column, value in fund.items()
            if column in ("id", "simulation_id", "kind")
            or column not in _VENTURE_COLUMNS
        }
        for fund in funds
    ]

    # O histórico é o mesmo, com o dono em `venture_id` e sem os campos das pautas
    renamed = {"fund_id": "venture_id", "fee_payable": "payable"}
    for table, venture_table, order in _FUND_HISTORY:
        assert _rows(scratch_url, venture_table, order) == [
            {
                renamed.get(column, column): value
                for column, value in row.items()
                if column not in _FUND_TERMS_COLUMNS
            }
            for row in history[table]
        ], venture_table

    assert _rows(scratch_url, "fund_assembly_terms", "assembly_id") == [
        {
            "assembly_id": row["id"],
            "simulation_id": row["simulation_id"],
            "agenda": row["agenda"],
            **{column: row[column] for column in _FUND_TERMS_COLUMNS},
        }
        for row in history["fund_assemblies"]
        if row["agenda"] != "REPLACE_MANAGER"
    ]

    command.downgrade(config, "c3a9f1d72b84")

    assert _rows(scratch_url, "funds", "id") == funds
    for table, _, order in _FUND_HISTORY:
        assert _rows(scratch_url, table, order) == history[table], table


# O banco da Ana, com a ação dele na carteira do Beto, o extrato dos dois lados e a manchete
_BANK_MATCH: tuple[str, ...] = (
    'UPDATE simulations SET rules = \'{"bank_enabled": true, "bot_banks": 2}\'::jsonb',
    "INSERT INTO players (simulation_id, kind, client_id, starting_cash)"
    " SELECT id, 'BANK', gen_random_uuid(), 0 FROM simulations",
    "INSERT INTO stocks (ticker, name, asset_class, currency, origin, simulation_id)"
    " SELECT 'CCCC3', 'CCCC3', 'BANK', 'BRL', 'DOMESTIC', id FROM simulations",
    "INSERT INTO ventures (id, simulation_id, kind, stock_id, founder_player_id,"
    " manager_player_id, quotas)"
    " SELECT b.id, b.simulation_id, 'BANK', k.id, h.id, h.id, 1000"
    " FROM players b, stocks k, players h"
    " WHERE b.kind = 'BANK' AND k.ticker = 'CCCC3' AND h.color = 'chart-1'",
    "INSERT INTO banks (id, simulation_id, kind, plan, state)"
    " SELECT id, simulation_id, 'BANK', '{}'::jsonb, '{}'::jsonb FROM ventures"
    " WHERE kind = 'BANK'",
    "INSERT INTO event_cashflow (simulation_id, player_id, event_type, amount, event_date,"
    " stock_id, quantity)"
    " SELECT p.simulation_id, p.id, 'BANK_SUBSCRIPTION', 500, DATE '2026-03-02', k.id, 50"
    " FROM players p, stocks k WHERE p.color = 'chart-2' AND k.ticker = 'CCCC3'",
    "INSERT INTO event_cashflow (simulation_id, player_id, event_type, amount, event_date)"
    " SELECT simulation_id, id, 'BANK_FGC_PAYMENT', 300, DATE '2026-03-03'"
    " FROM players WHERE color = 'chart-2'",
    "INSERT INTO event_cashflow (simulation_id, player_id, event_type, amount, event_date)"
    " SELECT simulation_id, id, 'BANK_TAX', 40, DATE '2026-03-03'"
    " FROM players WHERE kind = 'BANK'",
    "INSERT INTO news (simulation_id, news_date, news_type, headline, party_abbrs)"
    " SELECT id, DATE '2026-03-03', 'BANK_RISK', 'Banco em risco', '{}' FROM simulations",
    "INSERT INTO snapshots (simulation_id, player_id, snapshot_date, total_cash,"
    " total_contribution, total_debt, total_fixed, equity_stock, equity_bank)"
    " SELECT simulation_id, id, DATE '2026-03-03', 100, 0, 0, 0, 200, 500"
    " FROM players WHERE color = 'chart-2'",
)


def test_the_bank_goes_down_and_leaves_the_cash_and_the_wealth_of_the_other_players(
    scratch_url: URL,
) -> None:
    """A conta do banco sai com o que é dela; a ação dele vira ação comum, e o caixa e o
    patrimônio de quem a comprou seguem iguais no schema antigo."""
    config = alembic_config(scratch_url.render_as_string(hide_password=False))
    command.upgrade(config, "c3a9f1d72b84")
    engine = create_engine(scratch_url, poolclass=NullPool)
    with engine.begin() as connection:
        for statement in _FUND_MATCH:
            connection.execute(text(statement))
    funds = _rows(scratch_url, "funds", "id")

    command.upgrade(config, "head")
    with engine.begin() as connection:
        for statement in _BANK_MATCH:
            connection.execute(text(statement))
    engine.dispose()

    command.downgrade(config, "c3a9f1d72b84")

    assert _rows(scratch_url, "funds", "id") == funds
    assert (
        _scalar(scratch_url, "SELECT string_agg(DISTINCT kind::text, ',') FROM players")
        == "FUND,HUMAN"
    )
    assert (
        _scalar(
            scratch_url,
            "SELECT string_agg(concat_ws(':', event_type, amount::int, stock_id, quantity),"
            " ',' ORDER BY id) FROM event_cashflow",
        )
        == "DEBUG_WITHDRAW:500,DEBUG_DEPOSIT:300"
    )
    assert (
        _scalar(
            scratch_url,
            "SELECT asset_class::text FROM stocks WHERE ticker = 'CCCC3'",
        )
        == "STOCK"
    )
    assert _scalar(scratch_url, "SELECT total_networth::int FROM snapshots") == 800
    assert _scalar(scratch_url, "SELECT rules::text FROM simulations") == "{}"
    assert _scalar(scratch_url, "SELECT count(*) FROM news") == 0

    # A partida que voltou à versão antiga sobe de novo
    command.upgrade(config, "head")


# A empresa da Ana, com a ação e a debênture dela na carteira do Beto, e um contrato
_COMPANY_MATCH: tuple[str, ...] = (
    "UPDATE simulations SET rules ="
    ' \'{"company_enabled": true, "bot_companies": 2}\'::jsonb',
    "INSERT INTO players (simulation_id, kind, client_id, starting_cash)"
    " SELECT id, 'COMPANY', gen_random_uuid(), 0 FROM simulations",
    "INSERT INTO stocks (ticker, name, asset_class, currency, origin, simulation_id)"
    " SELECT 'EEEE3', 'EEEE3', 'COMPANY', 'BRL', 'DOMESTIC', id FROM simulations",
    "INSERT INTO ventures (id, simulation_id, kind, stock_id, founder_player_id,"
    " manager_player_id, quotas)"
    " SELECT c.id, c.simulation_id, 'COMPANY', k.id, h.id, h.id, 1000"
    " FROM players c, stocks k, players h"
    " WHERE c.kind = 'COMPANY' AND k.ticker = 'EEEE3' AND h.color = 'chart-1'",
    "INSERT INTO companies (id, simulation_id, kind, sector, plan, state)"
    " SELECT id, simulation_id, 'COMPANY', 'RETAIL', '{}'::jsonb, '{}'::jsonb"
    " FROM ventures WHERE kind = 'COMPANY'",
    "INSERT INTO fixed_income_assets (simulation_id, asset_uuid, name, issuer,"
    " investment_type, rate_type, maturity_date, interest_rate)"
    " SELECT id, gen_random_uuid(), kind, 'EEEE3', kind::investment_type, 'CDI',"
    " DATE '2028-03-02', 0.015 FROM simulations,"
    " unnest(ARRAY['DEBENTURE', 'INCENTIVIZED_DEBENTURE']) AS kind",
    "INSERT INTO debentures (simulation_id, asset_id, company_id, kind, grade, volume,"
    " issued_on)"
    " SELECT a.simulation_id, a.id, c.id, 'COMMON', 'A', 1000, DATE '2026-03-02'"
    " FROM fixed_income_assets a, companies c WHERE a.investment_type = 'DEBENTURE'",
    "INSERT INTO event_cashflow (simulation_id, player_id, event_type, amount, event_date,"
    " stock_id, quantity)"
    " SELECT p.simulation_id, p.id, 'COMPANY_SUBSCRIPTION', 500, DATE '2026-03-02', k.id,"
    " 50 FROM players p, stocks k WHERE p.color = 'chart-2' AND k.ticker = 'EEEE3'",
    "INSERT INTO event_cashflow (simulation_id, player_id, event_type, amount, event_date)"
    " SELECT simulation_id, id, 'DEBENTURE_CLAIM_PAYMENT', 300, DATE '2026-03-03'"
    " FROM players WHERE color = 'chart-2'",
    "INSERT INTO news (simulation_id, news_date, news_type, headline, party_abbrs)"
    " SELECT id, DATE '2026-03-03', 'DEBENTURE_GRADE', 'Nota rebaixada', '{}'"
    " FROM simulations",
    "INSERT INTO snapshots (simulation_id, player_id, snapshot_date, total_cash,"
    " total_contribution, total_debt, total_fixed, equity_stock, equity_company)"
    " SELECT simulation_id, id, DATE '2026-03-03', 100, 0, 0, 0, 200, 500"
    " FROM players WHERE color = 'chart-2'",
)


def test_the_company_goes_down_and_leaves_the_cash_and_the_wealth_of_the_other_players(
    scratch_url: URL,
) -> None:
    """A conta da empresa sai com o que é dela; a ação vira ação comum, a debênture vira o
    título antigo de mesmo imposto, e o caixa e o patrimônio de quem comprou seguem iguais."""
    config = alembic_config(scratch_url.render_as_string(hide_password=False))
    command.upgrade(config, "c3a9f1d72b84")
    engine = create_engine(scratch_url, poolclass=NullPool)
    with engine.begin() as connection:
        for statement in _FUND_MATCH:
            connection.execute(text(statement))
    command.upgrade(config, "head")
    with engine.begin() as connection:
        for statement in _COMPANY_MATCH:
            connection.execute(text(statement))
        for code in ("first_company", "first_time_banker"):
            connection.execute(
                text(
                    "INSERT INTO achievements (user_id, code, unlocked_at, game_date)"
                    " SELECT id, CAST(:code AS achievement_code), now(), current_date"
                    " FROM users LIMIT 1"
                ),
                {"code": code},
            )
    engine.dispose()

    command.downgrade(config, "f2b6d8a41c39")

    assert (
        _scalar(scratch_url, "SELECT string_agg(DISTINCT kind::text, ',') FROM players")
        == "FUND,HUMAN"
    )
    assert (
        _scalar(
            scratch_url,
            "SELECT string_agg(concat_ws(':', event_type, amount::int, stock_id, quantity),"
            " ',' ORDER BY id) FROM event_cashflow",
        )
        == "DEBUG_WITHDRAW:500,DEBUG_DEPOSIT:300"
    )
    assert (
        _scalar(
            scratch_url,
            "SELECT string_agg(name || ':' || investment_type, ',' ORDER BY name)"
            " FROM fixed_income_assets WHERE issuer = 'EEEE3'",
        )
        == "DEBENTURE:CDB,INCENTIVIZED_DEBENTURE:LCI"
    )
    assert (
        _scalar(
            scratch_url,
            "SELECT asset_class::text FROM stocks WHERE ticker = 'EEEE3'",
        )
        == "STOCK"
    )
    assert _scalar(scratch_url, "SELECT total_networth::int FROM snapshots") == 800
    assert _scalar(scratch_url, "SELECT rules::text FROM simulations") == "{}"
    assert _scalar(scratch_url, "SELECT count(*) FROM news") == 0
    assert (
        _scalar(scratch_url, "SELECT string_agg(code::text, ',') FROM achievements")
        == "first_time_banker"
    )

    # A partida que voltou à versão antiga sobe de novo
    command.upgrade(config, "head")
