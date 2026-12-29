"""
Simulador Financeiro - Código-fonte principal

Copyright (C) 2025 Murilo Marino

Este programa é software livre: você pode redistribuí-lo e/ou modificá-lo
sob os termos da Licença Pública Geral GNU publicada pela Free Software Foundation,
na versão 3 da licença, ou (a seu critério) qualquer versão posterior.

Este programa é distribuído na esperança de que seja útil,
mas SEM NENHUMA GARANTIA; sem mesmo a garantia implícita de
COMERCIALIZAÇÃO ou ADEQUAÇÃO A UM DETERMINADO PROPÓSITO.
Consulte a Licença Pública Geral GNU para mais detalhes.

Você deve ter recebido uma cópia da Licença Pública Geral GNU
junto com este programa. Caso não, veja <https://www.gnu.org/licenses/>.
"""

import argparse
import multiprocessing

from backend import config
from backend.config.paths import app_files_dir
from backend.core.logger import TERMINAL, setup_logging
from backend.core.version import get_version
from backend.routes.tags import add_tag_groups, openapi_tags

# O modo debug se decide no boot: `--debug` força o que o config.toml deixou desligado
if __name__ == "__main__":
    # No executável, o processo filho de uma rodada de futuros nasce daqui e segue como
    # filho em vez de subir um segundo app
    multiprocessing.freeze_support()
    _parser = argparse.ArgumentParser(description="Simulador Financeiro")
    _parser.add_argument(
        "--debug",
        action="store_true",
        help="liga o modo debug (equivale a [debug] enabled = true no config.toml)",
    )
    if _parser.parse_args().debug:
        config.toml.debug.enabled = True

# Os processos de uma rodada de futuros reimportam este módulo, e os arquivos de log
# são do processo do app
if multiprocessing.current_process().name == "MainProcess":
    setup_logging(
        version=get_version(),
        debug=config.toml.debug.enabled,
        sql=config.toml.debug.sql,
        logs_path=app_files_dir() / config.toml.logging.logs_path,
    )
# O setup de logging vem antes dos imports para capturar os logs de importação

import asyncio
import logging
import sys
import warnings
import webbrowser
from contextlib import asynccontextmanager
from threading import Thread, Timer
from typing import NoReturn

import socketio  # pyright: ignore[reportMissingTypeStubs]
import uvicorn
from fastapi import FastAPI

from backend.core.body_limit import BodyLimitMiddleware
from backend.core.database import get_engine
from backend.core.embedded_postgres import EmbeddedPostgresError, resolve_database_url
from backend.core.known_hosts import KnownHostMiddleware
from backend.core.metrics import MetricsMiddleware, metrics
from backend.core.migration import MigrationError, migrate
from backend.core.profiling import profile_routes
from backend.core.runtime.realtime_broker_manager import RealtimeBrokerManager
from backend.core.version import get_version
from backend.features.backtest.monte_carlo import delete_leftover_drafts
from backend.features.import_data.indicators import refresh_indicators
from backend.features.realtime.ws_broker import SocketBroker
from backend.features.realtime.ws_handlers import register_ws_handlers
from backend.features.simulation.simulation_loop import simulation_controller
from backend.features.tunnel.tunnel_manager import tunnel_manager
from backend.routes import register_routes

logger = logging.getLogger("backend.main")

# O yfinance ainda chama o `inplace` do pandas, e o aviso sairia a cada download; o
# filtro vale só para o código do yfinance, e os avisos do nosso código seguem visíveis.
warnings.filterwarnings(
    "ignore", message=r"The inplace keyword", module=r"yfinance(\.|$)"
)

LOCAL_URL = f"http://localhost:{config.toml.server.port}"

if config.toml.debug.enabled:
    logger.info(
        "Modo debug ligado: detalhes do app nos arquivos de log%s e ferramentas de "
        "diagnóstico no front.",
        " (com SQL em database.log)" if config.toml.debug.sql else "",
        extra=TERMINAL,
    )


# ---------------------------------------------------------------------
# Lifespan
# ---------------------------------------------------------------------


@asynccontextmanager
async def lifespan(app: FastAPI):
    engine = get_engine()
    backend = engine.url.get_backend_name()
    logger.info(
        "Banco de dados em uso: %s (%s)", backend.upper(), engine.url, extra=TERMINAL
    )

    # --------------------------------------------------
    # Convite da rede local
    # --------------------------------------------------
    tunnel_manager.detect_lan()

    # --------------------------------------------------
    # 🔌 Vincula o event loop ao broker WS
    # --------------------------------------------------
    try:
        broker = RealtimeBrokerManager.get_broker()
        if isinstance(broker, SocketBroker):
            broker.bind_event_loop(asyncio.get_running_loop())
            logger.debug("Event loop vinculado ao SocketBroker.")
    except Exception as e:  # noqa: BLE001
        logger.warning("Não foi possível vincular o event loop ao SocketBroker: %s", e)

    # --------------------------------------------------
    # Partidas de rascunho de uma rodada interrompida
    # --------------------------------------------------
    delete_leftover_drafts()

    # --------------------------------------------------
    # Indicadores econômicos: o boot segue sem esperar a rede
    # --------------------------------------------------
    Thread(target=refresh_indicators, name="indicators-refresh", daemon=True).start()

    logger.info("Acesse localmente: %s", LOCAL_URL, extra=TERMINAL)
    yield

    # --------------------------------------------------
    # Shutdown
    # --------------------------------------------------
    simulation_controller.shutdown()
    await tunnel_manager.stop()
    logger.info("Aplicação finalizada.", extra=TERMINAL)


# ---------------------------------------------------------------------
# Criação da aplicação
# ---------------------------------------------------------------------


def create_api() -> FastAPI:
    """As rotas HTTP; o `create_app` acrescenta o canal de tempo real por cima."""
    app = FastAPI(
        title="Simulador Financeiro",
        version=get_version(),
        lifespan=lifespan,
        openapi_tags=openapi_tags(),
    )
    add_tag_groups(app)

    register_routes(app)
    app.add_middleware(BodyLimitMiddleware)

    # O painel de desempenho só mede com o debug ligado; fora dele nem há middleware.
    # Por último, para ficar por fora de tudo.
    if config.toml.debug.enabled:
        metrics.enabled = True
        profile_routes(app)
        app.add_middleware(MetricsMiddleware)

    return app


def create_app():
    app = create_api()

    # ------------------------------------------------------------
    # 🔌 WebSocket (Socket.IO)
    # ------------------------------------------------------------
    # Sem origens extras, o Socket.IO só aceita a página servida pelo mesmo endereço
    sio = socketio.AsyncServer(async_mode="asgi")

    register_ws_handlers(sio)
    RealtimeBrokerManager.set_broker(SocketBroker(sio))

    return KnownHostMiddleware(socketio.ASGIApp(sio, other_asgi_app=app))


# ---------------------------------------------------------------------
# Entry point (equivalente ao socketio.run / app.run)
# ---------------------------------------------------------------------


def serve() -> None:
    """Sobe o app e só volta quando ele é encerrado."""
    # O app sobe com o banco já no head das migrations
    migrate(resolve_database_url())

    asgi_app = create_app()

    # O executável serve o front buildado; em dev o front é o do Vite
    if getattr(sys, "frozen", False):
        logger.info("Configurações e logs em %s", app_files_dir(), extra=TERMINAL)
        logger.debug("Abrindo o navegador em %s", LOCAL_URL)
        Timer(1.0, lambda: webbrowser.open(LOCAL_URL)).start()

    # Os loggers do uvicorn sobem para o raiz: o servidor escreve nos mesmos arquivos
    uvicorn.run(
        asgi_app,
        host="0.0.0.0",  # noqa: S104
        port=config.toml.server.port,
        reload=False,
        log_config=None,
        # Atrás de um túnel ou proxy deste computador, `request.client` é o endereço que ele
        # manda no X-Forwarded-For: é por ele que o apelido do host se recusa a quem vem de fora
        proxy_headers=True,
        forwarded_allow_ips="127.0.0.1",
    )


def _close_with_error(code: str | int) -> NoReturn:
    """A janela do executável fecha com o processo: ela espera o Enter para o erro ser lido."""
    if getattr(sys, "frozen", False):
        input("Pressione Enter para fechar.")
    sys.exit(code)


def run() -> None:
    """Roda o app; todo erro que o derruba fica no log e no terminal."""
    try:
        serve()
    except (MigrationError, EmbeddedPostgresError) as error:
        logger.critical(error)
        _close_with_error(1)
    except SystemExit as stop:
        # O uvicorn registra a própria falha (porta ocupada) e sai com um código de erro
        if stop.code:
            _close_with_error(stop.code)
        raise
    except Exception:
        logger.critical("O app parou por um erro inesperado", exc_info=True)
        _close_with_error(1)


if __name__ == "__main__":
    run()
