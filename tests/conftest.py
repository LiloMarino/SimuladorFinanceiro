from __future__ import annotations

import uuid
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

import pandas as pd
import pytest
from sqlalchemy import Connection, Engine, create_engine, text
from sqlalchemy.engine import URL, make_url
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool

from backend import config
from backend.core import repository
from backend.core.decorators import transactional_method
from backend.core.dto.events.base_event import BaseEventDTO
from backend.core.dto.sector import StockSegmentDTO
from backend.core.dto.user import UserDTO
from backend.core.enum import (
    AssetClass,
    DataOrigin,
    IndicatorSeries,
    PlayerGrouping,
    Profession,
)
from backend.core.metrics import metrics
from backend.core.migration import (
    copy_database,
    drop_databases,
    ensure_database,
    migrate,
)
from backend.core.models.models import Base, StockPriceHistory
from backend.core.repository.economic import IndicatorHistory
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.realtime_broker_manager import RealtimeBrokerManager
from backend.core.runtime.settings_manager import SettingsManager
from backend.core.runtime.simulation_manager import SimulationManager
from backend.core.runtime.user_manager import UserManager
from backend.core.utils.lazy_dict import LazyDict
from backend.features.import_data import announcement, importer_service
from backend.types import ClientID, Event, JSONValue
from tests.fakes import PLAYER_ID, USER_ID, client, simulation_settings
from tests.test_synthetic_series import build_history


class _SilentRealtimeBroker:
    def subscribed_clients(self, event: Event) -> set[ClientID]:
        return set()

    def remember_request(
        self, event: Event, client_id: ClientID, request: object
    ) -> None:
        pass

    def requests(self, event: Event) -> dict[ClientID, object]:
        return {}

    def notify(
        self, event: Event, payload: JSONValue, to: ClientID | None = None
    ) -> None:
        pass


@pytest.fixture
def captured_events(monkeypatch: pytest.MonkeyPatch) -> list[BaseEventDTO]:
    """
    Isola o domínio dos singletons: realtime mudo, todo cliente é o usuário
    `USER_ID` com a carteira `PLAYER_ID` (sem cadastro carregado) e os eventos que iriam ao banco ficam na
    lista devolvida.
    """
    events: list[BaseEventDTO] = []
    monkeypatch.setattr(EventManager, "push_event", events.append)
    monkeypatch.setattr(UserManager, "get_user", lambda _: None)
    monkeypatch.setattr(UserManager, "get_player", lambda _: None)
    monkeypatch.setattr(UserManager, "get_user_id", lambda _: USER_ID)
    monkeypatch.setattr(UserManager, "get_player_id", lambda _: PLAYER_ID)
    monkeypatch.setattr(
        RealtimeBrokerManager, "get_broker", lambda: _SilentRealtimeBroker()
    )
    return events


type SetIndicator = Callable[[IndicatorSeries, dict[date, Decimal]], None]


@pytest.fixture
def indicators(monkeypatch: pytest.MonkeyPatch) -> SetIndicator:
    """
    Séries de indicadores em memória no lugar do banco: `indicators(série, valores)`
    define uma série; as não definidas ficam vazias.
    """
    histories: dict[IndicatorSeries, IndicatorHistory] = {}
    monkeypatch.setattr(
        repository.economic,
        "get_history",
        lambda series, _simulation_id=None, *, stored=False: histories.get(
            series, IndicatorHistory([], {})
        ),
    )

    def _set(series: IndicatorSeries, values: dict[date, Decimal]) -> None:
        histories[series] = IndicatorHistory(sorted(values), values)

    return _set


def _scratch_url(server: URL) -> URL:
    return server.set(database=f"simfin_test_{uuid.uuid4().hex[:8]}")


@pytest.fixture(scope="session")
def pg_server() -> URL:
    """O servidor do .env; cada teste e cada modelo ganha um banco próprio nele."""
    if not config.env.postgres_url:
        pytest.skip("POSTGRES_DATABASE_URL não configurada")
    return make_url(config.env.postgres_url)


@pytest.fixture(scope="session")
def migrated_template(pg_server: URL) -> Iterator[URL]:
    """Banco no head, migrado uma vez por sessão; os testes recebem cópias dele."""
    url = pg_server.set(database=f"simfin_tpl_{uuid.uuid4().hex[:8]}")
    try:
        ensure_database(url)
    except OperationalError:
        pytest.skip("PostgreSQL indisponível")
    try:
        migrate(url.render_as_string(hide_password=False))
        # Os ids de jogador começam longe dos de usuário: trocar um pelo outro falha em vez de passar calado
        engine = create_engine(url, poolclass=NullPool)
        with engine.begin() as connection:
            connection.execute(
                text("ALTER TABLE players ALTER COLUMN id RESTART WITH 100001")
            )
            _skip_the_wal(connection)
        engine.dispose()
        yield url
    finally:
        drop_databases(url, [str(url.database)])


def _skip_the_wal(connection: Connection) -> None:
    """
    As tabelas passam a UNLOGGED, e as cópias herdam: o servidor grava no disco só o que
    não cabe na memória, sem o WAL, que serve para recuperar o banco depois de uma queda.
    Uma tabela só muda depois de todas as que apontam para ela, por isso dos filhos para os pais.
    """
    existing = set(
        connection.execute(
            text("SELECT tablename FROM pg_tables WHERE schemaname = 'public'")
        ).scalars()
    )
    for table in reversed(Base.metadata.sorted_tables):
        if table.name in existing:
            connection.execute(text(f'ALTER TABLE "{table.name}" SET UNLOGGED'))


@pytest.fixture(scope="session")
def market_template(pg_server: URL, migrated_template: URL) -> Iterator[URL]:
    """
    O histórico sintético de 2000 a 2004 gravado como real, com os ativos
    classificados, montado uma vez por sessão sobre uma cópia do banco migrado.
    """
    url = pg_server.set(database=f"simfin_mkt_{uuid.uuid4().hex[:8]}")
    copy_database(migrated_template, str(url.database))
    engine = create_engine(url, poolclass=NullPool)
    factory = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    try:
        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(transactional_method, "get_session_factory", lambda: factory)
            _store_market()
        engine.dispose()
        yield url
    finally:
        engine.dispose()
        drop_databases(url, [str(url.database)])


def _store_market() -> None:
    history = build_history()
    for ticker, asset in history.assets.items():
        stock = repository.stock.add_stock(ticker, ticker, AssetClass.STOCK)
        repository.stock.classify(
            ticker,
            StockSegmentDTO(sector=asset.sector or "", segment=asset.segment or ""),
        )
        repository.stock.save_real_prices(
            stock.id,
            [
                StockPriceHistory(
                    stock_id=stock.id,
                    price_date=day,
                    open=open_,
                    high=high,
                    low=low,
                    close=close,
                    volume=int(volume),
                    origin=DataOrigin.REAL.value,
                )
                for day, (open_, high, low, close, volume) in zip(
                    _days_of(asset.bars), asset.bars.to_numpy(dtype=float), strict=True
                )
            ],
        )
    for series, values in history.indicators.items():
        repository.economic.save_history(
            series,
            [
                (day, Decimal(str(round(value, 8))))
                for day, value in zip(
                    _days_of(values), values.to_numpy(dtype=float), strict=True
                )
            ],
        )


@dataclass(frozen=True)
class WorkingCopy:
    """
    Cópia do modelo que serve a sessão inteira e volta ao estado do modelo depois de
    cada teste. Um gatilho por tabela anota em `_seed.dirty` onde o teste escreveu e
    se só inseriu. A tabela que só recebeu linhas perde as novas; a que teve linha
    alterada ou apagada é esvaziada e regravada junto com as que apontam para ela.
    """

    engine: Engine
    tables: tuple[str, ...]
    seeded: frozenset[str]
    keys: dict[str, tuple[str, ...]]
    referenced_by: dict[str, frozenset[str]]
    sequences: tuple[tuple[str, int, bool], ...]

    def reset(self) -> None:
        with self.engine.begin() as connection:
            # Conexão ociosa no pool não segura trava e segue viva para o próximo
            # teste; a que um teste deixou no meio de uma transação cai.
            stuck = connection.execute(
                text(
                    "SELECT count(pg_terminate_backend(pid)) FROM pg_stat_activity "
                    "WHERE datname = current_database() AND pid <> pg_backend_pid() "
                    "AND state <> 'idle'"
                )
            ).scalar()
            dirty: dict[str, bool] = {
                name: rewritten
                for name, rewritten in connection.execute(
                    text("SELECT name, rewritten FROM _seed.dirty")
                )
            }
            if dirty:
                self._restore(connection, dirty)
        if stuck:
            self.engine.dispose()

    def _with_dependents(self, dirty: set[str]) -> list[str]:
        """As tabelas sujas e, por chave estrangeira, todas as que apontam para elas."""
        pending, closure = list(dirty), set(dirty)
        while pending:
            for child in self.referenced_by.get(pending.pop(), frozenset()):
                if child not in closure:
                    closure.add(child)
                    pending.append(child)
        return [table for table in self.tables if table in closure]

    def _restore(self, connection: Connection, dirty: dict[str, bool]) -> None:
        # Tabela com linhas do modelo e sem chave primária não separa as novas das
        # antigas: volta inteira.
        rewritten = self._with_dependents(
            {
                table
                for table, changed in dirty.items()
                if changed or (table in self.seeded and table not in self.keys)
            }
        )
        if rewritten:
            # A lista já fecha as chaves estrangeiras e esvazia dos filhos para os pais.
            # O DELETE mantém os arquivos da tabela; o TRUNCATE cria arquivos novos a
            # cada teste, e o checkpoint que o DROP DATABASE força espera o fsync de
            # cada um deles, milhares por rodada.
            for table in reversed(rewritten):
                connection.execute(text(f'DELETE FROM "{table}"'))  # noqa: S608
            # As linhas voltam na ordem das chaves estrangeiras e com os ids
            # originais, inclusive nas colunas de identidade.
            for table in rewritten:
                if table in self.seeded:
                    seed = (
                        f'INSERT INTO "{table}" OVERRIDING SYSTEM VALUE '  # noqa: S608
                        f'SELECT * FROM _seed."{table}"'
                    )
                    connection.execute(text(seed))
        # As linhas novas saem dos filhos para os pais, depois da regravação: uma
        # tabela regravada já não aponta para linha nova de outra.
        for table in reversed(self.tables):
            if table not in dirty or table in rewritten:
                continue
            if table in self.seeded:
                key = ", ".join(f'"{column}"' for column in self.keys[table])
                appended = (
                    f'DELETE FROM "{table}" WHERE ({key}) NOT IN '  # noqa: S608
                    f'(SELECT {key} FROM _seed."{table}")'
                )
            else:
                appended = f'DELETE FROM "{table}"'  # noqa: S608
            connection.execute(text(appended))
        for sequence, last_value, is_called in self.sequences:
            connection.execute(
                text("SELECT setval(:sequence, :value, :called)"),
                {"sequence": f'"{sequence}"', "value": last_value, "called": is_called},
            )
        # O próprio reset dispara os gatilhos; a anotação zera por último.
        connection.execute(text("DELETE FROM _seed.dirty"))


def _working_copy_of(template: URL, server: URL) -> Iterator[WorkingCopy]:
    """
    Copia o modelo uma vez e guarda, num schema à parte, as linhas que ele já traz,
    a posição de cada sequência e as chaves estrangeiras entre as tabelas. Cada
    tabela ganha o gatilho que anota as escritas.
    """
    url = _scratch_url(server)
    copy_database(template, str(url.database))
    engine = create_engine(url)
    try:
        with engine.begin() as connection:
            existing = set(
                connection.execute(
                    text(
                        "SELECT tablename FROM pg_tables WHERE schemaname = 'public' "
                        "AND tablename <> 'alembic_version'"
                    )
                ).scalars()
            )
            ordered = [
                t.name for t in Base.metadata.sorted_tables if t.name in existing
            ]
            tables = tuple(ordered + sorted(existing - set(ordered)))
            connection.execute(text("CREATE SCHEMA _seed"))
            seeded: set[str] = set()
            for table in tables:
                has_rows = f'SELECT EXISTS (SELECT 1 FROM "{table}")'  # noqa: S608
                if connection.execute(text(has_rows)).scalar():
                    connection.execute(
                        text(
                            f'CREATE UNLOGGED TABLE _seed."{table}" AS TABLE "{table}"'
                        )
                    )
                    seeded.add(table)
            referenced_by: dict[str, set[str]] = {}
            for child, parent in connection.execute(
                text(
                    "SELECT child.relname, parent.relname FROM pg_constraint fk "
                    "JOIN pg_class child ON child.oid = fk.conrelid "
                    "JOIN pg_class parent ON parent.oid = fk.confrelid "
                    "WHERE fk.contype = 'f' AND fk.connamespace = 'public'::regnamespace"
                )
            ):
                referenced_by.setdefault(parent, set()).add(child)
            keys = {
                table: tuple(columns)
                for table, columns in connection.execute(
                    text(
                        "SELECT c.relname, array_agg(a.attname ORDER BY a.attnum) "
                        "FROM pg_index i JOIN pg_class c ON c.oid = i.indrelid "
                        "JOIN pg_attribute a ON a.attrelid = c.oid "
                        "AND a.attnum = ANY(i.indkey) "
                        "WHERE i.indisprimary AND c.relnamespace = 'public'::regnamespace "
                        "GROUP BY c.relname"
                    )
                )
            }
            sequences = tuple(
                (name, int(value), bool(called))
                for name, value, called in connection.execute(
                    text(
                        "SELECT sequencename, coalesce(last_value, start_value), "
                        "last_value IS NOT NULL FROM pg_sequences WHERE schemaname = 'public'"
                    )
                )
            )
            _install_dirty_triggers(connection, tables)
        yield WorkingCopy(
            engine,
            tables,
            frozenset(seeded),
            keys,
            {parent: frozenset(children) for parent, children in referenced_by.items()},
            sequences,
        )
    finally:
        engine.dispose()
        drop_databases(url, [str(url.database)])


def _install_dirty_triggers(connection: Connection, tables: tuple[str, ...]) -> None:
    connection.execute(
        text(
            "CREATE UNLOGGED TABLE _seed.dirty (name text PRIMARY KEY, rewritten boolean NOT NULL)"
        )
    )
    # O upsert dispara o gatilho de INSERT e o de UPDATE, e conta como alteração
    connection.execute(
        text(
            "CREATE FUNCTION _seed.mark_dirty() RETURNS trigger "
            "LANGUAGE plpgsql AS $$ BEGIN "
            "INSERT INTO _seed.dirty VALUES (TG_TABLE_NAME, TG_OP <> 'INSERT') "
            "ON CONFLICT (name) DO UPDATE SET rewritten = true "
            "WHERE excluded.rewritten AND NOT _seed.dirty.rewritten; "
            "RETURN NULL; END $$"
        )
    )
    for table in tables:
        connection.execute(
            text(
                f'CREATE TRIGGER mark_dirty AFTER INSERT OR UPDATE OR DELETE OR TRUNCATE ON "{table}" '
                f"FOR EACH STATEMENT EXECUTE FUNCTION _seed.mark_dirty()"
            )
        )


class UnservedDatabaseError(RuntimeError):
    pass


@pytest.fixture(autouse=True)
def database_only_through_fixture(monkeypatch: pytest.MonkeyPatch) -> None:
    """
    O teste chega ao banco só pela fixture `database` ou `market`, que o servem com um
    banco próprio no head. O banco do .env é diferente em cada máquina: no CI ele nasce
    vazio, e o teste que dependesse dele passaria numa máquina e falharia na outra.
    """

    def _unserved() -> sessionmaker:
        raise UnservedDatabaseError(
            "O teste consultou o banco sem pedir a fixture `database` ou `market`: "
            "peça uma delas ou substitua a consulta do repositório."
        )

    monkeypatch.setattr(transactional_method, "get_session_factory", _unserved)


def _serve(copy: WorkingCopy, monkeypatch: pytest.MonkeyPatch) -> Iterator[Engine]:
    """A cópia de trabalho serve aos repositórios no lugar do .env e volta ao modelo no fim."""
    factory = sessionmaker(bind=copy.engine, autocommit=False, autoflush=False)
    monkeypatch.setattr(transactional_method, "get_session_factory", lambda: factory)
    try:
        yield copy.engine
    finally:
        copy.reset()


@pytest.fixture(scope="session")
def migrated_copy(pg_server: URL, migrated_template: URL) -> Iterator[WorkingCopy]:
    yield from _working_copy_of(migrated_template, pg_server)


@pytest.fixture(scope="session")
def market_copy(pg_server: URL, market_template: URL) -> Iterator[WorkingCopy]:
    yield from _working_copy_of(market_template, pg_server)


@pytest.fixture
def database(
    migrated_copy: WorkingCopy, monkeypatch: pytest.MonkeyPatch
) -> Iterator[Engine]:
    """Banco no head, servindo aos repositórios no lugar do .env."""
    yield from _serve(migrated_copy, monkeypatch)


@pytest.fixture
def market(
    market_copy: WorkingCopy, monkeypatch: pytest.MonkeyPatch
) -> Iterator[Engine]:
    """Banco com o histórico sintético já gravado."""
    yield from _serve(market_copy, monkeypatch)


def _days_of(data: pd.Series | pd.DataFrame) -> list[date]:
    return data.index.to_numpy().astype("datetime64[D]").tolist()


type Join = Callable[[str], UserDTO]


@pytest.fixture(autouse=True)
def remembered_professions(monkeypatch: pytest.MonkeyPatch) -> dict[int, Profession]:
    """O perfil em memória: entrar na sala lê a profissão e o partido dele, e escolher uma profissão grava os dois."""
    stored: dict[int, Profession] = {}
    monkeypatch.setattr(repository.settings, "get_profession", stored.get)
    monkeypatch.setattr(
        repository.settings,
        "set_profession",
        lambda user_id, p: stored.update({user_id: p}),
    )
    parties: dict[int, str | None] = {}
    monkeypatch.setattr(repository.settings, "get_party_choice", parties.get)
    monkeypatch.setattr(
        repository.settings,
        "set_party_choice",
        lambda user_id, party: parties.update({user_id: party}),
    )
    return stored


@pytest.fixture(autouse=True)
def isolated_economy_adjustments(monkeypatch: pytest.MonkeyPatch) -> None:
    """Cada teste começa sem camada de economia registrada: o preço e os indicadores são os da base."""
    monkeypatch.setattr(repository.economic, "_adjustments", {})


@pytest.fixture(autouse=True)
def isolated_economy_histories(monkeypatch: pytest.MonkeyPatch) -> None:
    """Cada teste começa sem séries em memória: o banco de teste reaproveita os ids de partida, e a série lida com o id de um teste não vale para o de outro."""
    monkeypatch.setattr(repository.economic, "_histories", {})
    monkeypatch.setattr(repository.economic, "_adjusted", {})


@pytest.fixture(autouse=True)
def isolated_player_colors(monkeypatch: pytest.MonkeyPatch) -> None:
    """Cada teste começa sem cores de partida em memória: o banco de teste reaproveita os ids."""
    monkeypatch.setattr(repository.player, "_colors", {})


@pytest.fixture(autouse=True)
def idle_metrics(monkeypatch: pytest.MonkeyPatch) -> None:
    """Cada teste começa sem medir desempenho: montar o app com o modo debug do config.toml liga a coleta no processo inteiro."""
    monkeypatch.setattr(metrics, "enabled", False)


@pytest.fixture(autouse=True)
def silent_import_notice(monkeypatch: pytest.MonkeyPatch) -> None:
    """O aviso da Central de dados não tem sala a quem chegar; quem confere o aviso troca este por um coletor."""
    monkeypatch.setattr(announcement, "notify", lambda *_a, **_k: None)


@pytest.fixture(autouse=True)
def offline_yfinance_profile(monkeypatch: pytest.MonkeyPatch) -> None:
    """O perfil do yfinance chega offline: o teste que precisa da resposta troca este `Ticker` pelo dele."""

    class OfflineTicker:
        def __init__(self, _symbol: str) -> None:
            pass

        @property
        def info(self) -> dict[str, object]:
            raise ConnectionError("yfinance indisponível nos testes")

    monkeypatch.setattr(importer_service.yf, "Ticker", OfflineTicker)


@pytest.fixture
def isolated_user_cache(monkeypatch: pytest.MonkeyPatch) -> None:
    """Cache de usuários só do teste, vazio e com o mesmo carregador."""
    monkeypatch.setattr(
        UserManager,
        "_client_user_cache",
        LazyDict(UserManager._client_user_cache._loader),
    )


@pytest.fixture
def team_room(monkeypatch: pytest.MonkeyPatch, isolated_user_cache: None) -> Join:
    """Sala vazia, em equipes e sem partida; `join("Ana")` conecta um jogador."""
    monkeypatch.setattr(UserManager, "_active_players", {})
    monkeypatch.setattr(UserManager, "_roles", {})
    monkeypatch.setattr(UserManager, "_colors", {})
    monkeypatch.setattr(UserManager, "_saved_colors", {})
    monkeypatch.setattr(UserManager, "_teams", {})
    monkeypatch.setattr(UserManager, "_saved_teams", {})
    monkeypatch.setattr(UserManager, "_professions", {})
    monkeypatch.setattr(UserManager, "_saved_professions", {})
    monkeypatch.setattr(UserManager, "_parties", {})
    monkeypatch.setattr(UserManager, "_saved_parties", {})
    monkeypatch.setattr(UserManager, "_activities", {})
    monkeypatch.setattr(UserManager, "_bots", {})
    monkeypatch.setattr(UserManager, "_parked_bots", {})
    monkeypatch.setattr(SimulationManager, "_active_simulation", None)
    monkeypatch.setattr(SimulationManager, "_simulation_id", None)
    monkeypatch.setattr(
        SettingsManager, "_settings", simulation_settings(PlayerGrouping.TEAMS)
    )
    monkeypatch.setattr(SettingsManager, "_selected_simulation_id", None)
    # Equipes exercitam as regras em memória; a persistência tem cobertura própria.
    monkeypatch.setattr(repository.last_simulation_settings, "save", lambda _: None)
    monkeypatch.setattr(
        RealtimeBrokerManager, "get_broker", lambda: _SilentRealtimeBroker()
    )
    users: dict[str, UserDTO] = {}

    def _join(nickname: str) -> UserDTO:
        user = users.setdefault(
            nickname,
            UserDTO(id=len(users) + 1, client_id=client(nickname), nickname=nickname),
        )
        UserManager._client_user_cache[user.client_id] = user
        UserManager.player_auth(user.client_id)
        return user

    return _join
