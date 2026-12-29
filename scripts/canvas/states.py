"""
Receitas de estado: cada uma leva o app até uma tela ou estado que o canvas desenha.

O palco da skill de canvas carrega este arquivo: `app()` sobe o app e devolve a URL, e
`STATES` liga o nome do estado à função que leva a página até ele. A mesma receita serve
para trazer a tela ao canvas e para conferir a tela implementada contra o board.

O app é o da demonstração (`scripts/demo/`): o front buildado do código atual, sobre uma
cópia descartável do banco-base, semeado com as cotações fixas da demo. Toda rodada
parte do mesmo dado.
"""

import json
import math
import os
import re
import time
from collections.abc import Callable, Generator
from contextlib import contextmanager
from datetime import date, timedelta
from decimal import Decimal
from typing import Any, NamedTuple
from urllib.parse import parse_qs, urljoin, urlparse

from playwright.sync_api import (
    Locator,
    Page,
    Playwright,
    Route,
    WebSocketRoute,
    expect,
    sync_playwright,
)

from backend.core.utils import PROJECT_ROOT
from scripts.demo.__main__ import host_api, import_stocks, missing_indicators
from scripts.demo.server import (
    base_database_url,
    build_frontend,
    demo_server,
    demo_settings,
    recording_database,
)
from scripts.demo.steps import NEWS_SEEN, sidebar

WORK_DIR = PROJECT_ROOT / "build" / "canvas"
# O conteúdo da página, dentro da casca (menu e topbar): é o que o port copia para o canvas
CONTENT = "main main"


@contextmanager
def app() -> Generator[str]:
    build_frontend()
    # O banco-base recebe as cotações antes da cópia: o backend o cria na primeira subida
    with (
        demo_server(WORK_DIR, base_database_url()) as app_url,
        sync_playwright() as playwright,
    ):
        seed_base(playwright, app_url)
    with (
        recording_database() as database_url,
        demo_server(WORK_DIR, database_url) as app_url,
    ):
        yield app_url


def seed_base(playwright: Playwright, base_url: str) -> None:
    """
    As cotações vêm dos CSVs da demo. Cada indicador que falta é pedido à fonte uma vez
    por rodada; o que a fonte não entrega sai nomeado, e o estado que depende dele mostra
    a falta na tela.
    """
    with host_api(playwright, base_url) as api:
        import_stocks(api)
        for series in missing_indicators(api):
            response = api.post(
                f"/api/import-assets/indicators/{series}", timeout=180_000
            )
            if not response.ok:
                print(
                    f"aviso: o indicador {series} não veio da fonte; o banco segue sem ele"
                )


def open_login(page: Page, *, news_seen: bool = True) -> None:
    """A tela de entrada. O navegador já viu as novidades da versão, e o lobby sai sem a faixa."""
    if news_seen:
        page.add_init_script(NEWS_SEEN)
    page.goto("/login")


def start_match(page: Page) -> None:
    """Entra com o nickname do host até a Carteira da simulação: a nova, ou a que já está aberta."""
    open_login(page)
    page.get_by_label("Seu nickname").fill(demo_settings()["host"]["nickname"])
    page.get_by_role("button", name="Entrar").click()
    # Com o app mantido de pé entre rodadas, a conta do host já existe: o login pede a
    # confirmação e leva direto à simulação aberta
    returning = page.get_by_role("button", name="Sou eu, entrar")
    new_match = page.get_by_role("button", name="Iniciar nova simulação")
    portfolio = page.get_by_role("heading", name="Carteira")
    returning.or_(new_match).first.wait_for()
    if returning.is_visible():
        returning.click()
    new_match.or_(portfolio).first.wait_for()
    if new_match.is_visible():
        new_match.click()
    portfolio.wait_for()


def dismiss_topic(page: Page) -> None:
    """O cartão "Tópico sobre esta tela" abre na primeira visita e flutua sobre o conteúdo: a tela é retratada sem ele."""
    # Cada "Agora não" responde um tópico, e o próximo tópico da tela abre no lugar dele
    nudge = page.get_by_role("dialog", name="Tópico sobre esta tela")
    while nudge.is_visible():
        title = nudge.locator("b").inner_text()
        nudge.get_by_role("button", name="Agora não").click()
        expect(nudge.filter(has=page.get_by_text(title, exact=True))).to_be_hidden()


def stocks_list(page: Page) -> None:
    """Renda variável: a lista de ações da simulação."""
    start_match(page)
    sidebar(page, "Renda variável").click()
    page.get_by_role("row", name=re.compile(r"^PETR4")).wait_for()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def stocks_list_filtered(page: Page) -> None:
    """Renda variável: a lista filtrada por Ações e pelo primeiro setor da base, escolhidos na coluna de filtros."""
    stocks_list(page)
    page.get_by_role("button", name=re.compile(r"^Ações"), pressed=False).click()
    page.get_by_role("combobox", name="Filtrar por setor").click()
    # A primeira opção é "Todos os setores"; a seguinte é o primeiro setor
    page.get_by_role("option").nth(1).click()
    page.get_by_role("button", name=re.compile(r"^Limpar filtros")).wait_for()


def portfolio_empty(page: Page) -> None:
    """Carteira sem posição nenhuma: tudo em caixa."""
    start_match(page)
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def stock_detail(page: Page) -> None:
    """Detalhe de uma ação (PETR4), com o gráfico de preço."""
    stocks_list(page)
    page.get_by_role("row", name=re.compile(r"^PETR4")).click()
    page.get_by_role("heading", name=re.compile("PETR4")).first.wait_for()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def stock_chart_news(page: Page) -> None:
    """
    Gráfico da PETR4 com selos de notícia (alta, queda e um pregão com quatro manchetes) e o
    cursor sobre esse pregão, com a caixa das manchetes aberta. Dado forjado: as manchetes
    da rota do ativo, nos pregões do histórico da própria PETR4.
    """
    stock_detail(page)
    history = page.request.get(urljoin(page.url, "/api/variable-income/PETR4")).json()[
        "history"
    ]
    assert len(history) >= 20, "o histórico da PETR4 é curto para as manchetes"

    def headline(back: int, text: str, change: float | None, number: int) -> dict:
        return {
            "id": number,
            "news_date": history[-back]["price_date"],
            "news_type": "STRONG_MOVE",
            "headline": text,
            "dek": None,
            "tickers": ["PETR4"],
            "party_abbrs": [],
            "change_pct": change,
        }

    forged = [
        headline(15, "Petrobras sobe 4,1%", 4.1, 1),
        headline(9, "Petrobras recua 3,6%", -3.6, 2),
        headline(5, "Petrobras sobe 1,2%", 1.2, 3),
        headline(5, "Petrobras anuncia recompra de ações", None, 4),
        headline(5, "Petrobras cai 5,8% após o corte de dividendos", -5.8, 5),
        headline(5, "Petrobras atinge o maior preço em um ano", 0.4, 6),
    ]

    def news(body: dict | list) -> None:
        assert isinstance(body, list)
        body[:] = forged

    patch_get(page, "**/api/variable-income/PETR4/news", news)
    page.reload()
    page.get_by_role("heading", name=re.compile("PETR4")).first.wait_for()
    dismiss_topic(page)

    # O cursor varre o gráfico até cair no pregão das quatro manchetes
    chart = next(
        box
        for canvas in page.locator("canvas").all()
        if (box := canvas.bounding_box()) and box["width"] > 400
    )
    box_open = page.get_by_text("mais 1", exact=True)
    y = chart["y"] + chart["height"] / 3
    x = chart["x"] + 8
    while x < chart["x"] + chart["width"] - 8 and not box_open.is_visible():
        page.mouse.move(x, y)
        x += 4
    expect(box_open).to_be_visible()


# Sinal de cada tipo no caixa, para o extrato forjado (entrada, saída ou sem efeito)
STATEMENT_SIGN = {
    "INITIAL_DEPOSIT": 1,
    "ORDER_RESERVE_REFUND": 1,
    "DIVIDEND": 1,
    "FIXED_INCOME_MATURITY": 1,
    "CAPITAL_INCOME": 1,
    "STOCK_BUY": -1,
    "STOCK_BUY_FORCED": -1,
    "ORDER_RESERVE": -1,
    "FIXED_INCOME_INVEST": -1,
    "TAX": -1,
    "LEVERAGE_LOAN_CAPITALIZED": 0,
    "LEVERAGE_FORCED_BUYBACK": 0,
    "OPTION_BUY": -1,
    "FUTURE_GAIN": 1,
}


def forge_statement(page: Page) -> None:
    """
    Extrato com lançamentos de todo gênero (compra, reserva devolvida, corte forçado, renda
    fixa, provento, opção, contrato futuro e os de sinal zero): as três rotas do extrato respondem com esse livro, e a
    página e o resumo obedecem a direção, os tipos e os ativos da consulta. Dado forjado.
    """
    last_day = date.fromisoformat(
        page.request.get(urljoin(page.url, "/api/statement/facets")).json()["last_date"]
    )
    # (dias antes do último pregão, tipo, valor, ativo, classe, quantidade)
    ledger = [
        (9, "INITIAL_DEPOSIT", "100000", None, None, None),
        (8, "STOCK_BUY", "25000", "PETR4", "STOCK", "1000"),
        (8, "STOCK_BUY", "8000", "VALE3", "STOCK", "100"),
        (6, "ORDER_RESERVE", "5000", "PETR4", "STOCK", "200"),
        (5, "ORDER_RESERVE_REFUND", "5000", "PETR4", "STOCK", "200"),
        (5, "STOCK_BUY", "4800", "PETR4", "STOCK", "200"),
        (4, "DIVIDEND", "320", "PETR4", "STOCK", None),
        (4, "FIXED_INCOME_INVEST", "10000", None, None, None),
        (3, "LEVERAGE_LOAN_CAPITALIZED", "150", None, None, None),
        (2, "LEVERAGE_FORCED_BUYBACK", "3000", "VALE3", "STOCK", "40"),
        (2, "STOCK_BUY_FORCED", "3000", "VALE3", "STOCK", "40"),
        (1, "CAPITAL_INCOME", "500", None, None, None),
        (1, "TAX", "120", None, None, None),
        (0, "OPTION_BUY", "80", "PETR4", "STOCK", None),
        (0, "FUTURE_GAIN", "42", None, None, None),
        (0, "FIXED_INCOME_MATURITY", "10450", None, None, None),
    ]
    codes = {"OPTION_BUY": "PETRA275", "FUTURE_GAIN": "WINZ26"}
    rows: list[dict[str, Any]] = []
    balance = Decimal(0)
    for number, (back, kind, amount, ticker, asset_class, quantity) in enumerate(
        ledger, start=1
    ):
        delta = Decimal(amount) * STATEMENT_SIGN[kind]
        balance += delta
        rows.append(
            {
                "id": number,
                "date": (last_day - timedelta(days=back)).isoformat(),
                "event_type": kind,
                "amount": amount,
                "delta": str(delta),
                "balance_after": str(balance),
                "ticker": ticker,
                "derivative_code": codes.get(kind),
                "asset_class": asset_class,
                "quantity": quantity,
                "detail": None,
                "sessions": None,
            }
        )

    def names(row: dict[str, Any]) -> set[str]:
        return {name for name in (row["ticker"], row["derivative_code"]) if name}

    def chosen(route: Route) -> list[dict[str, Any]]:
        query = parse_qs(urlparse(route.request.url).query)
        direction = query.get("direction", ["all"])[0]
        types = query.get("types", [])
        tickers = query.get("tickers", [])
        without_asset = query.get("without_asset") == ["true"]

        def passes(row: dict[str, Any]) -> bool:
            delta = Decimal(row["delta"])
            if direction == "in" and delta <= 0:
                return False
            if direction == "out" and delta >= 0:
                return False
            if types and row["event_type"] not in types:
                return False
            if tickers or without_asset:
                return bool(names(row) & set(tickers)) or (
                    without_asset and not names(row)
                )
            return True

        return [row for row in rows if passes(row)]

    def respond(route: Route, body: dict[str, Any]) -> None:
        route.fulfill(
            status=200, content_type="application/json", body=json.dumps(body)
        )

    def on_page(route: Route) -> None:
        shown = chosen(route)
        respond(route, {"items": shown[::-1], "total": len(shown)})

    def on_summary(route: Route) -> None:
        shown = chosen(route)
        inflow = sum(
            (Decimal(r["delta"]) for r in shown if Decimal(r["delta"]) > 0), Decimal(0)
        )
        outflow = sum(
            (-Decimal(r["delta"]) for r in shown if Decimal(r["delta"]) < 0), Decimal(0)
        )
        respond(
            route,
            {
                "inflow": str(inflow),
                "outflow": str(outflow),
                "variation": str(inflow - outflow),
                "count": len(shown),
                "total_count": len(rows),
            },
        )

    def on_facets(route: Route) -> None:
        by_type: dict[str, int] = {}
        by_ticker: dict[str, int] = {}
        for row in rows:
            by_type[row["event_type"]] = by_type.get(row["event_type"], 0) + 1
            for name in names(row):
                by_ticker[name] = by_ticker.get(name, 0) + 1
        respond(
            route,
            {
                "types": [{"event_type": k, "count": v} for k, v in by_type.items()],
                "assets": [
                    {"ticker": k, "count": v} for k, v in sorted(by_ticker.items())
                ],
                "without_asset": sum(1 for r in rows if not names(r)),
                "first_date": rows[0]["date"],
                "last_date": rows[-1]["date"],
            },
        )

    page.route(re.compile(r"/api/statement\?"), on_page)
    page.route(re.compile(r"/api/statement/summary"), on_summary)
    page.route(re.compile(r"/api/statement/facets"), on_facets)


def statement(page: Page) -> None:
    """Extrato de caixa sem filtro: o resumo, a coluna de filtros e os lançamentos por dia."""
    start_match(page)
    forge_statement(page)
    sidebar(page, "Extrato").click()
    page.get_by_role("heading", name="Extrato").first.wait_for()
    expect(page.get_by_text("Corte forçado").first).to_be_visible()
    expect(page.get_by_role("cell", name="PETRA275 de PETR4")).to_be_visible()
    expect(page.get_by_role("cell", name="WINZ26")).to_be_visible()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def statement_calendar_open(page: Page) -> None:
    """
    Calendário da data inicial do extrato: o mês abre a lista com um clique, escolher o mês
    troca a grade com o calendário aberto, e a lista de anos, com busca, fica aberta.
    """
    statement(page)
    page.get_by_role("button", name="Abrir calendário").first.click()
    month = page.get_by_role("combobox", name="Mês", exact=True)
    month.click()
    expect(page.get_by_role("option", name="Março", exact=True)).to_be_visible()
    page.get_by_role("option", name="Março", exact=True).click()
    expect(month).to_contain_text("Março")
    year = page.get_by_role("combobox", name="Ano", exact=True)
    year.click()
    expect(page.get_by_role("option", name="1993", exact=True)).to_be_visible()
    page.wait_for_load_state("networkidle")


def statement_filtered(page: Page) -> None:
    """Extrato filtrado pelo que saiu do caixa, só nas compras e vendas: o resumo e a contagem seguem o filtro."""
    statement(page)
    page.get_by_text("Saídas", exact=True).click()
    page.get_by_role("checkbox", name="Negociação").click()
    expect(page.get_by_text("Limpar todos os filtros")).to_be_visible()
    page.wait_for_load_state("networkidle")


def stock_chart_fullscreen(page: Page) -> None:
    """
    Gráfico da PETR4 em tela cheia, com um desenho de cada tipo salvo pela API (tendência,
    horizontal, canal, retângulo, Fibonacci e texto), volume e IFR ligados e a boleta ao lado.
    """
    stock_detail(page)
    detail = page.request.get(urljoin(page.url, "/api/variable-income/PETR4")).json()
    history = detail["history"]
    assert len(history) >= 60, "o histórico da PETR4 é curto para os desenhos"

    def point(back: int, factor: float = 1.0) -> dict[str, Any]:
        candle = history[-back]
        return {
            "date": candle["price_date"],
            "price": round(candle["close"] * factor, 2),
        }

    drawings = [
        {"kind": "trend", "points": [point(55), point(35, 1.04)], "text": None},
        {"kind": "horizontal", "points": [point(30, 1.08)], "text": None},
        {
            "kind": "channel",
            "points": [point(50, 0.97), point(25, 1.01), point(50, 0.92)],
            "text": None,
        },
        {
            "kind": "rectangle",
            "points": [point(20, 1.02), point(8, 0.96)],
            "text": None,
        },
        {
            "kind": "fibonacci",
            "points": [point(45, 0.9), point(15, 1.06)],
            "text": None,
        },
        {"kind": "text", "points": [point(12, 1.1)], "text": "Zona de venda"},
    ]
    saved = page.request.put(
        urljoin(page.url, "/api/variable-income/PETR4/drawings"),
        data={"drawings": drawings},
    )
    assert saved.ok, f"os desenhos não foram salvos: {saved.status}"
    page.reload()
    page.get_by_role("heading", name=re.compile("PETR4")).first.wait_for()
    dismiss_topic(page)
    page.get_by_role("button", name="Tela cheia").click()
    dialog = page.get_by_role("dialog", name=re.compile("Gráfico de PETR4"))
    dialog.get_by_text("3M", exact=True).click()
    # Volume e IFR ligados: os painéis dividem a altura do gráfico com o preço
    dialog.get_by_role("button", name=re.compile("Indicadores")).click()
    for name in ("Volume", "IFR"):
        indicator = page.get_by_role("switch", name=re.compile(f"^{name}"))
        if indicator.get_attribute("aria-checked") != "true":
            indicator.click()
    page.keyboard.press("Escape")
    expect(dialog.get_by_role("group", name="Ferramentas de desenho")).to_be_visible()
    expect(
        dialog.get_by_role("button", name="Apagar todos os desenhos")
    ).to_be_enabled()
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(600)


def stock_chart_fullscreen_collapsed(page: Page) -> None:
    """Gráfico da PETR4 em tela cheia com a coluna de ferramentas recolhida, só com os ícones."""
    stock_chart_fullscreen(page)
    dialog = page.get_by_role("dialog", name=re.compile("Gráfico de PETR4"))
    dialog.get_by_role("button", name="Recolher as ferramentas").click()
    expect(
        dialog.get_by_role("button", name="Mostrar os nomes das ferramentas")
    ).to_be_visible()
    page.wait_for_timeout(300)


def stock_chart_fullscreen_patterns(page: Page) -> None:
    """Gráfico da PETR4 em tela cheia, em velas, com o painel do botão Padrões de vela aberto."""
    stock_chart_fullscreen(page)
    dialog = page.get_by_role("dialog", name=re.compile("Gráfico de PETR4"))
    dialog.get_by_text("Velas", exact=True).click()
    dialog.get_by_role("button", name=re.compile("Padrões de vela")).click()
    expect(page.get_by_text("Mostrar no gráfico")).to_be_visible()
    page.wait_for_timeout(300)


def stock_chart_card_patterns(page: Page) -> None:
    """
    Gráfico da PETR4 no cartão, em velas, com o volume ligado e os padrões de vela marcados:
    Padrões de vela e Indicadores com a contagem na barra.
    """
    stock_detail(page)
    page.get_by_role("button", name=re.compile("Indicadores")).click()
    switch_on(page.get_by_role("switch", name=re.compile("^Volume")))
    page.keyboard.press("Escape")
    page.get_by_text("Velas", exact=True).click()
    page.get_by_role("button", name=re.compile("Padrões de vela")).click()
    switch_on(page.get_by_role("switch", name="Mostrar no gráfico"))
    page.keyboard.press("Escape")
    page.locator(":focus").blur()
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(600)


def stock_chart_card_patterns_open(page: Page) -> None:
    """Como stock_chart_card_patterns, com o painel do botão Padrões de vela aberto."""
    stock_chart_card_patterns(page)
    page.get_by_role("button", name=re.compile("Padrões de vela")).click()
    expect(page.get_by_text("Catálogo de padrões")).to_be_visible()
    page.wait_for_timeout(300)


def switch_on(switch: Locator) -> None:
    """Liga a chave que estiver desligada."""
    expect(switch).to_be_visible()
    if switch.get_attribute("aria-checked") != "true":
        switch.click()


def stock_detail_with_order(page: Page) -> None:
    """
    Detalhe da PETR4 com uma compra limitada do jogador 5% abaixo do preço de hoje: a ordem
    fica aberta no livro, longe das ofertas do Mercado, até o pregão seguinte.
    """
    stock_detail(page)
    orders = page.get_by_role("region", name="Suas ordens")
    # Com o app mantido de pé, a ordem das rodadas anteriores continua aberta: um estado só tem uma
    if orders.is_visible():
        expect(page.locator("#order-size")).to_have_value("")
        page.wait_for_load_state("networkidle")
        return
    page.get_by_label("Tipo de ordem").get_by_text("Limitada").click()
    page.locator("#order-size").fill("100")
    hint = page.get_by_text(re.compile(r"Hoje:")).inner_text()
    today = re.search(r"Hoje:\s*R\$\s*([\d.,]+)", hint)
    assert today, f"o preço de hoje não apareceu na boleta: {hint!r}"
    price = float(today.group(1).replace(".", "").replace(",", ".")) * 0.95
    page.locator("#order-limit").fill(f"{price:.2f}".replace(".", ","))
    page.get_by_role("button", name=re.compile(r"^Comprar 100 PETR4 a")).click()
    page.get_by_role("region", name="Suas ordens").wait_for()
    # A boleta zera a quantidade e refaz a conferência depois do envio: o retrato sai com ela assentada
    expect(page.get_by_text("Conferindo a ordem…")).to_be_hidden()
    expect(page.locator("#order-size")).to_have_value("")
    page.wait_for_load_state("networkidle")


def today_price_in_ticket(page: Page) -> float:
    """O preço de hoje que a boleta mostra sob o campo de preço."""
    hint = page.get_by_text(re.compile(r"Hoje:")).first.inner_text()
    today = re.search(r"Hoje:\s*R\$\s*([\d.,]+)", hint)
    assert today, f"o preço de hoje não apareceu na boleta: {hint!r}"
    return float(today.group(1).replace(".", "").replace(",", "."))


def ticket_stop(page: Page) -> None:
    """
    Boleta da PETR4 com a chave do gatilho ligada: a compra de 100 com o gatilho 10% acima do
    preço de hoje, com a frase da regra sob o campo e o selo "Stop" no cabeçalho.
    """
    stock_detail(page)
    page.locator("#order-size").fill("100")
    page.locator("label", has_text="Esperar um gatilho (stop)").click()
    # O Hoje: da boleta só aparece com o campo do gatilho montado
    page.locator("#order-trigger").wait_for()
    trigger = today_price_in_ticket(page) * 1.1
    page.locator("#order-trigger").fill(f"{trigger:.2f}".replace(".", ","))
    expect(page.get_by_text(re.compile(r"Compra se subir até"))).to_be_visible()
    expect(page.get_by_text("Conferindo a ordem…")).to_be_hidden()
    page.wait_for_load_state("networkidle")


def stop_order_pending(page: Page) -> None:
    """
    Detalhe da PETR4 com uma compra com gatilho do jogador enviada: a ordem fica armada na lista
    das suas ordens, com o tipo e o gatilho, fora do livro de ofertas.
    """
    ticket_stop(page)
    page.get_by_role(
        "button", name=re.compile(r"^Programar compra de 100 PETR4")
    ).click()
    orders = page.get_by_role("region", name="Suas ordens")
    orders.get_by_text(re.compile(r"stop · desde")).wait_for()
    expect(page.get_by_text("Conferindo a ordem…")).to_be_hidden()
    page.wait_for_load_state("networkidle")


def ticket_sell_with_position(page: Page) -> None:
    """
    Detalhe da PETR4 com 100 ações compradas a mercado e a boleta passada para Vender: o card da
    posição mostra as 100 e a boleta tem a venda das 100 digitada, o lado que protege a posição.
    """
    stock_detail(page)
    page.locator("#order-size").fill("100")
    page.get_by_role("button", name=re.compile(r"^Comprar 100 PETR4")).click()
    expect(page.locator("#order-size")).to_have_value("")
    page.get_by_label("Comprar ou vender").get_by_text("Vender", exact=True).click()
    page.locator("#order-size").fill("100")
    expect(
        page.get_by_role("button", name=re.compile(r"^Vender 100 PETR4"))
    ).to_be_enabled()
    expect(page.get_by_text("Conferindo a ordem…")).to_be_hidden()
    page.wait_for_load_state("networkidle")


def ticket_oco(page: Page) -> None:
    """
    Detalhe da PETR4 com 100 ações compradas e a boleta em Vender, no tipo Alvo e proteção: a
    quantidade abre com as 100 livres, o alvo está 10% acima de hoje e a proteção 7% abaixo, e o
    resumo mostra os dois desfechos.
    """
    stock_detail(page)
    page.locator("#order-size").fill("100")
    page.get_by_role("button", name=re.compile(r"^Comprar 100 PETR4")).click()
    expect(page.locator("#order-size")).to_have_value("")
    page.get_by_label("Comprar ou vender").get_by_text("Vender", exact=True).click()
    page.get_by_label("Tipo de ordem").get_by_text(
        "Alvo e proteção", exact=True
    ).click()
    expect(page.locator("#order-size")).to_have_value("100")
    today_text = page.get_by_text(re.compile(r"^Hoje R\$")).inner_text()
    today_match = re.search(r"([\d.]+,\d+)", today_text)
    assert today_match, f"o preço de hoje não veio na escada: {today_text!r}"
    today = float(today_match.group(1).replace(".", "").replace(",", "."))
    page.locator("#order-target").fill(f"{today * 1.10:.2f}".replace(".", ","))
    page.locator("#order-protection").fill(f"{today * 0.93:.2f}".replace(".", ","))
    expect(
        page.get_by_role("button", name=re.compile(r"^Programar saída de 100 PETR4"))
    ).to_be_enabled()
    expect(page.get_by_text("Se o alvo executar")).to_be_visible()
    expect(page.get_by_text("Compra executada")).to_be_hidden(timeout=20000)
    page.wait_for_load_state("networkidle")


def oco_pending(page: Page) -> None:
    """A saída em par enviada: o livro mostra o par como uma entrada só em Suas ordens."""
    ticket_oco(page)
    page.get_by_role(
        "button", name=re.compile(r"^Programar saída de 100 PETR4")
    ).click()
    cancel = page.get_by_role("button", name="Cancelar par")
    expect(cancel).to_be_visible()
    cancel.scroll_into_view_if_needed()
    expect(
        page.get_by_text(re.compile(r"executada|programada|enviada", re.I)).first
    ).to_be_hidden(timeout=20000)
    page.wait_for_load_state("networkidle")


def ticket_oco_short(page: Page) -> None:
    """
    Detalhe da PETR4 com 100 ações vendidas a descoberto e a boleta em Comprar, no tipo Alvo e
    proteção aberto pela faixa Vendeu: a quantidade abre com o vendido inteiro, a proteção (acima
    de hoje) fica no alto da escada e o alvo (abaixo) embaixo, com os dois desfechos no resumo.
    """
    short_position(page)
    expect(page.get_by_text(re.compile(r"Vendeu"))).to_be_visible()
    page.get_by_role("button", name="Programar saída").click()
    expect(page.locator("#order-size")).to_have_value("100")
    today_text = page.get_by_text(re.compile(r"^Hoje R\$")).inner_text()
    today_match = re.search(r"([\d.]+,\d+)", today_text)
    assert today_match, f"o preço de hoje não veio na escada: {today_text!r}"
    today = float(today_match.group(1).replace(".", "").replace(",", "."))
    page.locator("#order-target").fill(f"{today * 0.90:.2f}".replace(".", ","))
    page.locator("#order-protection").fill(f"{today * 1.07:.2f}".replace(".", ","))
    expect(
        page.get_by_role("button", name=re.compile(r"^Programar saída de 100 PETR4"))
    ).to_be_enabled()
    expect(page.get_by_text("Se o alvo executar")).to_be_visible()
    expect(page.get_by_text("Venda executada")).to_be_hidden(timeout=20000)
    page.wait_for_load_state("networkidle")


def ticket_oco_short_call(page: Page) -> None:
    """
    A mesma boleta com a proteção 40% acima de hoje, além da chamada de margem: o campo da
    proteção mostra o preço da chamada e o botão fica apagado.
    """
    ticket_oco_short(page)
    today_text = page.get_by_text(re.compile(r"^Hoje R\$")).inner_text()
    today_match = re.search(r"([\d.]+,\d+)", today_text)
    assert today_match, f"o preço de hoje não veio na escada: {today_text!r}"
    today = float(today_match.group(1).replace(".", "").replace(",", "."))
    page.locator("#order-protection").fill(f"{today * 1.40:.2f}".replace(".", ","))
    expect(page.get_by_text(re.compile(r"A chamada de margem a"))).to_be_visible()
    expect(
        page.get_by_role("button", name=re.compile(r"^Programar saída de 100 PETR4"))
    ).to_be_disabled()
    page.wait_for_load_state("networkidle")


def chart_order_lines_bought(page: Page) -> None:
    """
    Gráfico da PETR4 com 100 ações compradas e a saída em par enviada: o preço médio, o alvo
    (10% acima de hoje) e a proteção (7% abaixo) viram linhas no gráfico, com as faixas verde e
    vermelha entre o preço médio e cada uma, e o botão Ordens e posição conta as três.
    """
    oco_pending(page)
    layer = page.get_by_role("button", name=re.compile(r"^Ordens e posição"))
    expect(layer).to_contain_text("3")
    layer.scroll_into_view_if_needed()
    page.wait_for_timeout(600)


def chart_order_lines_short(page: Page) -> None:
    """
    Gráfico da PETR4 com 100 ações vendidas a descoberto e a recompra em par enviada: o alvo
    abaixo do preço médio e a proteção acima, mais a chamada de margem com a área de risco
    hachurada acima dela.
    """
    ticket_oco_short(page)
    page.get_by_role(
        "button", name=re.compile(r"^Programar saída de 100 PETR4")
    ).click()
    expect(page.get_by_role("button", name="Cancelar par")).to_be_visible()
    layer = page.get_by_role("button", name=re.compile(r"^Ordens e posição"))
    expect(layer).to_contain_text("4")
    layer.scroll_into_view_if_needed()
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(600)


def chart_order_lines_hidden(page: Page) -> None:
    """
    O gráfico da posição comprada com a camada Ordens e posição desligada no painel aberto do
    botão: o gráfico volta a mostrar só o preço, e a lista pede para ligar.
    """
    chart_order_lines_bought(page)
    page.get_by_role("button", name=re.compile(r"^Ordens e posição")).click()
    page.get_by_role("switch", name="Mostrar no gráfico").click()
    expect(
        page.get_by_text(re.compile(r"^Ligado, o gráfico marca o preço médio"))
    ).to_be_visible()
    page.wait_for_timeout(600)


def purchase_strip(page: Page) -> None:
    """A compra de 100 PETR4 executada: a faixa de sucesso no topo da boleta oferece Programar saída."""
    stock_detail(page)
    page.locator("#order-size").fill("100")
    page.get_by_role("button", name=re.compile(r"^Comprar 100 PETR4")).click()
    expect(page.get_by_text(re.compile(r"Comprou"))).to_be_visible()
    expect(page.get_by_role("button", name="Programar saída")).to_be_visible()
    page.evaluate(
        "document.querySelectorAll('[data-sonner-toaster]').forEach(e => e.style.display = 'none')"
    )
    page.wait_for_load_state("networkidle")


def ticket_margin_quantity(page: Page) -> None:
    """Liga a margem na boleta da PETR4 e digita 90% do que ela paga, lido da dica sob a quantidade."""
    stock_detail(page)
    page.locator("label", has_text="Comprar com margem").click()
    hint = page.get_by_text(re.compile(r"Com a margem, paga até")).inner_text()
    reach = re.search(r"paga até ([\d.]+)", hint)
    assert reach, f"a dica da margem não trouxe o limite: {hint!r}"
    page.locator("#order-size").fill(
        str(int(int(reach.group(1).replace(".", "")) * 0.9))
    )


def assert_ticket_fits(page: Page) -> None:
    """O card da boleta cabe na coluna: nenhum conteúdo passa da largura do próprio card."""
    overflow = page.evaluate(
        """() => {
            const card = document.querySelector('#order-size').closest('[data-slot="card"]');
            return { scroll: card.scrollWidth, client: card.clientWidth };
        }"""
    )
    assert overflow["scroll"] <= overflow["client"], (
        f"a boleta passa da coluna: scrollWidth {overflow['scroll']} > clientWidth {overflow['client']}"
    )


def ticket_margin(page: Page) -> None:
    """
    Boleta da PETR4 com a compra com margem de uma quantidade grande conferida: o botão vira
    "Comprar com margem", o resumo mostra o caixa agora e depois e o quadro Margem, e o card
    cabe na coluna.
    """
    ticket_margin_quantity(page)
    expect(
        page.get_by_role("button", name=re.compile(r"^Comprar com margem"))
    ).to_be_enabled()
    expect(page.get_by_text("Conferindo a ordem…")).to_be_hidden()
    expect(page.get_by_text(re.compile(r"Juros de um mês"))).to_be_visible()
    assert_ticket_fits(page)
    page.wait_for_load_state("networkidle")


def ticket_margin_stop_limit(page: Page) -> None:
    """
    A compra com margem da boleta da PETR4 com a chave do gatilho ligada e a execução Limitada:
    os selos Stop limitada e com margem no cabeçalho, o gatilho 10% acima do preço de hoje e o
    limite depois dele; o card cabe na coluna.
    """
    ticket_margin_quantity(page)
    page.get_by_label("Tipo de ordem").get_by_text("Limitada").click()
    page.locator("label", has_text="Esperar um gatilho (stop)").click()
    page.locator("#order-trigger").wait_for()
    today = today_price_in_ticket(page)
    page.locator("#order-trigger").fill(f"{today * 1.1:.2f}".replace(".", ","))
    page.locator("#order-limit").fill(f"{today * 1.12:.2f}".replace(".", ","))
    expect(
        page.get_by_role("button", name=re.compile(r"^Programar compra com margem"))
    ).to_be_enabled()
    expect(page.get_by_text("Conferindo a ordem…")).to_be_hidden()
    assert_ticket_fits(page)
    page.wait_for_load_state("networkidle")


def ticket_short_sale(page: Page) -> None:
    """
    Boleta da PETR4 com a venda a descoberto de 100 ações digitada e conferida: o botão vira
    "Vender a descoberto", com a garantia, o custo por mês e a chamada de margem no resumo.
    """
    stock_detail(page)
    page.get_by_label("Comprar ou vender").get_by_text("Vender", exact=True).click()
    page.locator("#order-size").fill("100")
    expect(
        page.get_by_role("button", name=re.compile(r"^Vender a descoberto"))
    ).to_be_enabled()
    expect(page.get_by_text("Conferindo a ordem…")).to_be_hidden()
    page.wait_for_load_state("networkidle")


def short_position(page: Page) -> None:
    """
    Detalhe da PETR4 com 100 ações vendidas a descoberto: a ordem é enviada com a confirmação
    do diálogo e o card da posição mostra a quantidade negativa e a Sua parte.
    """
    ticket_short_sale(page)
    page.get_by_role("button", name=re.compile(r"^Vender a descoberto")).click()
    page.get_by_role("alertdialog").get_by_role(
        "button", name=re.compile("Confirmar|Vender|Abrir")
    ).last.click()
    expect(page.get_by_text(re.compile(r"Sua parte")).first).to_be_visible()
    expect(page.get_by_text("Conferindo a ordem…")).to_be_hidden()
    page.wait_for_load_state("networkidle")


def portfolio_leveraged(page: Page) -> None:
    """Carteira com a PETR4 vendida a descoberto: a linha com quantidade negativa, a coluna Sua parte e, na coluna Empréstimo, o aviso de que a posição alavancada não se empresta."""
    short_position(page)
    page.get_by_role("link", name="Carteira").first.click()
    page.get_by_role("heading", name="Carteira").wait_for()
    expect(
        page.get_by_role("columnheader", name=re.compile("Sua parte"))
    ).to_be_visible()
    expect(page.get_by_text("Não se empresta")).to_be_visible()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def portfolio_lending(page: Page) -> None:
    """
    Carteira com quatro ações na coluna Empréstimo: uma emprestada, uma com a devolução pedida,
    uma toda reservada numa ordem de venda e uma livre para emprestar. As posições vêm da
    API: compra a mercado, a chave de empréstimo e uma venda limitada acima do mercado.
    """
    start_match(page)
    quotes = api_json(page, "/api/variable-income")
    tickers = [
        quote["ticker"]
        for quote in quotes
        if not quote["fund"] and not quote["state_owned"]
    ][:4]
    # A quarta ação fica livre, sem chave nem ordem
    lent, returning, reserved, _ = tickers
    for ticker in tickers:
        api_send(
            page,
            "POST",
            f"/api/variable-income/{ticker}/orders",
            {"type": "market", "action": "buy", "amount": "1500"},
        )
    api_send(page, "PUT", f"/api/portfolio/positions/{lent}/lending", {"lent": True})
    api_send(
        page, "PUT", f"/api/portfolio/positions/{returning}/lending", {"lent": True}
    )
    api_send(
        page, "PUT", f"/api/portfolio/positions/{returning}/lending", {"lent": False}
    )
    held = {
        position["ticker"]: position
        for position in api_json(page, "/api/portfolio")["variable_income"]
    }
    price = next(quote["close"] for quote in quotes if quote["ticker"] == reserved)
    api_send(
        page,
        "POST",
        f"/api/variable-income/{reserved}/orders",
        {
            "type": "limit",
            "action": "sell",
            "quantity": held[reserved]["size"],
            "limit_price": round(price * 2, 2),
        },
    )
    page.get_by_role("link", name="Carteira").first.click()
    page.get_by_role("heading", name="Carteira").wait_for()
    page.reload()
    page.get_by_role("heading", name="Carteira").wait_for()
    expect(page.get_by_text("Devolução pedida")).to_be_visible()
    expect(page.get_by_text("Sem ações livres")).to_be_visible()
    expect(page.get_by_text(re.compile(r"emprestadas$"))).to_be_visible()
    expect(page.get_by_text("Emprestar", exact=True).first).to_be_visible()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def saved_match() -> tuple[str, str]:
    """
    O nickname e o nome da simulação salva que as receitas do Mapa abrem, lidos de
    `CANVAS_NICKNAME` e `CANVAS_SAVE_NAME`. A salva vive num banco de teste (app de pé com
    `--base-url`) com o governo ligado e eleições passadas.
    """
    nickname = os.environ.get("CANVAS_NICKNAME")
    save_name = os.environ.get("CANVAS_SAVE_NAME")
    if not nickname or not save_name:
        raise RuntimeError(
            "As receitas do Mapa pedem CANVAS_NICKNAME e CANVAS_SAVE_NAME: o nickname com conta "
            "e a simulação salva (governo ligado, eleições passadas) do banco de teste."
        )
    return nickname, save_name


def open_saved_match(page: Page, nickname: str, simulation_name: str) -> None:
    """
    Entra com um nickname que já tem conta e continua a simulação salva pelo nome: se ela já
    é a selecionada, o lobby oferece "Continuar" com o nome dela; senão ela é escolhida na
    lista de simulações salvas.
    """
    open_login(page)
    page.get_by_label("Seu nickname").fill(nickname)
    page.get_by_role("button", name="Entrar").click()
    # Nickname com conta pede a confirmação; o login leva ao lobby, ou à partida se já há uma ativa
    returning = page.get_by_role("button", name="Sou eu, entrar")
    lobby = page.get_by_role(
        "button", name=re.compile(r"^(Continuar|Escolher partida salva|Trocar partida)")
    )
    returning.or_(lobby).first.wait_for()
    if returning.is_visible():
        returning.click()
    page.wait_for_url(re.compile(r"/(lobby)?$"))
    # Com partida ativa o lobby fica fechado: a partida ativa é encerrada pela API ("Parar simulação"),
    # a não ser que seja esta mesma, que já está aberta
    if urlparse(page.url).path != "/lobby":
        status = page.request.get(urljoin(page.url, "/api/simulation/status")).json()
        active_name = (status.get("simulation") or {}).get("name")
        if active_name == simulation_name:
            page.get_by_role("heading", name="Carteira").wait_for()
            return
        stopped = page.request.post(urljoin(page.url, "/api/simulation/stop"))
        if not stopped.ok:
            raise RuntimeError(f"A partida ativa não parou: HTTP {stopped.status}")
        page.goto("/lobby")
    select_saved_match(page, simulation_name).click()
    page.get_by_role("heading", name="Carteira").wait_for()


def select_saved_match(page: Page, simulation_name: str) -> Locator:
    """
    No lobby sem partida ativa, deixa a simulação salva pelo nome selecionada e devolve o botão
    "Continuar" dela, sem clicar: se ela já é a selecionada, nada muda; senão ela é escolhida na
    lista de simulações salvas.
    """
    lobby = page.get_by_role(
        "button", name=re.compile(r"^(Continuar|Escolher partida salva|Trocar partida)")
    )
    lobby.first.wait_for()
    continue_button = page.get_by_role(
        "button", name=f"Continuar {simulation_name}", exact=True
    )
    if not continue_button.is_visible():
        page.get_by_role(
            "button", name=re.compile(r"^(Escolher partida salva|Trocar partida)")
        ).first.click()
        dialog = page.get_by_role("dialog")
        # A linha da salva é o elemento mais fundo que contém o nome e o botão "Selecionar".
        # Dentro de `has=` o localizador é relativo à linha: parte de `page`, não do diálogo.
        row = (
            dialog.locator("div")
            .filter(has=page.get_by_text(simulation_name, exact=True))
            .filter(has=page.get_by_role("button", name="Selecionar", exact=True))
            .last
        )
        row.get_by_role("button", name="Selecionar", exact=True).click()
        continue_button.wait_for()
    return continue_button


def map_default(page: Page) -> None:
    """Mapa do Brasil, divisão por estado e tabela recolhida, na salva de `saved_match()`."""
    open_saved_match(page, *saved_match())
    sidebar(page, "Mapa").click()
    page.get_by_role("heading", name="Mapa do Brasil").wait_for()
    page.get_by_text("Estados, do maior para o menor").wait_for()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def map_states_expanded(page: Page) -> None:
    """Mapa com a tabela "Estados, do maior para o menor" expandida ("Ver os 27" aberto), na salva de `saved_match()`."""
    map_default(page)
    page.get_by_role("button", name="Ver os 27", exact=True).click()
    page.get_by_role("button", name="Ver menos", exact=True).wait_for()


def map_first_poll(page: Page) -> None:
    """Mapa na primeira pesquisa da campanha: a lente de variação fica indisponível e o aviso das lentes diz o motivo."""
    map_default(page)
    page.get_by_role("button", name=re.compile(r"^Pesquisa de ")).first.click()
    page.get_by_text("Indisponíveis agora").wait_for()


def map_by_region(page: Page) -> None:
    """Mapa dividido por região: a tabela lista as 5 regiões, sem a coluna Região e sem o botão de expandir."""
    map_default(page)
    page.get_by_role("button", name="Região", exact=True).click()
    page.get_by_text("Regiões, do maior para o menor").wait_for()
    page.wait_for_load_state("networkidle")


def map_error(page: Page) -> None:
    """Mapa quando a consulta `/api/government/map` falha: dado forjado, a API responde 500."""
    open_saved_match(page, *saved_match())
    page.route(
        "**/api/government/map", lambda route: route.fulfill(status=500, body="{}")
    )
    sidebar(page, "Mapa").click()
    page.get_by_text("Não foi possível carregar o mapa").wait_for(timeout=60_000)
    dismiss_topic(page)


# O menos das tabelas é o tipográfico (U+2212), não o hífen
MINUS = chr(0x2212)
# O sinal de vezes (U+00D7) dos rótulos de velocidade
TIMES = chr(0xD7)

PROFESSION_NAMES = re.compile(
    r"^(CLT|Servidor|Empreendedor|Aposentado|Auxílio|Locador|Exportador|Bancário"
    r"|Autônomo|Corretor|Herdeiro|Recém-formado|Comissionado|Banqueiro de ofertas)\b"
)
# As profissões da sala sem expansões: o Autônomo só existe com a renda corrigida pela inflação
PROFESSION_COUNT = 12
# O primeiro mês do IVG-R, a partir do qual a sala oferece o Locador
LANDLORD_FIRST_START = "2001-03-01"


def lobby_with_professions(page: Page, *, rules: dict | None = None) -> None:
    """
    Lobby sem partida ativa, com as profissões ligadas: viver de renda, modo de profissões e
    salário de 5000 do host. As regras vão pela API das settings, a mesma que o formulário chama.
    `rules` sobrescreve campos da sala por cima disso (ex.: governo desligado).
    """
    open_login(page)
    page.get_by_label("Seu nickname").fill(demo_settings()["host"]["nickname"])
    page.get_by_role("button", name="Entrar").click()
    # Conta do host já existente pede a confirmação; se há partida ativa, o login leva à Carteira
    returning = page.get_by_role("button", name="Sou eu, entrar")
    lobby = page.get_by_role(
        "button",
        name=re.compile(
            r"^(Iniciar nova simulação|Continuar|Escolher partida salva|Trocar partida)"
        ),
    )
    portfolio = page.get_by_role("heading", name="Carteira")
    returning.or_(lobby).or_(portfolio).first.wait_for()
    if returning.is_visible():
        returning.click()
    page.wait_for_url(re.compile(r"/(lobby)?$"))
    # Partida ativa tiraria o lobby: ela é encerrada pela API, como em open_saved_match
    status = page.request.get(urljoin(page.url, "/api/simulation/status")).json()
    if status.get("simulation"):
        stopped = page.request.post(urljoin(page.url, "/api/simulation/stop"))
        if not stopped.ok:
            raise RuntimeError(f"A partida ativa não parou: HTTP {stopped.status}")
    settings = page.request.get(urljoin(page.url, "/api/simulation/settings")).json()
    if settings["selected_simulation_id"] is not None:
        raise RuntimeError(
            "Há uma partida salva selecionada: as regras dela não mudam pela API."
        )
    body = (
        settings["simulation"]
        | {
            "game_type": "FINANCIAL_INDEPENDENCE",
            "life_enabled": True,
            "salary_mode": "PROFESSIONS",
            "monthly_salary": "5000",
        }
        | (rules or {})
    )
    saved = page.request.put(urljoin(page.url, "/api/simulation/settings"), data=body)
    if not saved.ok:
        raise RuntimeError(
            f"As regras não ligaram as profissões: HTTP {saved.status} {saved.text()[:300]}"
        )
    page.goto("/lobby")
    page.get_by_role("button", name="Minha preparação").wait_for()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def profession_card(dialog: Locator, name: str) -> Locator:
    """O cartão de uma profissão: o pai do radio, que também contém as etiquetas "Afetado por"."""
    return dialog.get_by_role("radio", name=re.compile(rf"^{name}")).locator("xpath=..")


def preparation_profession_with(page: Page, rules: dict | None) -> None:
    """Como preparation_profession, com as regras de `rules` aplicadas à sala."""
    lobby_with_professions(page, rules=rules)
    page.get_by_role("button", name="Minha preparação").click()
    dialog = page.get_by_role("dialog")
    settings = page.request.get(urljoin(page.url, "/api/simulation/settings")).json()
    rules_now = settings["simulation"]
    # O Autônomo pede a correção pela inflação e o Locador, uma sala que começa no mês do primeiro IVG-R ou depois
    count = (
        PROFESSION_COUNT
        - (not rules_now["inflation_adjusted"])
        - (rules_now["start_date"] < LANDLORD_FIRST_START)
    )
    expect(dialog.get_by_role("radio", name=PROFESSION_NAMES)).to_have_count(count)
    page.wait_for_load_state("networkidle")


def preparation_profession(page: Page) -> None:
    """Lobby com as profissões ligadas e o diálogo "Minha preparação" na aba Profissão, com os 12 cartões."""
    preparation_profession_with(page, None)


def preparation_profession_selected(page: Page) -> None:
    """Como preparacao/profissao, com o cartão Empreendedor escolhido e gravado: marcado, e o rodapé diz "Salvo automaticamente"."""
    preparation_profession(page)
    dialog = page.get_by_role("dialog")
    entrepreneur = dialog.get_by_role("radio", name=re.compile(r"^Empreendedor"))
    with page.expect_response(
        lambda response: (
            response.request.method == "PUT"
            and "/players/me/profession" in response.url
        )
    ):
        entrepreneur.click()
    expect(entrepreneur).to_have_attribute("aria-checked", "true")
    dialog.get_by_text("Salvo automaticamente").wait_for()
    page.wait_for_load_state("networkidle")


def preparation_profession_tag_open(page: Page) -> None:
    """Como preparacao/profissao, com o hovercard da etiqueta "PIB" do cartão Empreendedor aberto por foco de teclado: a tabela de renda por crescimento."""
    preparation_profession(page)
    dialog = page.get_by_role("dialog")
    profession_card(dialog, "Empreendedor").get_by_role(
        "button", name="PIB", exact=True
    ).focus()
    # O foco programático não abre o cartão: é preciso uma tecla de navegação (Shift+Tab, Tab)
    # para o foco ser de teclado. O cartão sai do diálogo: a tabela é procurada na página inteira
    page.keyboard.press("Shift+Tab")
    page.keyboard.press("Tab")
    expect(
        page.get_by_text("O crescimento da economia nos últimos 12 meses")
    ).to_be_visible()
    expect(page.get_by_text(f"{MINUS}15% ou menos", exact=True)).to_be_visible()
    page.wait_for_load_state("networkidle")


def preparation_profession_no_government(page: Page) -> None:
    """Como preparacao/profissao, com o governo desligado nas regras da sala: o cartão Servidor fica sem etiqueta e diz "Nada que mude na partida", e nenhuma etiqueta "IR das pessoas" aparece."""
    preparation_profession_with(page, {"government_enabled": False})
    dialog = page.get_by_role("dialog")
    expect(
        profession_card(dialog, "Servidor").get_by_text("Nada que mude na partida")
    ).to_be_visible()
    expect(
        dialog.get_by_role("button", name="IR das pessoas", exact=True)
    ).to_have_count(0)


def preparation_profession_no_inflation(page: Page) -> None:
    """Como preparacao/profissao, com a inflação fora do reajuste das regras: o Autônomo sai da lista, o cartão CLT perde "Aumento acima da inflação quando o PIB cresce", e a etiqueta "PIB" segue, já que o PIB não depende da inflação."""
    preparation_profession_with(page, {"inflation_adjusted": False})
    dialog = page.get_by_role("dialog")
    expect(
        dialog.get_by_text("Aumento acima da inflação quando o PIB cresce")
    ).to_have_count(0)
    expect(
        profession_card(dialog, "CLT").get_by_role("button", name="PIB", exact=True)
    ).to_have_count(1)
    expect(dialog.get_by_role("radio", name=re.compile("^Autônomo"))).to_have_count(0)


def preparation_profession_saved_match(page: Page) -> None:
    """
    Lobby com a partida salva selecionada e sem partida ativa, e o diálogo "Minha preparação" na
    aba Profissão: como a salva guarda a profissão do jogador, os cartões ficam travados e o
    aviso diz que a profissão fica com a partida salva. A conta vem de `CANVAS_NICKNAME` e a
    salva, que precisa ter profissões ligadas, de `CANVAS_PROFESSION_SAVE_NAME`.
    """
    nickname, _ = saved_match()
    simulation_name = os.environ.get("CANVAS_PROFESSION_SAVE_NAME")
    if not simulation_name:
        raise RuntimeError(
            "A receita pede CANVAS_PROFESSION_SAVE_NAME: a simulação salva com profissões ligadas."
        )
    open_saved_match(page, nickname, simulation_name)
    # O lobby só abre sem partida ativa. Parar a partida também tira a seleção da salva, então
    # o lobby a seleciona de novo, sem continuar: a aba Profissão só lê a salva selecionada
    stopped = page.request.post(urljoin(page.url, "/api/simulation/stop"))
    if not stopped.ok:
        raise RuntimeError(f"A partida salva não parou: HTTP {stopped.status}")
    page.goto("/lobby")
    select_saved_match(page, simulation_name).wait_for()
    dismiss_topic(page)
    page.get_by_role("button", name="Minha preparação").click()
    dialog = page.get_by_role("dialog")
    radios = dialog.get_by_role("radio", name=PROFESSION_NAMES)
    radios.first.wait_for()
    for radio in radios.all():
        expect(radio).to_be_disabled()
    expect(dialog.get_by_text("A profissão fica com a partida salva")).to_be_visible()
    page.wait_for_load_state("networkidle")


def preparation_profession_refused(page: Page) -> None:
    """
    Como preparacao/profissao, com a troca recusada: a resposta de `PUT /players/me/profession`
    é forjada, um 409 com mensagem própria. O alerta "Não deu para trocar a profissão" aparece e
    o cartão clicado volta a não marcado, porque a escolha só vale com a resposta do servidor.
    """
    preparation_profession(page)
    page.route(
        "**/players/me/profession",
        lambda route: route.fulfill(
            status=409,
            content_type="application/json",
            body='{"message": "A profissão não muda agora."}',
        ),
    )
    dialog = page.get_by_role("dialog")
    entrepreneur = dialog.get_by_role("radio", name=re.compile(r"^Empreendedor"))
    with page.expect_response(
        lambda response: (
            response.request.method == "PUT"
            and "/players/me/profession" in response.url
        )
    ):
        entrepreneur.click()
    expect(dialog.get_by_text("Não deu para trocar a profissão")).to_be_visible()
    expect(dialog.get_by_text("A profissão não muda agora.")).to_be_visible()
    expect(entrepreneur).to_have_attribute("aria-checked", "false")


# O livro da PETR4 e as rotas que as receitas forjam (o `GET` do livro e o da estratégia)
ORDERS_PATH = "/api/variable-income/PETR4/orders"
ORDERS_GLOB = "**/api/variable-income/PETR4/orders"
STRATEGY_GLOB = "**/api/strategies/me"
LONG_NICKNAME = "Maria Eduarda Albuquerque de Souza Nogueira"
# A data da simulação da demo (02 jan 2023): as datas das ordens forjadas caem nela
FORGED_DATE = "2023-01-02"


def fulfill_get(
    page: Page, glob: str | re.Pattern[str], body: str, status: int = 200
) -> None:
    """
    Responde os `GET` de `glob` com `body`. Os outros métodos seguem para o servidor, então a
    ordem enviada pela boleta continua real.
    """

    def handle(route: Route) -> None:
        if route.request.method != "GET":
            route.continue_()
            return
        route.fulfill(status=status, content_type="application/json", body=body)

    page.route(glob, handle)


def real_orders(page: Page) -> list[dict]:
    """O livro que o servidor devolve agora: a base que as receitas forjadas alteram."""
    response = page.request.get(urljoin(page.url, ORDERS_PATH))
    if not response.ok:
        raise RuntimeError(f"O livro real não respondeu: HTTP {response.status}")
    return response.json()


def reload_detail(page: Page) -> None:
    """Recarrega o detalhe com as rotas já ligadas: o livro e a estratégia são pedidos de novo, forjados."""
    page.reload()
    page.get_by_role("heading", name=re.compile("PETR4")).first.wait_for()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def open_stock(page: Page) -> None:
    """Na lista de ações, abre a PETR4 sem esperar a rede assentar: as respostas pendentes ou com erro não assentam."""
    page.get_by_role("row", name=re.compile(r"^PETR4")).click()
    page.get_by_role("heading", name=re.compile("PETR4")).first.wait_for()


def money_value(text: str) -> float:
    """O valor em reais de um texto pt-BR: "R$ 1.234,55" vira 1234.55."""
    found = re.search(r"\d[\d.]*,\d+", text)
    assert found, f"sem valor em reais em {text!r}"
    return float(found.group(0).replace(".", "").replace(",", "."))


def number_in_field(field: Locator) -> float:
    """O número digitado num campo pt-BR; campo vazio ou sem número vira -1, que nunca bate com um preço."""
    found = re.fullmatch(r"\s*(\d[\d.]*)(?:,(\d+))?\s*", field.input_value())
    if not found:
        return -1.0
    return float(f"{found.group(1).replace('.', '')}.{found.group(2) or '0'}")


def book_partial_order(page: Page) -> None:
    """
    Detalhe da PETR4 com uma venda do jogador já parcialmente executada: 40 de 100, 60 restantes a
    R$ 12,40. A faixa "Suas ordens" mostra o progresso e o botão "Cancelar as 60 restantes".
    Dado forjado: a resposta de `GET /api/variable-income/PETR4/orders` é a lista real mais uma ordem
    de venda do jogador logado (status partial, size 100, remaining 60).
    """
    stock_detail(page)
    forged = {
        "id": "ordem-forjada-parcial",
        "player_nickname": demo_settings()["host"]["nickname"],
        "player_color": None,
        "owner": "player",
        "action": "sell",
        "order_type": "limit",
        "status": "partial",
        "size": "100",
        "remaining": "60",
        "limit_price": 12.4,
        "placed_on": FORGED_DATE,
    }
    fulfill_get(page, ORDERS_GLOB, json.dumps([*real_orders(page), forged]))
    reload_detail(page)
    region = page.get_by_role("region", name="Suas ordens")
    expect(region).to_be_visible()
    expect(page.get_by_text("executou 40 de 100")).to_be_visible()
    expect(
        page.get_by_role("button", name="Cancelar as 60 restantes", exact=True)
    ).to_be_visible()


def book_automatic(page: Page) -> None:
    """
    Detalhe da PETR4 com uma compra limitada do jogador (a de `stock_detail_with_order`) e a
    estratégia automática ligada: a faixa "Suas ordens" diz que a estratégia cuida das ordens, e
    nenhuma ordem tem botão de cancelar.
    Dado forjado: a resposta de `GET /api/strategies/me` é a real com `active` preenchido pela
    primeira estratégia da lista; o resto da resposta fica como veio.
    """
    stock_detail_with_order(page)
    key = page.request.get(urljoin(page.url, "/api/strategies")).json()[0]["key"]
    mine = page.request.get(urljoin(page.url, "/api/strategies/me")).json()
    forged = mine | {"active": {"key": key, "params": {}, "since": FORGED_DATE}}
    fulfill_get(page, STRATEGY_GLOB, json.dumps(forged))
    reload_detail(page)
    region = page.get_by_role("region", name="Suas ordens")
    expect(region).to_be_visible()
    expect(
        page.get_by_text("A estratégia automática cuida das suas ordens")
    ).to_be_visible()
    expect(region.get_by_role("button", name="Cancelar")).to_have_count(0)


def book_click_fills(page: Page) -> None:
    """
    Detalhe da PETR4 sem ordem, com 100 na quantidade. Clicar numa compra do livro prepara uma
    venda; clicar numa venda prepara uma compra limitada ao preço da linha, com a quantidade
    digitada mantida e a boleta dizendo de onde veio ("Preenchido pelo livro"). Com o mouse sobre a
    venda, a linha mostra "Comprar a R$ … →". Sem dado forjado.
    """
    stock_detail(page)
    page.locator("#order-size").fill("100")
    buy_row = page.get_by_role("region", name="Compra").locator("[data-book-row]").first
    sell_row = page.get_by_role("region", name="Venda").locator("[data-book-row]").first
    buy_row.click()
    expect(page.get_by_role("button", name="Vender", exact=True)).to_have_attribute(
        "aria-pressed", "true"
    )
    sell_row.click()
    expect(page.get_by_role("button", name="Comprar", exact=True)).to_have_attribute(
        "aria-pressed", "true"
    )
    # O aviso e o preço do campo mudam no mesmo render: quando o aviso aparece, o campo já tem o valor
    expect(page.get_by_text("Preenchido pelo livro")).to_be_visible()
    price = money_value(sell_row.inner_text())
    assert number_in_field(page.locator("#order-limit")) == price, (
        "o preço limite não veio da linha clicada"
    )
    expect(page.locator("#order-size")).to_have_value("100")
    sell_row.hover()
    expect(sell_row.get_by_text(re.compile(r"Comprar a R\$"))).to_be_visible()


def book_own_row(page: Page) -> None:
    """
    Detalhe da PETR4 com a compra do jogador no livro, "Mostrar todas" aberto. A linha própria
    (com "(você)" na seção Compra) não é botão: clicar nela não mexe no preço da boleta.
    Dado forjado: nenhum; usa a ordem real de `stock_detail_with_order`.
    """
    stock_detail_with_order(page)
    page.get_by_role("button", name=re.compile(r"^Mostrar todas")).click()
    page.get_by_role(
        "button", name="Mostrar só as 8 mais perto do preço", exact=True
    ).wait_for()
    own = (
        page.get_by_role("region", name="Compra")
        .locator("[data-book-row]")
        .filter(has_text="(você)")
    )
    expect(own).to_have_count(1)
    expect(own.locator("button")).to_have_count(0)
    limit = page.locator("#order-limit")
    before = limit.input_value()
    own.click()
    expect(limit).to_have_value(before)
    expect(page.get_by_text("Preenchido pelo livro")).to_have_count(0)


def book_show_all(page: Page) -> None:
    """
    Detalhe da PETR4 com "Mostrar todas" aberto: o livro mostra todas as compras e vendas abertas,
    não só as 8 mais perto do preço. A contagem de linhas de cada seção bate com o botão.
    Sem dado forjado.
    """
    stock_detail(page)
    show = page.get_by_role("button", name=re.compile(r"^Mostrar todas"))
    counts = re.search(r"(\d+) compras e (\d+) vendas", show.inner_text())
    assert counts, "o botão 'Mostrar todas' não trouxe a contagem do livro"
    buys, sells = int(counts.group(1)), int(counts.group(2))
    show.click()
    page.get_by_role(
        "button", name="Mostrar só as 8 mais perto do preço", exact=True
    ).wait_for()
    expect(
        page.get_by_role("region", name="Compra").locator("[data-book-row]")
    ).to_have_count(buys)
    expect(
        page.get_by_role("region", name="Venda").locator("[data-book-row]")
    ).to_have_count(sells)


def book_hint(page: Page) -> None:
    """
    Detalhe da PETR4 com o popover "De onde vêm essas ofertas" aberto pelo botão (i): explica
    a diferença entre as duas melhores ofertas e a barra de quantidade. Sem dado forjado.
    """
    stock_detail(page)
    page.get_by_role("button", name="De onde vêm essas ofertas").click()
    expect(page.get_by_text("Diferença", exact=True)).to_be_visible()
    expect(page.get_by_text("Barra", exact=True)).to_be_visible()


def book_loading(page: Page) -> None:
    """
    Detalhe da PETR4 com o `GET` do livro pendente: ele nunca responde, então o card mostra o
    esqueleto e não tem as seções Compra e Venda. O título "Livro de ofertas" já está na tela.
    Dado forjado: a rota do livro recebe a requisição e não responde (não há fulfill nem continue).
    """
    stocks_list(page)
    page.route(ORDERS_GLOB, lambda route: None)
    open_stock(page)
    page.wait_for_selector('[data-slot="skeleton"]')
    expect(page.get_by_text("Livro de ofertas", exact=True)).to_be_visible()
    expect(page.get_by_role("region", name="Compra")).to_have_count(0)
    expect(page.get_by_role("region", name="Venda")).to_have_count(0)
    dismiss_topic(page)


def book_history(page: Page) -> None:
    """
    Detalhe da PETR4 com a aba "Histórico" do livro aberta. O banco da demo não tem negócio
    fechado na PETR4, então a aba mostra o vazio "Nenhum negócio ainda" (a tabela com a coluna
    "Comprou · vendeu" só aparece com negócios). Sem dado forjado.
    """
    stock_detail(page)
    page.get_by_role("button", name="Histórico", exact=True).click()
    expect(page.get_by_text("Nenhum negócio ainda", exact=True)).to_be_visible()


def book_error(page: Page) -> None:
    """
    Detalhe da PETR4 quando `GET /api/variable-income/PETR4/orders` falha: a resposta é forjada
    com status 500 e o corpo de erro da API. O card diz que não deu para carregar o livro e oferece
    "Tentar de novo". Sem ordens do jogador, o erro é o que aparece.
    """
    stocks_list(page)
    fulfill_get(
        page, ORDERS_GLOB, '{"message": "Falha ao consultar o livro."}', status=500
    )
    open_stock(page)
    expect(page.get_by_text("Não deu para carregar o livro.")).to_be_visible(
        timeout=60_000
    )
    expect(
        page.get_by_role("button", name="Tentar de novo", exact=True)
    ).to_be_visible()
    dismiss_topic(page)


def book_empty(page: Page) -> None:
    """
    Detalhe da PETR4 com o livro vazio: `GET /api/variable-income/PETR4/orders` responde `[]`.
    A aba de ofertas mostra "Sem ofertas hoje" e conta "Ofertas · 0".
    Dado forjado: a resposta do livro é uma lista vazia.
    """
    stocks_list(page)
    fulfill_get(page, ORDERS_GLOB, "[]")
    open_stock(page)
    page.wait_for_load_state("networkidle")
    expect(page.get_by_text("Sem ofertas hoje")).to_be_visible()
    expect(page.get_by_role("button", name="Ofertas · 0", exact=True)).to_be_visible()
    dismiss_topic(page)


def book_long_text(page: Page) -> None:
    """
    Detalhe da PETR4 com números grandes no livro: preços de 4 dígitos (R$ 1.234,55 e R$ 1.234,57)
    e quantidades de 8 dígitos (87.650.000, 123.460.000 e 98.770.000), e um jogador com apelido longo.
    A página não pode ganhar rolagem horizontal: o nome longo fica truncado na linha.
    Dado forjado: a resposta real de `GET /api/variable-income/PETR4/orders` ganha três ordens na
    frente (duas compras e uma venda), copiadas de uma ordem real e com preço, quantidade e nome trocados.
    """
    stock_detail(page)
    orders = real_orders(page)
    assert orders, "o livro real da PETR4 veio vazio: não há ordem para usar de modelo"
    base = orders[0] | {
        "player_color": None,
        "owner": "player",
        "order_type": "limit",
        "status": "pending",
        "placed_on": FORGED_DATE,
    }
    forged = [
        base
        | {
            "id": "forjada-compra-longa",
            "player_nickname": LONG_NICKNAME,
            "action": "buy",
            "limit_price": 1234.55,
            "size": "87650000",
            "remaining": "87650000",
        },
        base
        | {
            "id": "forjada-compra",
            "player_nickname": "Ana",
            "action": "buy",
            "limit_price": 1234.5,
            "size": "98770000",
            "remaining": "98770000",
        },
        base
        | {
            "id": "forjada-venda",
            "player_nickname": "Bruno",
            "action": "sell",
            "limit_price": 1234.57,
            "size": "123460000",
            "remaining": "123460000",
        },
    ]
    fulfill_get(page, ORDERS_GLOB, json.dumps(forged + orders))
    reload_detail(page)
    expect(page.get_by_text(LONG_NICKNAME).first).to_be_visible()
    fits = page.evaluate(
        "() => document.documentElement.scrollWidth <= document.documentElement.clientWidth"
    )
    assert fits, (
        "a página ganhou rolagem horizontal com o livro de números e nomes longos"
    )


# As gestoras: a partida com a expansão ligada e a gestora do host em cada fase da vida dela
FUND_NAME = "Aurora Gestão"
FUND_TICKER = "AURO11"
# Governo & Política exige 5 anos de partida: os CSVs da demo começam em jan 2021
GOVERNMENT_RULES = {
    "start_date": "2021-01-05",
    "end_date": "2026-01-05",
    "first_election": "2022-10-02",
}
# A ação que as receitas marcam como estatal, com 51% do governo
STATE_COMPANY_TICKER = "PETR4"
STATE_COMPANY_GOVERNMENT_SHARE = "0.51"
STATE_COMPANY_SHARES = 13_000_000_000
# O dia em que a carteira do presidente deixa de estar congelada, nas receitas que forjam o governo
FROZEN_UNTIL = "2023-01-01"
# Fases da gestora, da recém-fundada à oferta já encerrada
FUND_STAGES = ("founded", "contributed", "offer-open", "offer-closed")


def host_login(page: Page) -> None:
    """Entra com o nickname do host e espera o app abrir: o lobby ou a partida ativa."""
    open_login(page)
    page.get_by_label("Seu nickname").fill(demo_settings()["host"]["nickname"])
    page.get_by_role("button", name="Entrar").click()
    returning = page.get_by_role("button", name="Sou eu, entrar")
    lobby = page.get_by_role(
        "button",
        name=re.compile(r"^(Iniciar nova simulação|Continuar|Escolher partida salva)"),
    )
    portfolio = page.get_by_role("heading", name="Carteira")
    returning.or_(lobby).or_(portfolio).first.wait_for()
    if returning.is_visible():
        returning.click()
    page.wait_for_url(re.compile(r"/(lobby)?$"))


def api_json(page: Page, path: str) -> Any:
    response = page.request.get(urljoin(page.url, path))
    if not response.ok:
        raise RuntimeError(f"GET {path}: HTTP {response.status}")
    return response.json()


def api_send(page: Page, method: str, path: str, data: dict | None = None) -> None:
    response = page.request.fetch(urljoin(page.url, path), method=method, data=data)
    if not response.ok:
        raise RuntimeError(
            f"{method} {path}: HTTP {response.status} {response.text()[:300]}"
        )


def fund_stage(funds: list[dict], nickname: str, name: str) -> str | None:
    """A fase da gestora `name` do jogador, lida da lista da sala; nula quando ela não existe."""
    mine = next(
        (
            fund
            for fund in funds
            if fund["manager_nickname"] == nickname and fund["name"] == name
        ),
        None,
    )
    if mine is None:
        return None
    if mine["offer_closed_on"] is not None:
        return "offer-closed"
    if mine["listed_on"] is not None:
        return "offer-open"
    return "contributed" if float(mine["quotas"]) > 0 else "founded"


def fund_matches(page: Page, nickname: str, fund_name: str, stage: str) -> bool:
    """A sala já está na `stage` pedida: sem nenhuma gestora do jogador (`none`) ou com a `fund_name` nessa fase."""
    funds = api_json(page, "/api/funds")
    if stage == "none":
        return not any(fund["manager_nickname"] == nickname for fund in funds)
    return fund_stage(funds, nickname, fund_name) == stage


def fund_match(
    page: Page,
    *,
    funds: bool = True,
    stage: str = "founded",
    government: bool = True,
    game_type: str = "GOAL_RACE",
    fund_name: str = FUND_NAME,
    ticker: str = FUND_TICKER,
    state_company: bool = False,
    government_intensity: str = "REAL",
    life_enabled: bool = False,
    derivatives: bool = False,
    fresh: bool = False,
    extra_rules: dict | None = None,
) -> None:
    """
    Leva o host a uma partida com as regras pedidas e, com `funds`, a gestora dele na
    `stage` pedida (`none`: a expansão ligada e o host sem gestora). A partida que já está aberta com essas regras e nessa fase é reaproveitada;
    senão ela é encerrada e uma nova nasce pela API das regras, a mesma que o formulário chama.
    Com `state_company`, a PETR4 nasce estatal na partida; sem ele, comum. A partida copia as
    marcações da base na criação, e a base só muda fora de uma partida: a marcação se grava a cada
    partida nova, logo antes da criação, e a partida aberta se reaproveita quando a PETR4 dela está
    como o pedido.
    A gestora nasce por `POST /api/funds`, recebe caixa da carteira (R$ 5.000, a 100 por cota) e
    abre a oferta de 20 cotas, como o gestor faria nos diálogos.
    """
    host_login(page)
    nickname = demo_settings()["host"]["nickname"]
    status = api_json(page, "/api/simulation/status")
    running = status.get("simulation")
    if running:
        same_rules = (
            running["funds_enabled"] == funds
            and running["government_enabled"] == government
            and running["government_intensity"] == government_intensity
            and running["life_enabled"] == life_enabled
            and running["derivatives_enabled"] == derivatives
            and running["game_type"] == game_type
            and (STATE_COMPANY_TICKER in state_owned_tickers(page)) == state_company
        )
        # Sem a expansão a lista de gestoras recusa o pedido: só se consulta com as regras iguais
        same_fund = (
            not fresh
            and same_rules
            and (not funds or fund_matches(page, nickname, fund_name, stage))
        )
        if same_fund:
            page.goto("/")
            page.get_by_role("heading", name="Carteira").wait_for()
            page.wait_for_load_state("networkidle")
            dismiss_topic(page)
            return
        api_send(page, "POST", "/api/simulation/stop")
    page.goto("/lobby")
    page.get_by_role("button", name="Minha preparação").wait_for()
    current_settings = api_json(page, "/api/simulation/settings")
    if current_settings["selected_simulation_id"] is not None:
        raise RuntimeError(
            "Há uma partida salva selecionada: as regras não mudam pela API."
        )
    rules = (
        current_settings["simulation"]
        | {
            "game_type": game_type,
            "funds_enabled": funds,
            "government_enabled": government,
            "government_intensity": government_intensity,
            "life_enabled": life_enabled,
            "derivatives_enabled": derivatives,
            "first_election": None,
        }
        | (GOVERNMENT_RULES if government else {})
        | (extra_rules or {})
    )
    api_send(page, "PUT", "/api/simulation/settings", rules)
    # A gestora nasce só pelos passos desta receita: o perfil não funda nada no 1º dia
    api_send(
        page,
        "PUT",
        "/api/simulation/players/me/fund-preparation",
        {"kind": "NONE"},
    )
    if state_company:
        mark_state_company(page, STATE_COMPANY_TICKER)
    else:
        api_send(
            page, "DELETE", f"/api/import-assets/stocks/{STATE_COMPANY_TICKER}/state"
        )
    api_send(page, "POST", "/api/simulation/create", rules)
    if funds and stage != "none":
        api_send(
            page,
            "POST",
            "/api/funds",
            {
                "name": fund_name,
                "ticker": ticker,
                "management_fee": "0.02",
                "performance_fee": "0.2",
            },
        )
        fund_id = api_json(page, "/api/funds")[0]["id"]
        steps = FUND_STAGES.index(stage)
        if steps >= 1:
            api_send(
                page,
                "POST",
                f"/api/funds/{fund_id}/contributions",
                {"cash": "5000", "stocks": []},
            )
        if steps >= 2:
            api_send(page, "POST", f"/api/funds/{fund_id}/offer", {"quotas": 20})
        if steps >= 3:
            api_send(page, "DELETE", f"/api/funds/{fund_id}/offer")
    page.goto("/")
    page.get_by_role("heading", name="Carteira").wait_for()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def derivatives_match(page: Page, *, shares: int = 200) -> None:
    """Partida nova com a regra Opções e futuros ligada e `shares` ações da PETR4 compradas a mercado."""
    fund_match(
        page,
        funds=False,
        stage="none",
        government=False,
        derivatives=True,
        fresh=True,
        # As opções pedem três meses de preço antes do primeiro pregão da partida
        extra_rules={
            "start_date": "2023-01-02",
            "starting_cash": "100000",
            "goal_net_worth": "1000000",
        },
    )
    if shares:
        api_send(
            page,
            "POST",
            "/api/variable-income/PETR4/orders",
            {"type": "market", "action": "buy", "quantity": shares},
        )


def open_options_tab(page: Page) -> None:
    page.goto("/variable-income/PETR4?tab=options")
    page.get_by_text("O que você quer com PETR4?").wait_for()
    page.get_by_text("Preço por ação").wait_for()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def goal(page: Page, title: str) -> None:
    page.get_by_role("button", name=re.compile(f"^{title}")).click()
    page.get_by_text("Preço por ação").wait_for()
    page.wait_for_load_state("networkidle")


def open_option(page: Page, kind: str, action: str, series: int) -> None:
    """Negocia um lote da série `series` (da mais barata à mais cara em preço combinado) do primeiro vencimento."""
    expiry = api_json(page, "/api/derivatives/options/PETR4")["expiries"][0]
    listed = [item for item in expiry["series"] if item["kind"] == kind]
    api_send(
        page,
        "POST",
        "/api/derivatives/options/orders",
        {
            "ticker": "PETR4",
            "kind": kind,
            "expiry": expiry["expiry"],
            "strike": listed[series]["strike"],
            "action": action,
            "quantity": 100,
        },
    )


def open_future(page: Page, contract: str, action: str) -> None:
    contracts = api_json(page, "/api/derivatives/futures")["contracts"]
    chosen = next(item for item in contracts if item["contract"] == contract)
    api_send(
        page,
        "POST",
        "/api/derivatives/futures/orders",
        {
            "contract": contract,
            "expiry": chosen["expiry"],
            "action": action,
            "quantity": 1,
        },
    )


def options_protect(page: Page) -> None:
    """Aba Opções da PETR4 com 200 ações: a boleta de proteção."""
    derivatives_match(page)
    open_options_tab(page)
    goal(page, "Proteger as ações")


def options_covered_sale(page: Page) -> None:
    """Aba Opções com a venda de call coberta pelas ações."""
    derivatives_match(page)
    open_options_tab(page)
    goal(page, "Vender uma promessa")


def options_naked_confirm(page: Page) -> None:
    """Venda de call sem as ações, com o diálogo de confirmação aberto."""
    derivatives_match(page, shares=0)
    open_options_tab(page)
    goal(page, "Vender uma promessa")
    page.get_by_role("button", name=re.compile(r"^Vender \d")).click()
    page.get_by_role("alertdialog").wait_for()


def options_positions(page: Page) -> None:
    """Aba Opções com uma put comprada e uma call vendida em carteira."""
    derivatives_match(page)
    open_option(page, "PUT", "buy", 1)
    open_option(page, "CALL", "sell", -2)
    open_options_tab(page)
    page.get_by_text("Suas opções de PETR4").wait_for()


def futures_empty(page: Page) -> None:
    """Página Futuros sem posição."""
    derivatives_match(page, shares=0)
    page.goto("/futures")
    page.get_by_text("Contratos", exact=True).first.wait_for()
    page.get_by_text("Valor movimentado").wait_for()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def futures_position(page: Page) -> None:
    """Página Futuros com um contrato de bolsa comprado e um de dólar vendido, alguns pregões depois."""
    derivatives_match(page, shares=0)
    open_future(page, "INDEX", "buy")
    open_future(page, "DOLLAR", "sell")
    page.goto("/futures")
    page.get_by_text("Valor movimentado").wait_for()
    api_send(page, "POST", "/api/set-speed", {"speed": 10})
    expect(page.locator("header").first).to_contain_text(
        re.compile(r"(09|1\d) jan 2023"), timeout=60_000
    )
    api_send(page, "POST", "/api/set-speed", {"speed": 0})
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def futures_short_of_cash(page: Page) -> None:
    """Página Futuros com o caixa quase todo em ações: a boleta diz quanto falta."""
    derivatives_match(page, shares=0)
    api_send(
        page,
        "POST",
        "/api/variable-income/PETR4/orders",
        {"type": "market", "action": "buy", "max_size": True},
    )
    page.goto("/futures")
    page.get_by_text(re.compile(r"^Faltam R\$")).wait_for()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def portfolio_derivatives(page: Page) -> None:
    """Carteira na aba Opções e futuros, com uma put, uma call vendida e um contrato de bolsa."""
    derivatives_match(page)
    open_option(page, "PUT", "buy", 1)
    open_option(page, "CALL", "sell", -2)
    open_future(page, "INDEX", "buy")
    page.goto("/")
    page.get_by_role("tab", name=re.compile("Opções e futuros")).click()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def patch_get(
    page: Page, glob: str | re.Pattern[str], change: Callable[[dict | list], None]
) -> None:
    """
    Dado forjado sobre o dado real: os `GET` de `glob` vão ao servidor e a resposta volta
    depois de `change` alterar o JSON no lugar; os outros métodos seguem sem alteração.
    """

    def handle(route: Route) -> None:
        if route.request.method != "GET":
            route.continue_()
            return
        response = route.fetch()
        body = response.json()
        change(body)
        route.fulfill(response=response, body=json.dumps(body))

    page.route(glob, handle)


def hang_get(page: Page, glob: str | re.Pattern[str]) -> None:
    """A rota nunca responde: a consulta fica carregando."""
    page.route(glob, lambda route: None)


# Camadas em portal: o menu e a dica do design system
MENU_LAYER = '[role="menu"]'
TOOLTIP_LAYER = '[data-slot="tooltip-content"]'
STATE_GLOB = "**/api/get-simulation-state"
ACCOUNTS_GLOB = "**/api/funds/accounts"
PENDING_GLOB = "**/api/pending"
GOVERNMENT_GLOB = "**/api/government"


def forge_running_speed(page: Page, speed: int = 10) -> None:
    """Dado forjado: o estado da simulação responde rodando na velocidade pedida (a partida da receita fica pausada)."""

    def change(state: dict | list) -> None:
        assert isinstance(state, dict)
        state["speed"] = speed

    patch_get(page, STATE_GLOB, change)


def forge_president(page: Page) -> None:
    """
    Dado forjado: o host governa. O painel do governo responde `is_president` com a carteira
    congelada até `FROZEN_UNTIL`, e as contas do caixa trazem o mesmo congelamento.
    """

    def panel(body: dict | list) -> None:
        assert isinstance(body, dict)
        body["is_president"] = True
        body["computer_until_inauguration"] = False
        body["portfolio"] = {
            "nickname": demo_settings()["host"]["nickname"],
            "total_networth": "18420.35",
            "frozen_until": FROZEN_UNTIL,
            "slices": [],
            "interests": [],
        }

    def accounts(body: dict | list) -> None:
        assert isinstance(body, list)
        for account in body:
            account["frozen_until"] = FROZEN_UNTIL

    patch_get(page, GOVERNMENT_GLOB, panel)
    patch_get(page, ACCOUNTS_GLOB, accounts)


def open_stocks(page: Page) -> None:
    """A página Renda variável, que o board da topbar desenha: o título da topbar vem dela."""
    sidebar(page, "Renda variável").click()
    page.get_by_role("row", name=re.compile(r"^PETR4")).wait_for()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def reload_stocks(page: Page) -> None:
    """Recarrega a Renda variável com as rotas forjadas já ligadas: a topbar pede o dado de novo."""
    page.reload()
    page.get_by_role("row", name=re.compile(r"^PETR4")).wait_for()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def adopt_layer(page: Page, layer_selector: str, into: str = "header") -> None:
    """
    A camada flutuante aberta (menu, dica) achada por `layer_selector` passa para dentro de `into`: o
    retrato da tela parte de uma raiz só, e o board desenha a camada dentro da topbar. A camada
    segue na mesma posição da tela: o novo pai muda o ponto de referência do posicionamento, e
    o deslocamento que isso causa volta pelo `left`/`top` do posicionador.
    """
    moved = page.evaluate(
        """([selector, into]) => {
            const layer = document.querySelector(selector);
            const target = document.querySelector(into);
            if (!layer || !target) return false;
            let top = layer;
            while (top.parentElement && top.parentElement !== document.body) top = top.parentElement;
            if (target.contains(top)) return true;
            const before = layer.getBoundingClientRect();
            target.appendChild(top);
            const after = layer.getBoundingClientRect();
            let positioner = layer;
            while (positioner !== top && getComputedStyle(positioner).position !== "absolute") {
                positioner = positioner.parentElement;
            }
            positioner.style.left = `${before.x - after.x}px`;
            positioner.style.top = `${before.y - after.y}px`;
            return true;
        }""",
        [layer_selector, into],
    )
    assert moved, f"nenhuma camada {layer_selector} aberta para levar a {into}"


def topbar_open(page: Page, **match) -> None:
    """A Renda variável aberta numa partida com as regras de `match`, pausada."""
    fund_match(page, **match)
    open_stocks(page)


# O nome mais longo que a sala aceita (40 letras): o rótulo do caixa corta com reticências
LONG_FUND_NAME = "Fundo Multiestratégia Patrimonial Rafael"
LONG_FUND_CASH = "12345678901.23"


def cash_button(page: Page) -> Locator:
    """O botão do caixa na topbar: abre o menu "Operar com" quando há mais de uma conta."""
    return page.locator("header").get_by_role("button", name=re.compile(r"Caixa ·"))


def open_account_menu(page: Page) -> None:
    """Abre o menu "Operar com" e o leva para dentro da topbar, onde o retrato o alcança."""
    cash_button(page).click()
    page.get_by_role("menu").get_by_text("Operar com").wait_for()
    adopt_layer(page, MENU_LAYER)


def topbar_default(page: Page) -> None:
    """
    Topbar a 1920 com tudo ligado (gestora, governo do computador, corrida à meta) na conta
    pessoal, rodando a dez vezes. Dado forjado: o estado da simulação responde a velocidade 10 (a
    partida da receita fica pausada).
    """
    topbar_open(page)
    forge_running_speed(page)
    reload_stocks(page)
    expect(
        page.locator("header").get_by_role("button", name="Pausar simulação")
    ).to_be_visible()


def topbar_1366(page: Page) -> None:
    """Como topbar/padrao, a 1366 de largura: o selo do governo vira ícone e uma palavra e a topbar fica numa linha só."""
    topbar_default(page)
    page.set_viewport_size({"width": 1366, "height": 768})
    expect(page.locator("header").get_by_text("Computador", exact=True)).to_be_visible()
    one_row = page.evaluate("() => document.querySelector('header').offsetHeight <= 80")
    assert one_row, "a topbar a 1366 passou de uma linha"


def topbar_paused(page: Page) -> None:
    """Topbar pausada: o jogador pausa a partida que corria a dez vezes, e a data vira "Pausado" sobre o âmbar com o play no lugar do pause."""
    topbar_open(page)
    api_send(page, "POST", "/api/set-speed", {"speed": 10})
    reload_stocks(page)
    page.get_by_role("button", name="Pausar simulação").click()
    expect(page.locator("header").get_by_role("status")).to_contain_text("Pausado")
    expect(page.get_by_role("button", name="Retomar simulação")).to_be_visible()


def topbar_pip_hint(page: Page) -> None:
    """Como topbar/padrao, com a dica do tracinho de dez vezes aberta por hover: a velocidade, a tecla do tracinho e o atalho de pausa."""
    topbar_default(page)
    page.get_by_role("button", name=f"Velocidade 10{TIMES}").hover()
    tooltip = page.locator(TOOLTIP_LAYER)
    expect(tooltip).to_contain_text("tecla")
    expect(tooltip).to_contain_text("Espaço")
    adopt_layer(page, TOOLTIP_LAYER)


def topbar_menu_open(page: Page) -> None:
    """Como topbar/padrao, com o menu "Operar com" aberto: a carteira pessoal marcada e a gestora na lista."""
    topbar_default(page)
    open_account_menu(page)
    expect(page.get_by_role("menu").get_by_text(FUND_NAME)).to_be_visible()


def topbar_operating_fund(page: Page) -> None:
    """Topbar operando a gestora, escolhida no menu "Operar com": rótulo e valor na cor dela e a faixa sob a topbar."""
    topbar_default(page)
    cash_button(page).click()
    page.get_by_role("menuitem", name=re.compile(FUND_NAME)).click()
    expect(page.get_by_text("Você está operando a")).to_be_visible()
    expect(cash_button(page)).to_contain_text(FUND_NAME)
    page.wait_for_load_state("networkidle")


def forge_governing(page: Page) -> None:
    """Como topbar/padrao, com o host governando: carteira congelada (dado forjado em `/api/government` e `/api/funds/accounts`)."""
    topbar_open(page)
    forge_running_speed(page)
    forge_president(page)
    reload_stocks(page)
    expect(
        page.locator("header").get_by_role("img", name=re.compile("^Congelada até"))
    ).to_be_visible()


def topbar_governing_hint(page: Page) -> None:
    """Dado forjado: o host governa (carteira congelada). A dica do cadeado, no rótulo do caixa, aberta por hover."""
    forge_governing(page)
    page.locator("header").get_by_role(
        "img", name=re.compile("^Congelada até")
    ).first.hover()
    tooltip = page.locator(TOOLTIP_LAYER)
    expect(tooltip).to_contain_text("Você governa")
    adopt_layer(page, TOOLTIP_LAYER)


def topbar_governing_menu(page: Page) -> None:
    """Dado forjado: o host governa (carteira congelada). O menu "Operar com" aberto, com as duas contas congeladas e o rodapé que diz isso."""
    forge_governing(page)
    open_account_menu(page)
    expect(
        page.get_by_role("menu").get_by_text("As contas estão congeladas até")
    ).to_be_visible()


def topbar_overdraft(page: Page) -> None:
    """
    Topbar do viver de renda sem gestoras, com o caixa negativo: o rótulo vira "Cheque especial"
    com o juro. Dado forjado: o estado da simulação responde o caixa pessoal negativo.
    """
    topbar_open(
        page, funds=False, game_type="FINANCIAL_INDEPENDENCE", life_enabled=True
    )

    def change(state: dict | list) -> None:
        assert isinstance(state, dict)
        state["cash"] = "-4210"
        state["speed"] = 10

    patch_get(page, STATE_GLOB, change)
    reload_stocks(page)
    expect(page.locator("header").get_by_text("Cheque especial")).to_be_visible()


def topbar_long_fund_name(page: Page) -> None:
    """
    Topbar a 1366 operando uma gestora de nome no limite de 40 letras e caixa de 11 dígitos:
    o rótulo corta com reticências e o selo do governo fica curto. Dado forjado: o caixa da
    gestora em `/api/funds/accounts`.
    """
    topbar_open(page, fund_name=LONG_FUND_NAME, ticker="FMPR11")
    forge_running_speed(page)

    def change(accounts: dict | list) -> None:
        assert isinstance(accounts, list)
        for account in accounts:
            if account["fund_id"] is not None:
                account["cash"] = LONG_FUND_CASH

    patch_get(page, ACCOUNTS_GLOB, change)
    reload_stocks(page)
    page.set_viewport_size({"width": 1366, "height": 768})
    cash_button(page).click()
    page.get_by_role("menuitem", name=re.compile("^Fundo Multi")).click()
    expect(page.get_by_text("Você está operando a")).to_be_visible()
    page.wait_for_load_state("networkidle")


def topbar_classic(page: Page) -> None:
    """Topbar da partida clássica: sem gestora, sem governo e sem corrida à meta."""
    topbar_open(page, funds=False, government=False, game_type="CLASSIC")
    forge_running_speed(page)
    reload_stocks(page)
    expect(page.locator("header").get_by_text("Meta")).to_have_count(0)


def topbar_loading(page: Page) -> None:
    """Dado forjado: o estado da simulação nunca responde, e a data e o caixa ficam em esqueleto."""
    topbar_open(page)
    hang_get(page, STATE_GLOB)
    page.reload()
    page.locator("header").get_by_role("heading").wait_for()


# A gestora de outro jogador, vista pelo host: o dono do cartão é a Duda
OTHER_MANAGER_ID = 999_999
FUND_DETAIL_PATTERN = re.compile(r"/api/funds/\d+$")
FUNDS_LIST_PATTERN = re.compile(r"/api/funds$")


def open_funds_page(page: Page) -> None:
    """A página das gestoras: a da gestora do host quando ele tem uma, senão o convite e a lista da sala."""
    nickname = demo_settings()["host"]["nickname"]
    mine = next(
        (
            fund
            for fund in api_json(page, "/api/funds")
            if fund["manager_nickname"] == nickname
        ),
        None,
    )
    page.goto(f"/funds/{mine['id']}" if mine else "/funds")
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def fund_page(page: Page, stage: str, **match) -> None:
    """A página da gestora do host na fase `stage`, aberta pelo menu Gestoras."""
    fund_match(page, stage=stage, **match)
    open_funds_page(page)
    page.locator(CONTENT).get_by_role(
        "heading", name=match.get("fund_name", FUND_NAME)
    ).wait_for()


def open_fund_tab(page: Page, tab: str, ready: str | None = None) -> None:
    """A aba `tab` da página da gestora, aberta pelo rótulo; com `ready`, espera esse texto dela."""
    page.get_by_role("tab", name=re.compile(rf"^{tab}")).click()
    if ready:
        page.get_by_text(ready).first.wait_for()
    page.wait_for_load_state("networkidle")


def fund_tab_page(
    page: Page, stage: str, tab: str, ready: str | None = None, **match
) -> None:
    """A página da gestora do host na fase `stage`, na aba `tab`."""
    fund_page(page, stage, **match)
    open_fund_tab(page, tab, ready)


def funds_none(page: Page) -> None:
    """A página das gestoras de quem ainda não fundou: o convite e a lista da sala."""
    fund_match(page, stage="none")
    open_funds_page(page)
    page.get_by_role("heading", name="Funde a sua gestora").wait_for()


def funds_founded(page: Page) -> None:
    """A gestora fundada junto com a sala: nasce sem caixa nem cotas."""
    fund_page(page, "founded")
    page.get_by_text("Para abrir a gestora").first.wait_for()


def tab_actions(page: Page) -> None:
    """Suas ações do gestor com a oferta pública encerrada."""
    fund_page(page, "offer-closed")
    page.get_by_text("Como gestor").first.wait_for()
    page.wait_for_load_state("networkidle")


def tab_actions_closed(page: Page) -> None:
    """Suas ações da gestora fechada: os três passos para abrir."""
    fund_page(page, "contributed")
    page.get_by_text("Para abrir a gestora").first.wait_for()
    page.wait_for_load_state("networkidle")


def tab_actions_holder(page: Page) -> None:
    """Suas ações de quem só tem cotas (a gestora é de outro jogador)."""
    funds_viewer(page)
    page.get_by_text("Como cotista").first.wait_for()


def tab_result(page: Page) -> None:
    """A aba Resultado da gestora listada, ainda sem mês fechado."""
    fund_tab_page(page, "offer-closed", "Resultado", "O primeiro mês ainda não fechou")


def tab_result_closed(page: Page) -> None:
    """A aba Resultado da gestora fechada: o estado vazio."""
    fund_tab_page(page, "contributed", "Resultado", "A gestora ainda está fechada")


def tab_portfolio(page: Page) -> None:
    """A Carteira do gestor."""
    fund_tab_page(page, "offer-closed", "Carteira", "A carteira hoje")


def turn_off_fund_strategy(page: Page) -> None:
    """Deixa a gestora do host no manual: a partida reaproveitada pode ter vindo de um estado com o automático ligado."""
    fund_id = api_json(page, "/api/funds")[0]["id"]
    api_send(page, "PUT", f"/api/funds/{fund_id}/strategy", {"key": None, "params": {}})


def tab_portfolio_frozen(page: Page) -> None:
    """Dado forjado: o gestor governa, a gestora não tem co-gestor nem estratégia e a carteira fica congelada, com as duas saídas."""

    def change(body: dict | list) -> None:
        assert isinstance(body, dict)
        body["frozen_until"] = FROZEN_UNTIL

    fund_match(page, stage="offer-closed")
    turn_off_fund_strategy(page)
    patch_get(page, FUND_DETAIL_PATTERN, change)
    open_funds_page(page)
    open_fund_tab(page, "Carteira", "Para a carteira seguir enquanto você governa")


def tab_quotas(page: Page) -> None:
    """A aba Cotas: cotistas, emissões e ofertas."""
    fund_tab_page(page, "offer-closed", "Cotas", "Emissões")


def tab_quotas_issuance(page: Page) -> None:
    """Dado forjado: a gestora do host com uma emissão em andamento na preferência (direito do gestor e botão de compra da preferência) e uma emissão antiga encerrada sem venda na tabela Emissões."""

    def change(body: dict | list) -> None:
        assert isinstance(body, dict)
        body["issuance"] = {
            "id": 1,
            "announced_on": "2031-03-03",
            "quotas": "200",
            "price": "100",
            "preference_ends_on": "2031-03-14",
            "ends_on": "2031-03-21",
            "sold": "0",
            "closed_on": None,
            "phase": "preference",
            "raised": "0",
            "my_rights": "40",
            "my_bought": "0",
        }
        body["movements"] = [
            {
                "day": "2030-11-10",
                "type": "issuance_closed",
                "quotas": "0",
                "price": "100",
                "amount": "0",
                "ticker": None,
            },
            *body["movements"],
        ]

    fund_match(page, stage="offer-closed")
    patch_get(page, FUND_DETAIL_PATTERN, change)
    open_funds_page(page)
    open_fund_tab(page, "Cotas", "Emissão de cotas em andamento")


ISSUANCE_PREVIEW_PATTERN = re.compile(r"/api/funds/\d+/issuance/preview")


def issuance_estimate_dialog(page: Page) -> None:
    """Dado forjado: o diálogo de anunciar a emissão com a faixa de captação de bots e Mercado na prévia; o atalho de 50% preenche a quantidade e a dica da faixa abre por hover."""

    def change(body: dict | list) -> None:
        assert isinstance(body, dict)
        body["estimate"] = {
            "quotas_min": "115",
            "quotas_max": "130",
            "raised_min": "11470",
            "raised_max": "12940",
            "commission_min": "30",
            "commission_max": "60",
            "performance": 0.03,
            "premium": 0.1,
        }

    fund_match(page, stage="offer-closed")
    patch_get(page, ISSUANCE_PREVIEW_PATTERN, change)
    open_funds_page(page)
    page.get_by_role("button", name="Abrir emissão").first.click()
    dialog = page.get_by_role("dialog")
    dialog.wait_for()
    dialog.get_by_role("button", name="50%").click()
    dialog.get_by_text("Captação estimada").wait_for()
    dialog.get_by_role("button", name="O que é Captação estimada").hover()
    page.locator('[data-slot="popover-content"]').wait_for()


def preference_dialog(page: Page) -> None:
    """Dado forjado: a gestora do host na preferência da emissão, com o diálogo de compra aberto pelo botão do cartão da aba Cotas; a prévia do servidor não conhece a emissão forjada, então total e Máx ficam vazios."""

    def change(body: dict | list) -> None:
        assert isinstance(body, dict)
        body["issuance"] = {
            "id": 1,
            "announced_on": "2031-03-03",
            "quotas": "200",
            "price": "100",
            "book_price": None,
            "preference_ends_on": "2031-03-14",
            "ends_on": "2031-03-21",
            "sold": "0",
            "closed_on": None,
            "phase": "preference",
            "raised": "0",
            "my_rights": "40",
            "my_bought": "0",
            "estimate": None,
        }

    fund_match(page, stage="offer-closed")
    patch_get(page, FUND_DETAIL_PATTERN, change)
    open_funds_page(page)
    open_fund_tab(page, "Cotas", "Emissão de cotas em andamento")
    page.get_by_role("button", name="Comprar com preferência").click()
    dialog = page.get_by_role("dialog")
    dialog.wait_for()
    dialog.get_by_text("Prazo da preferência").wait_for()


def issuance_no_estimate(page: Page) -> None:
    """Dado forjado: o cartão da sobra com a faixa de captação zerada, dizendo que a gestora rende abaixo do CDI e a cota não tem ágio."""

    def change(body: dict | list) -> None:
        assert isinstance(body, dict)
        body["issuance"] = {
            "id": 1,
            "announced_on": "2031-03-03",
            "quotas": "200",
            "price": "100",
            "book_price": None,
            "preference_ends_on": "2031-03-14",
            "ends_on": "2031-03-21",
            "sold": "0",
            "closed_on": None,
            "phase": "leftover",
            "raised": "0",
            "my_rights": None,
            "my_bought": None,
            "estimate": {
                "quotas_min": "0",
                "quotas_max": "0",
                "raised_min": "0",
                "raised_max": "0",
                "commission_min": "0",
                "commission_max": "0",
                "performance": -0.02,
                "premium": 0,
            },
        }

    fund_match(page, stage="offer-closed")
    patch_get(page, FUND_DETAIL_PATTERN, change)
    open_funds_page(page)
    open_fund_tab(page, "Cotas", "Captação estimada")
    page.get_by_text("a gestora rende 2 pontos abaixo do CDI").wait_for()


class ForgedMonth(NamedTuple):
    """Um mês fechado forjado, em valores por cota."""

    month: date
    profit: float
    paid: float
    rate: float
    quotas: int
    nav: float
    # Quanto R$ 100 do começo valem no fim do mês, na gestora e no CDI
    fund_index: float
    cdi_index: float
    price: float
    fee: float
    cash_short: bool


# Os meses no prejuízo, pelo lucro por cota
FORGED_LOSSES = {(2020, 3): -2.14, (2020, 4): -0.46, (2021, 9): -0.62}
FORGED_LISTED_ON = date(2019, 8, 30)


def month_end(day: date) -> date:
    """O último dia do mês de `day`."""
    return (day.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)


def forged_fund_months() -> list[ForgedMonth]:
    """Três anos de gestora, de set/2019 a ago/2022, sempre os mesmos números."""
    months: list[ForgedMonth] = []
    nav, fund_index, cdi_index = 100.0, 100.0, 100.0
    for index in range(36):
        year, position = divmod(2019 * 12 + 8 + index, 12)
        month = position + 1
        wave = math.sin(index * 0.9)
        profit = FORGED_LOSSES.get(
            (year, month), round(nav / 100 * 0.98 * (1 + 0.35 * wave) + 0.12, 2)
        )
        rate = (
            0.8
            if date(2021, 7, 1) <= date(year, month, 1) <= date(2022, 3, 1)
            else 0.95
        )
        paid = round(profit * rate, 2) if profit > 0 else 0.0
        mark = nav * (0.0012 + 0.011 * math.sin(index * 0.61 + 1))
        end_nav = nav + profit - paid + mark
        fund_index *= (end_nav + paid) / nav
        cdi_index *= 1 + (
            0.0035 if year <= 2020 else 0.0045 if year == 2021 else 0.0092
        )
        nav = end_nav
        months.append(
            ForgedMonth(
                month=date(year, month, 1),
                profit=profit,
                paid=paid,
                rate=rate,
                quotas=18000 if date(year, month, 1) >= date(2021, 3, 1) else 10000,
                nav=round(nav, 2),
                fund_index=fund_index,
                cdi_index=cdi_index,
                price=round(nav * (1.03 + 0.045 * math.sin(index * 0.8)), 2),
                fee=round(nav * 0.00125 + (0.06 if profit > 0.9 else 0), 2),
                cash_short=(year, month) == (2022, 5),
            )
        )
    return months


def money(value: float) -> str:
    return f"{value:.2f}"


def forged_month_result(item: ForgedMonth) -> dict:
    """O mês como as rotas de resultado o devolvem."""
    return {
        "month": item.month.isoformat(),
        "profit": money(item.profit * item.quotas),
        "paid": money(item.paid * item.quotas),
        "rate": str(item.rate),
        "profit_per_quota": money(item.profit),
        "paid_per_quota": money(item.paid),
        "cash_short": item.cash_short,
    }


def forged_totals(months: list[ForgedMonth]) -> dict:
    return {
        "profit": money(sum(item.profit * item.quotas for item in months)),
        "paid": money(sum(item.paid * item.quotas for item in months)),
        "profit_per_quota": money(sum(item.profit for item in months)),
        "paid_per_quota": money(sum(item.paid for item in months)),
    }


def forged_period(months: list[ForgedMonth], count: int) -> dict:
    """O período dos `count` últimos meses, com R$ 100 no fim do mês anterior a eles."""
    window = months[-count:]
    before = months[-count - 1] if count < len(months) else None
    fund_base = before.fund_index if before else 100.0
    cdi_base = before.cdi_index if before else 100.0
    start = month_end(before.month) if before else FORGED_LISTED_ON
    points = [{"day": start.isoformat(), "fund": "100.00", "cdi": "100.00"}] + [
        {
            "day": month_end(item.month).isoformat(),
            "fund": money(item.fund_index / fund_base * 100),
            "cdi": money(item.cdi_index / cdi_base * 100),
        }
        for item in window
    ]
    return {
        "points": points,
        "fund_return": str(round(window[-1].fund_index / fund_base - 1, 4)),
        "cdi_return": str(round(window[-1].cdi_index / cdi_base - 1, 4)),
    }


def forged_positions(net_worth: float) -> list[dict]:
    """A carteira forjada: três ações, uma renda fixa, um título do Tesouro, o caixa e a garantia de uma venda a descoberto."""
    rows = [
        ("PETR4", "Petrobras", "stocks", "4200", 0.19),
        ("VALE3", "Vale", "stocks", "2100", 0.15),
        ("ITUB4", "Itaú Unibanco", "stocks", "5000", 0.12),
        (None, "CDB Banco Meridiano 112% do CDI", "fixed_income", None, 0.27),
        (None, "Tesouro IPCA+ 2029", "treasury", None, 0.14),
        (None, "Caixa", "cash", None, 0.10),
        ("MGLU3", "Magazine Luiza, vendida", "collateral", "9000", 0.03),
    ]
    return [
        {
            "ticker": ticker,
            "name": name,
            "asset_class": asset_class,
            "quantity": quantity,
            "value": money(net_worth * fraction),
            "fraction": str(fraction),
        }
        for ticker, name, asset_class, quantity, fraction in rows
    ]


def forge_fund_history(page: Page) -> None:
    """
    Dado forjado: a gestora do host com três anos de meses fechados, três deles no prejuízo, o
    número de cotas mudando em março de 2021 e a carteira em quatro classes. A partida nova não
    fechou mês: o resultado, o retorno, a carteira do mês e a página vêm prontos.
    """
    months = forged_fund_months()
    last = months[-1]
    net_worth = last.nav * last.quotas
    positions = forged_positions(net_worth)
    composition = [
        {
            "asset_class": asset_class,
            "value": money(net_worth * fraction),
            "fraction": str(fraction),
        }
        for asset_class, fraction in [
            ("stocks", 0.46),
            ("fixed_income", 0.27),
            ("treasury", 0.14),
            ("cash", 0.10),
            ("collateral", 0.03),
        ]
    ]

    def change(body: dict | list) -> None:
        assert isinstance(body, dict)
        body["listed_on"] = FORGED_LISTED_ON.isoformat()
        body["manager_since"] = date(2019, 8, 1).isoformat()
        body["nav"] = money(last.nav)
        body["price"] = money(last.price)
        body["quotas"] = str(last.quotas)
        body["my_quotas"] = "9500"
        body["management_fee"] = "0.015"
        body["performance_fee"] = "0.2"
        body["composition"] = composition
        body["positions"] = positions
        body["series"] = [
            {
                "day": month_end(item.month).isoformat(),
                "close": money(item.price),
                "nav": money(item.nav),
                "ranking_price": None,
            }
            for item in months
        ]
        body["last_report"] = {
            "day": month_end(last.month).isoformat(),
            "positions": positions,
            "fee_payable": "0",
            "margin_loan": "0",
            "short_obligation": "5400",
        }
        received = sum(item.fee * item.quotas for item in months[-12:])
        body["fees"]["received_12m"] = money(received)
        body["fees"]["received_12m_per_quota"] = money(received / last.quotas)
        body["distribution"].update(
            {
                "rate": "0.95",
                "projected_per_quota": "1.02",
                "projected": money(1.02 * last.quotas),
                "cash": money(net_worth * 0.10),
                "cash_enough": True,
                "cum_date_on": "2022-09-30",
                "pay_on": "2022-10-17",
            }
        )

    def forge_year(route: Route) -> None:
        years = sorted({item.month.year for item in months})
        query = parse_qs(urlparse(route.request.url).query)
        year = int(query["year"][0]) if "year" in query else years[-1]
        chosen = [item for item in months if item.month.year == year]
        previous = [item for item in months if item.month.year == year - 1]
        route.fulfill(
            json={
                "year": year,
                "years": years,
                "months": [forged_month_result(item) for item in chosen],
                "totals": forged_totals(chosen),
                "previous": forged_totals(previous) if previous else None,
            }
        )

    def forge_returns(route: Route) -> None:
        recent = months[-12:]
        route.fulfill(
            json={
                "months": [forged_month_result(item) for item in recent],
                "profitable_months": sum(item.profit > 0 for item in recent),
                "paid_per_quota": money(sum(item.paid for item in recent)),
                "net_worth": money(net_worth),
                "twelve_months": forged_period(months, 12),
                "since_listing": forged_period(months, len(months)),
            }
        )

    def forge_report(route: Route) -> None:
        key = route.request.url.rsplit("/", 1)[-1]
        index = next(
            i for i, item in enumerate(months) if item.month.isoformat().startswith(key)
        )
        item = months[index]
        worth = item.nav * item.quotas
        day = month_end(item.month).isoformat()
        route.fulfill(
            json={
                "month": item.month.isoformat(),
                "months": [other.month.isoformat() for other in months],
                "report": {
                    "day": day,
                    "positions": forged_positions(worth),
                    "fee_payable": "0",
                    "margin_loan": "0",
                    "short_obligation": money(worth * 0.03),
                },
                "loan_debt": "0",
                "nav_start": money(months[index - 1].nav if index else 100),
                "nav_end": money(item.nav),
                "cdi_return": "0.0092",
                "quotas": str(item.quotas),
                "distribution": None,
                "management_fee_paid": money(item.nav * 0.00125 * item.quotas),
                "performance_fee_paid": "0",
                "operations": [
                    {
                        "day": item.month.replace(day=number).isoformat(),
                        "type": kind,
                        "quotas": quantity,
                        "price": None,
                        "amount": amount,
                        "ticker": ticker,
                    }
                    for number, kind, ticker, quantity, amount in [
                        (22, "asset_sell", "VALE3", "500", "38450.00"),
                        (9, "asset_buy", "PETR4", "1200", "36120.00"),
                        (3, "asset_buy", "ITUB4", "800", "21360.00"),
                    ]
                ],
            }
        )

    fund_match(page, stage="offer-closed")
    patch_get(page, FUND_DETAIL_PATTERN, change)
    page.route(re.compile(r"/api/funds/\d+/months(\?.*)?$"), forge_year)
    page.route(re.compile(r"/api/funds/\d+/returns$"), forge_returns)
    page.route(re.compile(r"/api/funds/\d+/reports/[\d-]+$"), forge_report)


def fund_purchase_answers(page: Page) -> None:
    """Dado forjado: a página da cota de uma gestora com três anos de história, com o quadro das quatro perguntas."""
    forge_fund_history(page)
    page.goto(f"/variable-income/{FUND_TICKER}")
    page.get_by_text("Lucro em 11 dos 12").wait_for()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def fund_result_history(page: Page) -> None:
    """Dado forjado: a aba Resultado de uma gestora com três anos de história, vista pelo gestor."""
    forge_fund_history(page)
    open_funds_page(page)
    open_fund_tab(page, "Resultado", "Rendimento pago em 2022")


def fund_portfolio_month(page: Page) -> None:
    """Dado forjado: a aba Carteira no último mês fechado, com os meses antigos atrás de Anteriores e as operações do mês."""
    forge_fund_history(page)
    open_funds_page(page)
    open_fund_tab(page, "Carteira", "A carteira hoje")
    page.get_by_role("group", name="Mês da carteira").get_by_role(
        "button", name="ago", exact=True
    ).click()
    page.get_by_text("Operações de agosto").first.wait_for()
    page.wait_for_load_state("networkidle")


def tab_settings(page: Page) -> None:
    """A aba Configurações do gestor."""
    fund_tab_page(page, "offer-closed", "Configurações", "Taxas")


def forge_audiences(page: Page, **overrides: object) -> None:
    """
    Dado forjado: a gestora Multimercado com parte do dinheiro dos investidores já em cotas de
    gestoras e o desempenho acima do CDI. `overrides` troca campos da gestora.
    """
    groups = [
        ("GROWTH", "growth", "120000", "75000", True),
        ("INCOME_ANY", "income", "60000", "38000", True),
        ("INCOME_STOCK", "income", "30000", "18000", False),
        ("INCOME_CONSERVATIVE", "income", "30000", "12000", False),
    ]

    def change(body: dict | list) -> None:
        assert isinstance(body, dict)
        body["leverage"]["risk_type"] = "MULTIMARKET"
        body["investor_money"] = {
            "total": "240000",
            "free": "113000",
            "offer_quotas_covered": None,
            "groups": [
                {
                    "group": group,
                    "audience": audience,
                    "risk_types": ["MULTIMARKET"] if reached else [],
                    "total": total,
                    "free": free,
                    "reached": reached,
                }
                for group, audience, total, free, reached in groups
            ],
        }
        body["audiences"] = {
            "assumed_performance": None,
            "management_fee": body["management_fee"],
            "performance_fee": body["performance_fee"],
            "distribution_rate": body["distribution_rate"],
            "attracts": ["growth"],
            "income_share": 0.5,
            "income_reach": 0.5,
            "income_interest": 0.36,
            "growth_interest": 0.8,
            "drag": "LOW_YIELD",
            "drag_cap_fraction": None,
            "income_months": 12,
            "income_paid_months": 12,
            "income_yield": 0.012,
            "income_cdi": 0.028,
        }
        body.update(overrides)

    patch_get(page, FUND_DETAIL_PATTERN, change)


def audiences_free(page: Page) -> None:
    """O Público das emissões do gestor: a rosca do dinheiro livre e o que se vende de cada R$ 100."""
    forge_audiences(page)
    fund_tab_page(page, "offer-closed", "Configurações", "Livre para esta gestora")
    page.get_by_text("Fica sem comprador").scroll_into_view_if_needed()


def audiences_closed(page: Page) -> None:
    """O cartão na gestora que ainda não foi ao mercado, com o desempenho suposto; mover a régua mostra a prévia sem salvar."""
    fund_tab_page(page, "contributed", "Configurações", "Público das emissões")
    card = page.get_by_text("Se a gestora render 5% acima do CDI")
    expect(card).to_be_visible()
    slider = page.get_by_role("slider", name="Parte distribuída")
    slider.focus()
    for _ in range(3):
        slider.press("PageDown")
    page.get_by_text(re.compile(r"Distribuindo \d+% do lucro")).wait_for()
    page.get_by_text("Fica sem comprador").scroll_into_view_if_needed()


def audiences_reach(page: Page) -> None:
    """A mesma rosca em Geral: o tamanho de cada grupo, com o que fica fora do alcance em listras."""
    audiences_free(page)
    page.get_by_role("button", name="Geral").click()
    page.get_by_text("Fora do alcance do tipo Multimercado").wait_for()


def audiences_viewer(page: Page) -> None:
    """O cartão na coluna estreita da aba Resultado, para quem não é gestor."""
    forge_audiences(page, my_role="viewer")
    fund_tab_page(page, "offer-closed", "Resultado", "Livre para esta gestora")
    page.get_by_text("Fica sem comprador").scroll_into_view_if_needed()


def audiences_issuance(page: Page) -> None:
    """O diálogo de emitir cotas com a barra do dinheiro dos investidores."""
    forge_audiences(page)
    dialog = fund_dialog(page, "offer-closed", "Abrir emissão")
    dialog.get_by_text("de quem não aceita Multimercado").wait_for()


def settings_automatic(page: Page) -> None:
    """A aba Configurações com a gestora no manual: o resumo do automático e o link para a página Estratégias."""
    fund_match(page, stage="offer-closed")
    turn_off_fund_strategy(page)
    open_funds_page(page)
    open_fund_tab(page, "Configurações", "A carteira está no manual")
    expect(page.get_by_role("button", name="Abrir em Estratégias")).to_be_visible()
    page.wait_for_load_state("networkidle")


def settings_automatic_summary(page: Page) -> None:
    """A aba Configurações com uma estratégia operando a gestora: o resumo diz qual e desde quando, e o link leva a Estratégias."""
    fund_match(page, stage="offer-closed")
    fund_id = api_json(page, "/api/funds")[0]["id"]
    name = turn_on_fund_strategy(page, fund_id)
    open_funds_page(page)
    open_fund_tab(page, "Configurações", f"{name} opera a carteira")
    expect(page.get_by_role("button", name="Abrir em Estratégias")).to_be_visible()
    page.wait_for_load_state("networkidle")


def strategies_fund_account(page: Page) -> None:
    """A página Estratégias com a gestora no topo: o link da aba Configurações troca a conta e o cabeçalho diz qual é."""
    fund_match(page, stage="offer-closed")
    turn_off_fund_strategy(page)
    open_funds_page(page)
    open_fund_tab(page, "Configurações", "A carteira está no manual")
    page.get_by_role("button", name="Abrir em Estratégias").click()
    page.wait_for_url(re.compile(r"/strategies$"))
    page.get_by_text("a estratégia opera a carteira dela, não a sua").wait_for()
    expect(page.get_by_text(f"A {FUND_NAME} está no manual")).to_be_visible()
    page.wait_for_load_state("networkidle")


def turn_on_fund_strategy(page: Page, fund_id: int) -> str:
    """Liga na gestora o Rebalanceamento por meta, ou a primeira da lista que aceita os parâmetros padrão, e devolve o nome dela."""
    strategies = api_json(page, "/api/strategies?fund=true")
    strategies.sort(key=lambda strategy: strategy["name"] != "Rebalanceamento por meta")
    for strategy in strategies:
        try:
            api_send(
                page,
                "PUT",
                f"/api/funds/{fund_id}/strategy",
                {"key": strategy["key"], "params": {}},
            )
        except RuntimeError:
            continue
        return strategy["name"]
    raise RuntimeError("Nenhuma estratégia aceitou os parâmetros padrão.")


# Rebalanceamento por meta com três alvos: ações da demo que a partida sempre tem
TARGET_REBALANCE_KEY = "target_rebalance"
THREE_TARGETS = {
    "targets": [
        {"ticker": "PETR4", "target_pct": 40},
        {"ticker": "VALE3", "target_pct": 20},
        {"ticker": "ITUB4", "target_pct": 10},
    ],
    "max_deviation": 5,
    "max_imbalance": 8,
}


def open_target_rebalance(page: Page) -> None:
    """Abre a página Estratégias com o Rebalanceamento por meta escolhido na lista."""
    page.goto("/strategies")
    page.get_by_role(
        "button", name=re.compile(r"^Rebalanceamento por meta")
    ).first.click()
    page.get_by_role("heading", name="Rebalanceamento por meta").wait_for()


def strategies_target_form(page: Page) -> None:
    """
    A página Estratégias com o formulário do Rebalanceamento por meta e três alvos (PETR4 40%,
    VALE3 20%, ITUB4 10%): a linha de baixo soma 70% e deixa 30% para a renda fixa.
    Dado real: os parâmetros vêm do perfil salvo do jogador, com a estratégia desligada.
    """
    start_match(page)
    api_send(page, "PUT", "/api/strategies/me", {"key": None, "params": {}})
    api_send(
        page,
        "PUT",
        f"/api/settings/strategy-params/{TARGET_REBALANCE_KEY}",
        THREE_TARGETS,
    )
    open_target_rebalance(page)
    expect(page.get_by_label("Meta de PETR4")).to_have_value("40")
    expect(page.get_by_label("Meta de VALE3")).to_have_value("20")
    expect(page.get_by_label("Meta de ITUB4")).to_have_value("10")
    expect(page.get_by_text("Metas somam")).to_be_visible()
    expect(page.get_by_role("button", name="Adicionar alvo")).to_be_visible()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def strategies_target_allocation(page: Page) -> None:
    """
    A página Estratégias com o Rebalanceamento por meta ligado nos três alvos: o painel de
    alocação mostra um item por alvo e a renda fixa, cada um com o desvio, e o desbalanceamento
    da carteira contra o limite. Dado real: a estratégia roda na simulação.
    """
    start_match(page)
    api_send(
        page,
        "PUT",
        "/api/strategies/me",
        {"key": TARGET_REBALANCE_KEY, "params": THREE_TARGETS},
    )
    open_target_rebalance(page)
    panel = page.get_by_text("Desbalanceamento da carteira")
    panel.wait_for()
    for label in ("PETR4", "VALE3", "ITUB4", "Renda fixa"):
        expect(page.get_by_text(label, exact=True).first).to_be_visible()
    expect(page.get_by_text(re.compile(r"\d+,\d de 8 p\.p\."))).to_be_visible()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def fund_automatic_presidency(page: Page) -> None:
    """Dado forjado sobre a estratégia real da gestora: o gestor governa e a carteira segue o automático, que o aviso do topo anuncia."""
    fund_match(page, stage="offer-closed")
    fund_id = api_json(page, "/api/funds")[0]["id"]
    turn_on_fund_strategy(page, fund_id)

    def change(body: dict | list) -> None:
        assert isinstance(body, dict)
        body["frozen_until"] = FROZEN_UNTIL

    patch_get(page, FUND_DETAIL_PATTERN, change)
    open_funds_page(page)
    page.get_by_text("No automático até").first.wait_for()
    page.wait_for_load_state("networkidle")


def assembly_tally(total: float, favor: float, against: float) -> dict:
    """O placar em cotas de uma votação: o que falta de abstenção e quantas cotas a favor ainda faltam para vencer."""
    return {
        "in_favor": str(favor),
        "against": str(against),
        "abstention": str(total - favor - against),
        "total": str(total),
        "missing_to_win": str(max(against - favor + 1, 0)),
    }


def assembly_voters(total: float, stances: list[tuple[str, float, str]]) -> list[dict]:
    """Os cotistas jogadores da votação: (apelido, cotas, posição)."""
    return [
        {
            "user_id": 100 + index,
            "nickname": nickname,
            "color": None,
            "quotas": str(quotas),
            "share": str(quotas / total),
            "stance": stance,
            "is_manager": False,
        }
        for index, (nickname, quotas, stance) in enumerate(stances)
    ]


ASSEMBLY_HISTORY = [
    {
        "id": 91,
        "agenda": "REPLACE_MANAGER",
        "status": "KEPT",
        "convener_nickname": "Bia",
        "candidate_nickname": "Bia",
        "previous_manager_nickname": "Ana",
        "started_on": "2026-10-27",
        "closed_on": "2026-11-02",
        "tally": {
            "in_favor": "2",
            "against": "9",
            "abstention": "9",
            "total": "20",
            "missing_to_win": "8",
        },
        "fee": None,
        "effective_on": None,
        "partner_ticker": None,
        "partner_name": None,
        "absorbed": False,
        "merge_shortfall": None,
    },
    {
        "id": 90,
        "agenda": "FEE_INCREASE",
        "status": "APPROVED",
        "convener_nickname": "Ana",
        "candidate_nickname": None,
        "previous_manager_nickname": "Ana",
        "started_on": "2026-06-02",
        "closed_on": "2026-06-08",
        "tally": {
            "in_favor": "9",
            "against": "2",
            "abstention": "9",
            "total": "20",
            "missing_to_win": "0",
        },
        "fee": {
            "management_from": "0.015000",
            "management_to": "0.020000",
            "performance_from": "0.200000",
            "performance_to": "0.200000",
        },
        "effective_on": "2026-07-01",
        "partner_ticker": None,
        "partner_name": None,
        "absorbed": False,
        "merge_shortfall": None,
    },
]


MERGE_PARTNER = {
    "fund_id": 9001,
    "ticker": "BORE11",
    "name": "Boreal Renda",
    "nav": "55.22",
    "cash": "42000.00",
}

MERGE_DETAILS = {
    "mother": {
        "fund_id": 1,
        "ticker": "AURO11",
        "name": "Aurora Gestão",
        "nav": "110.44",
        "cash": "180000.00",
    },
    "daughter": MERGE_PARTNER,
    "is_mother": True,
    "ratio": "0.500000",
    "partner_tally": assembly_tally(40, 20, 8),
    "partner_voted_share": "0.52",
    "partner_in_favor_share": "0.71",
    "exit_quotas": "0",
    "exit_amount": "0.00",
    "shortfall": "0.00",
}


def assembly_current(agenda: str, **over) -> dict:
    """Uma votação aberta como a página a recebe; `over` ajusta o que a cena pede."""
    fee = (
        {
            "management_from": "0.020000",
            "management_to": "0.030000",
            "performance_from": "0.200000",
            "performance_to": "0.200000",
        }
        if agenda == "FEE_INCREASE"
        else None
    )
    return {
        "id": 1 if agenda == "REPLACE_MANAGER" else 2,
        "agenda": agenda,
        "status": "VOTING",
        "convener_user_id": 7,
        "convener_nickname": "Bia",
        "candidate_user_id": 7 if agenda == "REPLACE_MANAGER" else None,
        "candidate_nickname": "Bia" if agenda == "REPLACE_MANAGER" else None,
        "fee": fee,
        "called_on": "2026-11-18",
        "started_on": "2026-11-18",
        "ends_on": "2026-11-24",
        "session": 2,
        "sessions": 5,
        "tally": assembly_tally(20, 6, 4),
        "voters": assembly_voters(20, [("Bia", 6, "favor"), ("Caio", 4, "against")]),
        "non_voting": "5",
        "bots": None,
        "market": None,
        "my_vote": None,
        "can_vote": True,
        "merge": None,
    } | over


def forge_assembly(page: Page, panel: dict, **fund_fields) -> None:
    """Dado forjado: a seção Assembleia da gestora do host vem com o `panel` pedido, e `fund_fields` ajusta o resto da página."""

    def change(body: dict | list) -> None:
        assert isinstance(body, dict)
        body["assembly"] = panel
        body.update(fund_fields)

    patch_get(page, FUND_DETAIL_PATTERN, change)


def assembly_panel(**over) -> dict:
    """O painel da assembleia sem votação aberta: as duas pautas liberadas e o histórico."""
    return {
        "current": [],
        "history": ASSEMBLY_HISTORY,
        "options": [
            {
                "agenda": "REPLACE_MANAGER",
                "can_convene": True,
                "block": None,
                "next_allowed_on": None,
            },
            {
                "agenda": "MERGE",
                "can_convene": False,
                "block": "manager_only",
                "next_allowed_on": None,
            },
            {
                "agenda": "FEE_INCREASE",
                "can_convene": False,
                "block": "manager_only",
                "next_allowed_on": None,
            },
        ],
        "merge_partners": [],
        "convene_quotas": "2",
        "my_quotas": "5",
        "blocked_founding_until": None,
    } | over


def tab_assembly(page: Page) -> None:
    """Dado forjado: uma troca de gestor em votação, vista por um cotista que ainda não votou."""
    fund_match(page, stage="offer-closed")
    forge_assembly(
        page,
        assembly_panel(current=[assembly_current("REPLACE_MANAGER")]),
        manager_user_id=OTHER_MANAGER_ID,
        manager_nickname="Duda",
        my_role="viewer",
        my_quotas="5",
    )
    open_funds_page(page)
    open_fund_tab(page, "Assembleia", "Como a assembleia decide")


def tab_assembly_fee(page: Page) -> None:
    """Dado forjado: um aumento de taxa em votação, visto pelo gestor, que não vota."""
    fund_match(page, stage="offer-closed")
    forge_assembly(
        page,
        assembly_panel(
            current=[
                assembly_current(
                    "FEE_INCREASE",
                    can_vote=False,
                    bots={"quotas": "3", "share": "0.1", "stance": "against"},
                    market={"quotas": "2", "share": "0.0667", "stance": "against"},
                )
            ],
            options=[
                {
                    "agenda": "REPLACE_MANAGER",
                    "can_convene": False,
                    "block": "manager",
                    "next_allowed_on": None,
                },
                {
                    "agenda": "MERGE",
                    "can_convene": False,
                    "block": "no_partner",
                    "next_allowed_on": None,
                },
                {
                    "agenda": "FEE_INCREASE",
                    "can_convene": False,
                    "block": "pending",
                    "next_allowed_on": None,
                },
            ],
        ),
    )
    open_funds_page(page)
    open_fund_tab(page, "Assembleia", "Como a assembleia decide")


def assembly_fee_bots(page: Page) -> None:
    """Dado forjado: um aumento de taxa em votação com bots cotistas e o Mercado a favor no placar, e a dica da regra aberta por hover."""
    fund_match(page, stage="offer-closed")
    forge_assembly(
        page,
        assembly_panel(
            current=[
                assembly_current(
                    "FEE_INCREASE",
                    tally=assembly_tally(100, 60, 5),
                    voters=assembly_voters(
                        100, [("Bia", 10, "favor"), ("Caio", 5, "against")]
                    ),
                    non_voting="35",
                    bots={"quotas": "20", "share": "0.2", "stance": "favor"},
                    market={"quotas": "30", "share": "0.3", "stance": "favor"},
                )
            ],
        ),
        manager_user_id=OTHER_MANAGER_ID,
        manager_nickname="Duda",
        my_role="viewer",
        my_quotas="5",
    )
    open_funds_page(page)
    open_fund_tab(page, "Assembleia", "Como a assembleia decide")
    page.get_by_text("Bots cotistas").wait_for()
    page.get_by_role("button", name="Como bots e Mercado votam").hover()
    page.locator('[data-slot="popover-content"]').wait_for()


def tab_actions_merge(page: Page) -> None:
    """Dado forjado: Suas ações do gestor que gere também a Boreal Renda, com uma fusão já em votação."""
    fund_match(page, stage="offer-closed")
    forge_assembly(
        page,
        assembly_panel(
            options=[
                {
                    "agenda": "REPLACE_MANAGER",
                    "can_convene": False,
                    "block": "manager",
                    "next_allowed_on": None,
                },
                {
                    "agenda": "MERGE",
                    "can_convene": False,
                    "block": "pending",
                    "next_allowed_on": "2026-11-24",
                },
                {
                    "agenda": "FEE_INCREASE",
                    "can_convene": True,
                    "block": None,
                    "next_allowed_on": None,
                },
            ],
            merge_partners=[MERGE_PARTNER],
        ),
    )
    open_funds_page(page)
    page.get_by_text("Como gestor").first.wait_for()
    page.wait_for_load_state("networkidle")


def tab_assembly_merge(page: Page) -> None:
    """Dado forjado: uma fusão em votação vista por um cotista da incorporadora que ainda não votou."""
    fund_match(page, stage="offer-closed")
    forge_assembly(
        page,
        assembly_panel(
            current=[
                assembly_current(
                    "MERGE",
                    id=3,
                    convener_nickname="Duda",
                    convener_user_id=OTHER_MANAGER_ID,
                    merge=MERGE_DETAILS,
                )
            ],
            options=[
                {
                    "agenda": "REPLACE_MANAGER",
                    "can_convene": True,
                    "block": None,
                    "next_allowed_on": None,
                },
                {
                    "agenda": "MERGE",
                    "can_convene": False,
                    "block": "pending",
                    "next_allowed_on": "2026-11-24",
                },
                {
                    "agenda": "FEE_INCREASE",
                    "can_convene": False,
                    "block": "manager_only",
                    "next_allowed_on": None,
                },
            ],
        ),
        manager_user_id=OTHER_MANAGER_ID,
        manager_nickname="Duda",
        my_role="viewer",
        my_quotas="5",
    )
    open_funds_page(page)
    open_fund_tab(page, "Assembleia", "Como a assembleia decide")


def tab_assembly_empty(page: Page) -> None:
    """Dado forjado: sem votação aberta, com votações passadas e a convocação do aumento liberada ao gestor."""
    fund_match(page, stage="offer-closed")
    forge_assembly(
        page,
        assembly_panel(
            options=[
                {
                    "agenda": "REPLACE_MANAGER",
                    "can_convene": False,
                    "block": "manager",
                    "next_allowed_on": None,
                },
                {
                    "agenda": "MERGE",
                    "can_convene": False,
                    "block": "no_partner",
                    "next_allowed_on": None,
                },
                {
                    "agenda": "FEE_INCREASE",
                    "can_convene": True,
                    "block": None,
                    "next_allowed_on": None,
                },
            ]
        ),
    )
    open_funds_page(page)
    open_fund_tab(page, "Assembleia", "Como a assembleia decide")


def funds_closed(page: Page) -> None:
    """A gestora fechada, com as cotas do gestor e sem oferta."""
    fund_page(page, "contributed")


def funds_offer_open(page: Page) -> None:
    """A gestora com a oferta pública aberta, vista pelo gestor."""
    fund_tab_page(page, "offer-open", "Cotas", "Oferta pública em andamento")


def funds_offer_closed(page: Page) -> None:
    """A gestora depois da oferta pública encerrada."""
    fund_tab_page(page, "offer-closed", "Cotas", "Oferta pública encerrada")


def funds_loading(page: Page) -> None:
    """Dado forjado: a lista de gestoras nunca responde e a página fica em esqueleto."""
    fund_match(page, stage="none")
    hang_get(page, FUNDS_LIST_PATTERN)
    page.goto("/funds")
    page.locator('[aria-busy="true"]').first.wait_for()


def funds_error(page: Page) -> None:
    """Dado forjado: a lista de gestoras responde 500 e a página mostra o erro com a nova tentativa."""
    fund_match(page, stage="none")
    fulfill_get(page, FUNDS_LIST_PATTERN, '{"detail": "falha"}', status=500)
    page.goto("/funds")
    page.get_by_role("button", name="Tentar de novo").wait_for()


def funds_long_text(page: Page) -> None:
    """A gestora de nome no limite de 40 letras."""
    fund_page(page, "contributed", fund_name=LONG_FUND_NAME, ticker="FMPR11")


def funds_viewer(page: Page) -> None:
    """
    A gestora de outro jogador vista pelo host, que tem cotas dela. Dado forjado: o gestor
    da gestora é outra pessoa e as cotas do host vêm em `my_quotas`.
    """
    fund_match(page, stage="offer-open")

    def change(body: dict | list) -> None:
        assert isinstance(body, dict)
        body["manager_user_id"] = OTHER_MANAGER_ID
        body["manager_nickname"] = "Duda"
        body["my_role"] = "viewer"
        body["my_quotas"] = "5"
        body["my_value"] = "500"
        body["my_return"] = "0.0812"

    patch_get(page, FUND_DETAIL_PATTERN, change)
    open_funds_page(page)
    page.goto(f"/funds/{api_json(page, '/api/funds')[0]['id']}")
    page.get_by_text("Gerida por Duda").wait_for()
    page.wait_for_load_state("networkidle")


def forge_room(page: Page, rows: Callable[[dict], list[dict]]) -> None:
    """
    Dado forjado sobre a lista da sala: `rows` recebe a gestora real do host (cotas dele em
    `my_quotas`) e devolve a lista que a página recebe; cada gestora forjada é uma cópia dela
    com id, nome e dados próprios.
    """

    def change(body: dict | list) -> None:
        assert isinstance(body, list)
        body[:] = rows(body[0])

    patch_get(page, FUNDS_LIST_PATTERN, change)


def room_fund(base: dict, fund_id: int, **fields: object) -> dict:
    """Uma gestora da sala forjada: cópia de `base` com o `fund_id` e os `fields` pedidos."""
    return base | {
        "id": fund_id,
        "founder_user_id": OTHER_MANAGER_ID,
        "manager_user_id": OTHER_MANAGER_ID,
        "manager_nickname": "Duda",
        "frozen_until": None,
        "leave_until": None,
        "leave_manager_user_id": None,
        "comanager_nicknames": [],
        "i_comanage": False,
        "my_quotas": "0",
        **fields,
    }


def open_room(page: Page) -> None:
    """A lista da sala, aberta pelo endereço dela (quem gere uma gestora também cai nela)."""
    page.goto("/funds")
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)
    page.get_by_role("heading", name="Gestoras da sala").wait_for()
    page.wait_for_load_state("networkidle")


def room_blocks(page: Page) -> None:
    """A sala nos três blocos: o host gere uma, tem cotas de outra e vê duas da sala."""
    fund_match(page, stage="offer-open")
    fund_id = api_json(page, "/api/funds")[0]["id"]

    def decisions(body: dict | list) -> None:
        assert isinstance(body, list)
        body += [
            {
                "key": f"FUND_ASSEMBLY_VOTE:{number}",
                "type": "FUND_ASSEMBLY_VOTE",
                "severity": "WARNING",
                "title": "Votação na gestora",
                "detail": "",
                "resolves": "",
                "loan_id": None,
                "fund_id": fund_id,
            }
            for number in range(3)
        ]

    patch_get(page, PENDING_GLOB, decisions)

    def rows(mine: dict) -> list[dict]:
        return [
            mine | {"my_quotas": "0", "comanager_nicknames": ["Duda"]},
            room_fund(
                mine,
                9001,
                name="Boreal Renda",
                ticker="BORE11",
                manager_nickname="Duda",
                my_quotas="12",
            ),
            room_fund(
                mine,
                9002,
                name="Cerrado Ações",
                ticker="CERR11",
                manager_user_id=OTHER_MANAGER_ID + 1,
                manager_nickname="Caio",
            ),
            room_fund(
                mine,
                9003,
                name="Delta Crédito",
                ticker="DELT11",
                manager_user_id=OTHER_MANAGER_ID + 2,
                manager_nickname="Eva",
            ),
        ]

    forge_room(page, rows)
    open_room(page)


def room_president(page: Page) -> None:
    """O host governa e a gestora dele está em licença: o vice a gere e ela volta no fim do mandato."""
    fund_match(page, stage="offer-open")
    host_id = api_json(page, "/api/funds")[0]["manager_user_id"]

    def rows(mine: dict) -> list[dict]:
        return [
            mine
            | {
                "manager_user_id": OTHER_MANAGER_ID,
                "manager_nickname": "Duda",
                "leave_manager_user_id": host_id,
                "leave_until": FROZEN_UNTIL,
            },
            room_fund(mine, 9002, name="Cerrado Ações", ticker="CERR11"),
        ]

    forge_room(page, rows)
    open_room(page)


def room_two_held(page: Page) -> None:
    """O host gere duas gestoras: a que fundou e a que ganhou da assembleia."""
    fund_match(page, stage="offer-open")
    first = api_json(page, "/api/funds")[0]

    def rows(mine: dict) -> list[dict]:
        return [
            mine,
            room_fund(
                mine,
                9001,
                name="Boreal Renda",
                ticker="BORE11",
                manager_user_id=first["manager_user_id"],
                manager_nickname=first["manager_nickname"],
                manager_since="2003-11-10",
            ),
        ]

    forge_room(page, rows)
    open_room(page)


def found_fund_open(page: Page) -> None:
    """A tela de fundar a gestora, de quem ainda não fundou."""
    fund_match(page, stage="none")
    page.goto("/funds/new")
    page.get_by_role("heading", name="Fundar uma gestora").wait_for()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def found_fund_filled(page: Page) -> None:
    """A fundação com nome, sigla livre e um valor levado do caixa: a conta das cotas ao lado."""
    found_fund_open(page)
    page.get_by_label("Nome da gestora").fill(FUND_NAME)
    page.get_by_label("Sigla da cota").fill("AURO")
    page.get_by_label("Caixa").fill("1000")
    page.get_by_role("button", name="Fundar a Aurora Gestão").wait_for()
    page.wait_for_load_state("networkidle")


def found_fund_ticker_taken(page: Page) -> None:
    """A sigla digitada é a de um ativo da partida: a resposta aparece enquanto o jogador digita."""
    found_fund_open(page)
    page.get_by_label("Sigla da cota").fill("PETR")
    page.get_by_role("status").filter(has_text="já é um ativo da partida").wait_for()


def fund_dialog(page: Page, stage: str, button: str) -> Locator:
    """A página da gestora na fase `stage` com o diálogo do botão `button` aberto."""
    fund_page(page, stage)
    page.get_by_role("button", name=button).first.click()
    dialog = page.get_by_role("dialog")
    dialog.wait_for()
    return dialog


def dialog_offer(page: Page) -> None:
    """Oferta pública: o gestor escolhe quantas cotas a sala pode comprar."""
    dialog = fund_dialog(page, "contributed", "Abrir a oferta")
    dialog.get_by_label("Quantas cotas").fill("20")
    dialog.get_by_text("Você mantém o controle").wait_for()


def dialog_offer_too_big(page: Page) -> None:
    """Oferta que tira o controle do gestor: o aviso troca de cor antes do clique."""
    dialog = fund_dialog(page, "contributed", "Abrir a oferta")
    dialog.get_by_label("Quantas cotas").fill("200")
    dialog.get_by_text("Você perde o controle").wait_for()


def dialog_contribute(page: Page) -> None:
    """Levar da carteira: a gestora fechada recebe caixa do gestor."""
    dialog = fund_dialog(page, "founded", "Levar da carteira")
    dialog.get_by_label("Caixa").fill("1000")


def dialog_fees(page: Page) -> None:
    """Taxas: as duas taxas com o teto da partida e o aviso de que a nova vale no mês seguinte."""
    fund_dialog(page, "contributed", "Conferir taxas")


def dialog_risk_type(page: Page) -> None:
    """Tipo de risco da gestora já listada: a troca vai à assembleia, e o quadro diz como os investidores votariam hoje."""
    fund_tab_page(page, "offer-closed", "Configurações", "Tipo de risco")
    page.get_by_role("button", name="Mudar o tipo").click()
    dialog = page.get_by_role("dialog")
    dialog.get_by_text("Quem gere não vota").wait_for()


def fund_account_stock(page: Page) -> None:
    """A página de uma ação operada pela gestora: o painel de ordem leva a cor dela."""
    topbar_operating_fund(page)
    open_stock(page)
    page.wait_for_load_state("networkidle")


def fund_selling(page: Page) -> None:
    """O gestor digita a quantidade e o preço máximo de uma recompra: a prévia de custo aparece antes do clique."""
    dialog = fund_dialog(page, "offer-closed", "Recomprar")
    dialog.get_by_placeholder("Ex.: 500").fill("49")
    dialog.get_by_placeholder("R$ 0,00").fill("10")
    dialog.get_by_text("Custa até").wait_for()


def fund_governing(page: Page) -> None:
    """Dado forjado: o gestor governa e a gestora não tem co-gestor, então a página dela avisa que a carteira está congelada."""

    def change(body: dict | list) -> None:
        assert isinstance(body, dict)
        body["frozen_until"] = FROZEN_UNTIL

    fund_match(page, stage="contributed")
    turn_off_fund_strategy(page)
    patch_get(page, FUND_DETAIL_PATTERN, change)
    open_funds_page(page)
    page.get_by_text("não tem co-gestor nem estratégia ligada").wait_for()
    page.wait_for_load_state("networkidle")


def fund_frozen_panel(page: Page) -> None:
    """Dado forjado: o host governa e opera pela gestora, então o painel de ordem dela avisa o congelamento."""
    fund_match(page, stage="contributed")
    forge_president(page)
    open_funds_page(page)
    page.locator(CONTENT).get_by_role("heading", name=FUND_NAME).wait_for()
    cash_button(page).click()
    page.get_by_role("menuitem", name=re.compile(FUND_NAME)).click()
    page.get_by_text(f"{FUND_NAME} congelada até").wait_for()
    page.wait_for_load_state("networkidle")


def fund_premium_hint(page: Page) -> None:
    """A página da gestora com a dica do ágio aberta por hover."""
    fund_page(page, "offer-closed")
    page.get_by_role("button", name="O que é Patrimônio por cota").first.hover()
    page.locator('[data-slot="popover-content"]').wait_for()


# A identidade de cada negócio salva no perfil e a rota que grava a escolha da gestora
SAVED_FUND_GLOB = "**/api/settings/fund"
SAVED_BANK_GLOB = "**/api/settings/bank"
SAVED_COMPANY_GLOB = "**/api/settings/company"
FUND_PREPARATION_GLOB = "**/api/simulation/players/me/fund-preparation"
LONG_BANK_NAME = "Banco Cooperativo do Vale do Rio Grande"
LONG_COMPANY_NAME = "Companhia Brasileira de Tecidos e Roupas"


def lobby_fund_tab(
    page: Page,
    *,
    saved: dict | None = None,
    funds: bool = True,
    forge: Callable[[Page], None] | None = None,
    rules: dict | None = None,
) -> None:
    """
    Lobby com o diálogo "Minha preparação" na aba Meus negócios, com o card da gestora aberto.
    Com `saved`, a identidade vai ao perfil e a gestora liga na sala, como a tela faz; sem
    `saved`, o perfil responde vazio (dado forjado em `/api/settings/fund`). A aba abre sempre
    no mesmo ponto, qualquer que seja a rodada anterior.
    """
    lobby_with_professions(page, rules={"funds_enabled": funds} | (rules or {}))
    # Banco e empresa desligados: a sala guarda a escolha da rodada anterior
    for venture in ("bank", "company"):
        api_send(
            page,
            "PUT",
            "/api/simulation/players/me/venture-preparation",
            {"venture": venture, "found": False},
        )
    if funds and saved is not None:
        api_send(page, "PUT", "/api/settings/fund", saved)
    if funds:
        kind = "FOUND" if saved is not None else "NONE"
        api_send(
            page, "PUT", "/api/simulation/players/me/fund-preparation", {"kind": kind}
        )
    if saved is None:
        fulfill_get(page, SAVED_FUND_GLOB, "null")
    if forge is not None:
        forge(page)
    open_ventures_tab(page).locator('label[for="venture-fund"]').click()
    page.wait_for_load_state("networkidle")


def open_ventures_tab(page: Page) -> Locator:
    page.get_by_role("button", name="Minha preparação").click()
    dialog = page.get_by_role("dialog")
    dialog.get_by_role("tab", name=re.compile(r"^Meus negócios")).click()
    return dialog


def lobby_ventures(
    page: Page,
    *,
    names: tuple[str, str, str] = (FUND_NAME, "Banco Aurora", "Aurora Têxtil"),
    found: tuple[str, ...] = ("fund", "bank"),
    rules: dict | None = None,
) -> None:
    """
    Os três negócios salvos no perfil, numa sala com as três expansões, com os de `found` ligados
    no 1º dia.
    """
    fund_name, bank_name, company_name = names
    lobby_with_professions(
        page,
        rules={"funds_enabled": True, "bank_enabled": True, "company_enabled": True}
        | (rules or {}),
    )
    api_send(
        page,
        "PUT",
        "/api/settings/fund",
        {"name": fund_name, "ticker": FUND_TICKER},
    )
    api_send(
        page,
        "PUT",
        "/api/settings/bank",
        {"name": bank_name, "ticker": "BAUR3", "capital_share": "0.5"},
    )
    api_send(
        page,
        "PUT",
        "/api/settings/company",
        {
            "name": company_name,
            "ticker": "TXTL3",
            "sector": "INDUSTRY",
            "capital_share": "0.5",
        },
    )
    kind = "FOUND" if "fund" in found else "NONE"
    api_send(page, "PUT", "/api/simulation/players/me/fund-preparation", {"kind": kind})
    settings = page.request.get(urljoin(page.url, "/api/simulation/settings")).json()
    if settings["simulation"]["game_type"] != "FUND_TAKEOVER":
        for venture in ("bank", "company"):
            api_send(
                page,
                "PUT",
                "/api/simulation/players/me/venture-preparation",
                {"venture": venture, "found": venture in found},
            )
    open_ventures_tab(page)
    page.wait_for_load_state("networkidle")


def lobby_ventures_default(page: Page) -> None:
    """Meus negócios com os três salvos e a gestora e o banco ligados."""
    lobby_ventures(page)
    page.get_by_role("dialog").get_by_text("Seu caixa no 1º dia").wait_for()


def lobby_ventures_new(page: Page) -> None:
    """Meus negócios de quem ainda não salvou nenhum: o formulário da gestora em branco."""
    for glob in (SAVED_BANK_GLOB, SAVED_COMPANY_GLOB):
        fulfill_get(page, glob, "null")
    lobby_fund_tab(page, rules={"bank_enabled": True, "company_enabled": True})
    page.get_by_role("dialog").get_by_label("Nome da gestora").wait_for()


def lobby_ventures_takeover(page: Page) -> None:
    """Aquisição hostil: banco e empresa ficam de fora, com o motivo no card."""
    lobby_ventures(
        page,
        found=("fund",),
        rules={"game_type": "FUND_TAKEOVER", "government_enabled": False},
    )
    page.get_by_role("dialog").get_by_text("Fora da aquisição hostil").first.wait_for()


def lobby_ventures_long_text(page: Page) -> None:
    """Os três nomes no limite de 40 letras, com o card da empresa aberto."""
    lobby_ventures(page, names=(LONG_FUND_NAME, LONG_BANK_NAME, LONG_COMPANY_NAME))
    page.get_by_role("dialog").locator('label[for="venture-company"]').click()
    page.get_by_role("dialog").get_by_label("Nome da empresa").wait_for()


def lobby_fund_blank(page: Page) -> None:
    """A gestora de quem ainda não salvou nada: nome e sigla em branco."""
    lobby_fund_tab(page)
    page.get_by_role("dialog").get_by_label("Nome da gestora").wait_for()


def lobby_fund_filled(page: Page) -> None:
    """A gestora com a identidade salva no perfil: nome e sigla preenchidos."""
    lobby_fund_tab(page, saved={"name": FUND_NAME, "ticker": FUND_TICKER})
    expect(page.get_by_role("dialog").get_by_label("Nome da gestora")).to_have_value(
        FUND_NAME
    )


def lobby_fund_ticker_taken(page: Page) -> None:
    """A sigla digitada é a de um ativo da partida: a resposta aparece embaixo do campo."""
    lobby_fund_tab(page)
    dialog = page.get_by_role("dialog")
    dialog.get_by_label("Sigla da cota").fill("PETR")
    dialog.get_by_text("já é um ativo da partida").wait_for()


def lobby_fund_long_text(page: Page) -> None:
    """A identidade salva com o nome no limite de 40 letras."""
    lobby_fund_tab(page, saved={"name": LONG_FUND_NAME, "ticker": "FMPR11"})
    expect(page.get_by_role("dialog").get_by_label("Nome da gestora")).to_have_value(
        LONG_FUND_NAME
    )


def lobby_fund_disabled(page: Page) -> None:
    """A expansão Gestoras desligada nas regras da sala: o card e a chave dizem o motivo."""
    lobby_fund_tab(page, funds=False)
    page.get_by_text("A expansão Gestoras está desligada").wait_for()


def lobby_fund_loading(page: Page) -> None:
    """Dado forjado: a identidade salva nunca responde, e a aba fica em esqueleto."""
    lobby_with_professions(page, rules={"funds_enabled": True})
    hang_get(page, SAVED_FUND_GLOB)
    page.reload()
    open_ventures_tab(page).locator('[aria-busy="true"]').first.wait_for()


def lobby_fund_save_failed(page: Page) -> None:
    """Dado forjado: o servidor recusa o salvamento da gestora, e o rodapé diz que nada se perdeu."""

    def refuse(route: Route) -> None:
        if route.request.method != "PUT":
            route.continue_()
            return
        route.fulfill(
            status=500,
            content_type="application/json",
            body='{"detail": "falha"}',
        )

    lobby_fund_tab(page, saved={"name": FUND_NAME, "ticker": FUND_TICKER})
    page.route(FUND_PREPARATION_GLOB, refuse)
    dialog = page.get_by_role("dialog")
    dialog.get_by_label("Nome da gestora").fill("Aurora Gestão Ltda")
    dialog.get_by_text("Nada se perdeu").wait_for()


# A co-gestão combinada no lobby: dado forjado sobre a sala real, que só tem o host
ROOM_PLAYERS_GLOB = "**/api/simulation/players"
MY_PREPARATION_GLOB = "**/api/simulation/players/me/preparation"
PREPARATIONS_GLOB = "**/api/simulation/preparations"
COMANAGER_GUESTS = ("Duda", "Caio", "Eva")


def forge_room_and_preparation(overlay: dict) -> Callable[[Page], None]:
    """
    A sala ganha os convidados de `COMANAGER_GUESTS` ao lado do host, e a preparação do host
    ganha os campos de `overlay` por cima da resposta real.
    """

    def forge(page: Page) -> None:
        def room(route: Route) -> None:
            if route.request.method != "GET":
                route.continue_()
                return
            players = route.fetch().json()
            host = players[0]
            guests = [
                host | {"nickname": name, "color": color}
                for name, color in zip(
                    COMANAGER_GUESTS, ("#8b5cf6", "#0ea5e9", "#f59e0b"), strict=True
                )
            ]
            route.fulfill(
                status=200,
                content_type="application/json",
                body=json.dumps(players + guests),
            )

        def mine(route: Route) -> None:
            if route.request.method != "GET":
                route.continue_()
                return
            body = route.fetch().json() | overlay
            route.fulfill(
                status=200, content_type="application/json", body=json.dumps(body)
            )

        page.route(ROOM_PLAYERS_GLOB, room)
        page.route(MY_PREPARATION_GLOB, mine)
        # O lobby recarrega para pedir a sala e a preparação já forjadas
        page.reload()
        page.get_by_role("button", name="Minha preparação").wait_for()

    return forge


def lobby_comanagers_founder(page: Page) -> None:
    """Quem funda a Aurora com a Duda convidada (20%) e o Caio já aceito (30%), e a Eva ainda a convidar."""
    overlay = {
        "fund_comanagers": [
            {"nickname": "Duda", "share": "0.2", "status": "INVITED"},
            {"nickname": "Caio", "share": "0.3", "status": "ACCEPTED"},
        ]
    }
    lobby_fund_tab(
        page,
        saved={"name": FUND_NAME, "ticker": FUND_TICKER},
        forge=forge_room_and_preparation(overlay),
    )
    page.get_by_role("dialog").get_by_text("Co-gestores").first.wait_for()


def lobby_comanagers_guest(page: Page) -> None:
    """Quem foi convidado: a Ana chama o host a co-gestor da Aurora Gestão com 20% das taxas."""
    overlay = {
        "fund_comanager_invites": [
            {
                "owner": "Ana",
                "fund_name": FUND_NAME,
                "share": "0.2",
                "accepted": False,
            }
        ]
    }
    lobby_fund_tab(page, forge=forge_room_and_preparation(overlay))
    page.get_by_role("dialog").get_by_text("te convidou").wait_for()


def lobby_comanagers_alone(page: Page) -> None:
    """Quem funda numa sala sem outro jogador: não há ninguém para convidar."""
    lobby_fund_tab(page, saved={"name": FUND_NAME, "ticker": FUND_TICKER})
    page.get_by_role("dialog").get_by_text("Ninguém para convidar ainda").wait_for()


def lobby_expansions(page: Page) -> None:
    """As regras da sala na aba Expansões, com o Governo e as Gestoras ligados."""
    lobby_with_professions(
        page,
        rules={"funds_enabled": True, "government_enabled": True} | GOVERNMENT_RULES,
    )
    page.get_by_role("button", name="Editar regras").click()
    page.get_by_role("tab", name=re.compile(r"^Expansões")).click()
    page.get_by_role("switch", name="Ligar Gestoras").wait_for()
    page.wait_for_load_state("networkidle")


def lobby_intensity_exaggerated(page: Page) -> None:
    """Regras da sala, aba Expansões, com o Governo ligado na intensidade Exagerada: o campo, a linha do resumo e o aviso de conquistas."""
    lobby_with_professions(
        page,
        rules={
            "funds_enabled": False,
            "government_enabled": True,
            "government_intensity": "EXAGGERATED",
        }
        | GOVERNMENT_RULES,
    )
    page.get_by_role("button", name="Editar regras").click()
    page.get_by_role("tab", name=re.compile(r"^Expansões")).click()
    field = page.get_by_role("dialog").get_by_text("Intensidade do governo").first
    field.scroll_into_view_if_needed()
    page.wait_for_load_state("networkidle")


def economy_intensity_warning(page: Page) -> None:
    """Economia numa partida com o Governo na intensidade Exagerada: o aviso de que não destrava conquistas no topo da página."""
    fund_match(page, funds=False, stage="none", government_intensity="EXAGGERATED")
    page.goto("/economy")
    page.get_by_text("Intensidade fora do Real").first.wait_for()
    page.wait_for_load_state("networkidle")


def lobby_game_type(page: Page, *, rules: dict) -> None:
    """As regras da sala, aba Regras, com o tipo de partida e as expansões vindos de `rules`."""
    lobby_with_professions(page, rules={"salary_mode": "EQUAL"} | rules)
    page.get_by_role("button", name="Editar regras").click()
    page.get_by_text("Tipo de partida").first.wait_for()
    page.wait_for_load_state("networkidle")


def lobby_game_type_expansions_off(page: Page) -> None:
    """Regras da partida, tipo de partida, com Gestoras e Governo desligados."""
    lobby_game_type(
        page,
        rules={
            "game_type": "CLASSIC",
            "funds_enabled": False,
            "government_enabled": False,
        },
    )
    expect(
        page.get_by_role("radio", name=re.compile("Aquisição hostil"))
    ).to_be_visible()


def lobby_game_type_takeover(page: Page) -> None:
    """Gestoras ligada e Aquisição hostil escolhida, com carência e mínimo embaixo do tipo."""
    lobby_game_type(
        page,
        rules={
            "game_type": "FUND_TAKEOVER",
            "funds_enabled": True,
            "government_enabled": False,
        },
    )
    page.locator("#rules-fundGraceMonths").wait_for()


def lobby_takeover_teams(page: Page) -> None:
    """Regras com a Aquisição hostil em equipes: o aviso de que a equipe é a gestora, sem escolha de nome."""
    lobby_game_type(
        page,
        rules={
            "game_type": "FUND_TAKEOVER",
            "funds_enabled": True,
            "government_enabled": False,
            "player_grouping": "TEAMS",
        },
    )
    page.get_by_text("A equipe é a gestora").first.wait_for()


TAKEOVER_TEAMS_CONFLICTS = [
    "Duda: em equipes todo jogador funda uma gestora ou é co-gestor de uma.",
    "Caio: está em mais de um grupo e precisa ficar em um só.",
]


def lobby_takeover_teams_conflict(page: Page) -> None:
    """A gestora na Aquisição hostil em equipes com jogador sem grupo e outro em dois: o aviso trava o início."""

    def forge(page: Page) -> None:
        def preparations(route: Route) -> None:
            body = route.fetch().json() | {"fund_conflicts": TAKEOVER_TEAMS_CONFLICTS}
            route.fulfill(
                status=200, content_type="application/json", body=json.dumps(body)
            )

        page.route(PREPARATIONS_GLOB, preparations)
        # A lista de preparações já veio sem o conflito: o lobby pede de novo pela rota forjada
        page.reload()
        page.wait_for_load_state("networkidle")

    lobby_fund_tab(
        page,
        saved={"name": FUND_NAME, "ticker": FUND_TICKER},
        forge=forge,
        rules={
            "game_type": "FUND_TAKEOVER",
            "government_enabled": False,
            "player_grouping": "TEAMS",
        },
    )
    page.get_by_role("dialog").get_by_text(TAKEOVER_TEAMS_CONFLICTS[0]).wait_for()


def lobby_expansion_free(page: Page) -> None:
    """
    Aquisição hostil escolhida: a chave de Gestoras segue livre na aba Expansões. Desligada, o tipo
    volta à Clássica na mesma ação, o que a aba Regras mostra.
    """
    lobby_game_type_takeover(page)
    page.get_by_role("tab", name=re.compile(r"^Expansões")).click()
    funds = page.get_by_role("switch", name="Ligar Gestoras")
    expect(funds).to_be_enabled()
    funds.click()
    page.get_by_role("tab", name="Regras").click()
    expect(page.get_by_role("radio", name=re.compile("Clássica"))).to_be_checked()


def lobby_bot_dialog(page: Page) -> Locator:
    """Lobby sem partida ativa com o diálogo "Adicionar bot" aberto; devolve o diálogo, de onde toda interação parte."""
    lobby_with_professions(page)
    page.get_by_role("button", name="Adicionar bot").click()
    dialog = page.get_by_role("dialog")
    dialog.get_by_role("tab", name="Em lote").wait_for()
    return dialog


def lobby_bot_batch_leverage(page: Page) -> None:
    """O diálogo de bots do lobby na aba Em lote, com o interruptor "Alavancar os bots que suportam" ligado."""
    dialog = lobby_bot_dialog(page)
    dialog.get_by_role("tab", name="Em lote").click()
    leverage = dialog.get_by_role("switch", name="Alavancar os bots que suportam")
    leverage.click()
    expect(leverage).to_be_checked()
    page.wait_for_load_state("networkidle")


def lobby_bot_single_leverage(page: Page) -> None:
    """O diálogo de bots do lobby na aba Individual, com Comprar e segurar e "Alavancar" ligado: a "Dívida-alvo" fica habilitada."""
    dialog = lobby_bot_dialog(page)
    dialog.get_by_role("tab", name="Individual").click()
    dialog.get_by_role("radio", name=re.compile(r"^Comprar e segurar")).click()
    leverage = dialog.get_by_role("switch", name="Alavancar")
    leverage.click()
    expect(leverage).to_be_checked()
    expect(dialog.get_by_role("textbox", name="Dívida-alvo")).to_be_enabled()
    page.wait_for_load_state("networkidle")


# Os co-gestores: dado forjado sobre a gestora real do host, que nasce sem nenhum
COMANAGER_ACTIVE = {
    "nickname": "Duda",
    "color": "#8b5cf6",
    "share": "0.2",
    "pending_share": None,
    "pending_from": None,
    "invited_on": "2021-02-01",
    "since": "2021-02-03",
    "expires_on": None,
    "status": "ACTIVE",
}
COMANAGER_SCHEDULED = COMANAGER_ACTIVE | {
    "nickname": "Caio",
    "color": "#10b981",
    "share": "0.1",
    "pending_share": "0.15",
    "pending_from": "2021-04-01",
    "since": "2021-02-10",
}
COMANAGER_INVITED = {
    "nickname": "Bia",
    "color": "#f59e0b",
    "share": "0",
    "pending_share": "0.1",
    "pending_from": None,
    "invited_on": "2021-03-10",
    "since": None,
    "expires_on": "2021-03-17",
    "status": "INVITED",
}


def forge_comanagers(
    page: Page,
    comanagers: list[dict],
    *,
    role: str = "manager",
    host_is_comanager: bool = False,
) -> None:
    """
    Dado forjado: a página da gestora traz `comanagers` e o papel `role` do host. Com
    `host_is_comanager` a gestora passa a ser de outro jogador e a linha `comanagers[-1]`
    é a do host. A parte do principal é o que sobra das partes em vigor.
    """

    def change(body: dict | list) -> None:
        assert isinstance(body, dict)
        host_id = body["manager_user_id"]
        rows = [
            row
            | {
                "user_id": host_id
                if host_is_comanager and index == len(comanagers) - 1
                else 1000 + index
            }
            for index, row in enumerate(comanagers)
        ]
        if host_is_comanager:
            body["manager_user_id"] = OTHER_MANAGER_ID
            body["manager_nickname"] = "Rafa"
        body["comanagers"] = rows
        body["my_role"] = role
        body["manager_share"] = str(1 - sum(float(row["share"]) for row in rows))
        body["fees"]["management_monthly_estimate"] = "1666.67"

    patch_get(page, FUND_DETAIL_PATTERN, change)


def open_fund_forged(
    page: Page, heading: str | None = None, tab: str | None = None
) -> None:
    """A página da gestora do host depois de `forge_comanagers`, aberta pelo menu e, com `tab`, nessa aba."""
    open_funds_page(page)
    page.locator(CONTENT).get_by_role("heading", name=heading or FUND_NAME).wait_for()
    page.wait_for_load_state("networkidle")
    if tab:
        open_fund_tab(page, tab)


def comanagers_card(page: Page) -> None:
    """Dado forjado: o gestor com um co-gestor ativo, um com mudança de parte agendada e um convite pendente."""
    fund_match(page, stage="contributed")
    forge_comanagers(page, [COMANAGER_ACTIVE, COMANAGER_SCHEDULED, COMANAGER_INVITED])
    open_fund_forged(page, tab="Cotas")
    page.get_by_text("Passa a 15%").wait_for()


def comanagers_full(page: Page) -> None:
    """Dado forjado: três co-gestores, o limite, e o botão de convidar fica desabilitado."""
    fund_match(page, stage="contributed")
    forge_comanagers(
        page,
        [
            COMANAGER_ACTIVE,
            COMANAGER_SCHEDULED,
            COMANAGER_INVITED | {"nickname": "Léo"},
        ],
    )
    open_fund_forged(page, tab="Cotas")
    page.get_by_role("button", name="Convidar co-gestor").wait_for()


def comanager_invite_dialog(page: Page) -> None:
    """O diálogo de convidar um co-gestor, sem convidado escolhido."""
    fund_match(page, stage="contributed")
    forge_comanagers(page, [COMANAGER_ACTIVE])
    open_fund_forged(page, tab="Cotas")
    page.get_by_role("button", name="Convidar co-gestor").click()
    page.get_by_role("dialog").get_by_text(
        "Parte do co-gestor nas taxas"
    ).first.wait_for()


def comanager_share_dialog(page: Page) -> None:
    """O diálogo de mudar a parte de um co-gestor ativo."""
    fund_match(page, stage="contributed")
    forge_comanagers(page, [COMANAGER_ACTIVE, COMANAGER_SCHEDULED])
    open_fund_forged(page, tab="Cotas")
    page.get_by_role("button", name="Mudar parte").first.click()
    page.get_by_role("dialog").get_by_text(
        "Parte do co-gestor nas taxas"
    ).first.wait_for()


def comanager_remove_dialog(page: Page) -> None:
    """A confirmação de remover um co-gestor ativo."""
    fund_match(page, stage="contributed")
    forge_comanagers(page, [COMANAGER_ACTIVE])
    open_fund_forged(page, tab="Cotas")
    page.get_by_role("button", name="Remover").first.click()
    page.get_by_role("alertdialog").wait_for()


def comanager_view(page: Page) -> None:
    """Dado forjado: a gestora é de outro jogador e o host é co-gestor dela: opera a carteira e pode sair."""
    fund_match(page, stage="contributed")
    forge_comanagers(
        page,
        [COMANAGER_ACTIVE | {"nickname": demo_settings()["host"]["nickname"]}],
        role="comanager",
        host_is_comanager=True,
    )
    open_fund_forged(page)
    page.get_by_role("button", name="Sair da gestão").wait_for()


def comanager_invite_received(page: Page) -> None:
    """Dado forjado: o host recebe o convite para co-gestor de uma gestora de outro jogador."""
    fund_match(page, stage="contributed")
    forge_comanagers(
        page,
        [COMANAGER_INVITED | {"nickname": demo_settings()["host"]["nickname"]}],
        role="viewer",
        host_is_comanager=True,
    )
    open_fund_forged(page)
    page.get_by_role("button", name="Aceitar").wait_for()


def stock_fund_quota(page: Page) -> None:
    """
    Detalhe da cota AURO11 de uma gestora já listada, depois da oferta pública encerrada, com a
    expansão Gestoras ligada: o livro, a boleta com o bloco da cota e quem gere a gestora no topo.
    """
    fund_match(page, stage="offer-closed")
    page.goto(f"/variable-income/{FUND_TICKER}")
    page.get_by_role("heading", name=re.compile(FUND_TICKER)).first.wait_for()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


# A conta do Fundo Soberano como a lista de contas a traz para o presidente
SOVEREIGN_ACCOUNT = {
    "fund_id": 0,
    "name": "Fundo Soberano",
    "ticker": None,
    "cash": "2140000.00",
    "frozen_until": None,
    "automatic": False,
    "eliminated_on": None,
    "role": "president",
}


# A prévia de 100 PETR4 a mercado para o Fundo Soberano, com a fatia dele na empresa
SOVEREIGN_PREVIEW = {
    "price": "8.11",
    "quantity": "100",
    "total": "811.00",
    "cash_before": "2140000.00",
    "cash_after": "2139189.00",
    "max_quantity": "263000",
    "held": "0",
    "reserved": "0",
    "held_after": "100",
    "networth_share_after": "0.0",
    "profit": None,
    "tax": None,
    "month_sales_after": None,
    "exemption_limit": "20000.00",
    "tax_due_date": None,
    "sovereign": {
        "issuer": "Petrobras",
        "is_fund": False,
        "stake_before": "0.0412",
        "stake_after": "0.0412",
        "ceiling": "0.10",
        "room": "10000",
        "max_limit": "cash",
        "allied": False,
        "refusal": None,
    },
}

# A prévia de 5 cotas da gestora para o Fundo Soberano: o teto de 20% das cotas limita o Máx
SOVEREIGN_QUOTA_PREVIEW = SOVEREIGN_PREVIEW | {
    "price": "100.00",
    "quantity": "5",
    "total": "500.00",
    "cash_after": "2139500.00",
    "max_quantity": "4",
    "held_after": "5",
    "sovereign": SOVEREIGN_PREVIEW["sovereign"]
    | {
        "issuer": "Aurora Gestão",
        "is_fund": True,
        "stake_before": "0.0",
        "stake_after": "0.2",
        "ceiling": "0.20",
        "room": "4",
        "max_limit": "ceiling",
    },
}


def account_stock(page: Page, quantity: str) -> None:
    """A página de uma ação com a boleta pronta: a quantidade digitada e a prévia conferida."""
    open_stock(page)
    page.locator("#order-size").fill(quantity)
    page.wait_for_load_state("networkidle")


def account_ticket_personal(page: Page) -> None:
    """A boleta da conta pessoal numa partida com gestora e governo: sem cor de conta."""
    topbar_open(page)
    account_stock(page, "100")


def account_ticket_fund(page: Page) -> None:
    """A boleta operando pela gestora, escolhida no menu "Operar com": borda, cabeçalho e botão na cor dela."""
    topbar_operating_fund(page)
    account_stock(page, "100")


def account_ticket_sovereign(page: Page) -> None:
    """
    Dado forjado: o host é presidente, e a lista de contas traz o Fundo Soberano. Escolhido no
    menu "Operar com", a faixa e a boleta ficam na cor do governo.
    """

    def accounts(body: dict | list) -> None:
        assert isinstance(body, list)
        body.append(SOVEREIGN_ACCOUNT)

    def preview(route: Route) -> None:
        route.fulfill(
            status=200,
            content_type="application/json",
            body=json.dumps(SOVEREIGN_PREVIEW),
        )

    topbar_open(page)
    patch_get(page, ACCOUNTS_GLOB, accounts)
    page.route("**/api/variable-income/PETR4/order-preview", preview)
    reload_stocks(page)
    cash_button(page).click()
    page.get_by_role("menuitem", name=re.compile("Fundo Soberano")).click()
    expect(page.get_by_text("Operando pelo")).to_be_visible()
    account_stock(page, "100")


def account_ticket_sovereign_quota(page: Page) -> None:
    """
    Dado forjado: o host é presidente e opera pelo Fundo Soberano na boleta da cota de uma gestora
    listada: o botão de compra liberado, a fatia na gestora e o Máx pelo teto.
    """
    fund_match(page, stage="offer-closed")

    def accounts(body: dict | list) -> None:
        assert isinstance(body, list)
        body.append(SOVEREIGN_ACCOUNT)

    def preview(route: Route) -> None:
        route.fulfill(
            status=200,
            content_type="application/json",
            body=json.dumps(SOVEREIGN_QUOTA_PREVIEW),
        )

    patch_get(page, ACCOUNTS_GLOB, accounts)
    page.route(f"**/api/variable-income/{FUND_TICKER}/order-preview", preview)
    page.goto(f"/variable-income/{FUND_TICKER}")
    page.get_by_role("heading", name=re.compile(FUND_TICKER)).first.wait_for()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)
    cash_button(page).click()
    page.get_by_role("menuitem", name=re.compile("Fundo Soberano")).click()
    expect(page.get_by_text("Operando pelo")).to_be_visible()
    page.locator("#order-size").fill("5")
    page.wait_for_load_state("networkidle")


def account_ticket_sovereign_empty(page: Page) -> None:
    """
    Dado forjado: o Fundo Soberano sem caixa. A boleta mostra o caixa zerado e, fora da área
    bloqueada, o caminho do aporte.
    """

    def accounts(body: dict | list) -> None:
        assert isinstance(body, list)
        body.append(SOVEREIGN_ACCOUNT | {"cash": "0.00"})

    topbar_open(page)
    patch_get(page, ACCOUNTS_GLOB, accounts)
    reload_stocks(page)
    cash_button(page).click()
    page.get_by_role("menuitem", name=re.compile("Fundo Soberano")).click()
    expect(page.get_by_text("Operando pelo")).to_be_visible()
    open_stock(page)
    expect(page.get_by_role("link", name="Propor aporte")).to_be_visible()


def funds_room_list(page: Page) -> None:
    """
    Gestoras de quem ainda não fundou, com a lista da sala: a gestora listada aparece como de
    outro jogador. Dado forjado: o dono da primeira gestora da lista vira a Duda, para o host
    não ter gestora na página e ver o convite para fundar.
    """
    fund_match(page, stage="offer-closed")

    def change(body: dict | list) -> None:
        assert isinstance(body, list)
        body[0]["manager_user_id"] = OTHER_MANAGER_ID
        body[0]["manager_nickname"] = "Duda"

    patch_get(page, FUNDS_LIST_PATTERN, change)
    open_funds_page(page)
    page.get_by_role("heading", name="Funde a sua gestora").wait_for()
    page.get_by_text("Gestoras da sala").wait_for()
    page.wait_for_load_state("networkidle")


def state_owned_tickers(page: Page) -> set[str]:
    """Os ativos que são estatais na partida aberta, como a lista da renda variável os marca."""
    quotes = api_json(page, "/api/variable-income")
    return {quote["ticker"] for quote in quotes if quote["state_owned"]}


def mark_state_company(page: Page, ticker: str) -> None:
    """Marca o ativo como estatal pela API de importação; a marcação vale para as partidas criadas depois."""
    api_send(
        page,
        "PUT",
        f"/api/import-assets/stocks/{ticker}/state",
        {
            "government_share": STATE_COMPANY_GOVERNMENT_SHARE,
            "shares": STATE_COMPANY_SHARES,
            "lever": None,
        },
    )


def stock_state_owned(page: Page) -> None:
    """
    Detalhe da PETR4 numa partida com o governo ligado e a PETR4 estatal. A boleta recebe uma
    quantidade de 100 para mostrar a conta da ordem; o selo "Estatal" aparece na lista de ativos,
    não no detalhe.
    """
    fund_match(page, funds=False, government=True, state_company=True)
    sidebar(page, "Renda variável").click()
    page.get_by_role("row", name=re.compile(rf"^{STATE_COMPANY_TICKER}")).click()
    page.get_by_role("heading", name=re.compile(STATE_COMPANY_TICKER)).first.wait_for()
    # A que já existia na bolsa traz os dividendos e a política num cartão só
    expect(page.get_by_text("Dividendos em 12 meses")).to_be_visible()
    expect(page.get_by_text("Esta estatal já existia na bolsa")).to_be_visible()
    page.locator("#order-size").fill("100")
    expect(page.get_by_text("Conferindo a ordem…")).to_be_hidden()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


STATE_COMPANY_GLOB = f"**/api/variable-income/{STATE_COMPANY_TICKER}/state-company"


STATE_YEAR_PATTERN = re.compile(r"/state-company/months(\?year=\d+)?$")
STATE_HISTORY_GLOB = f"{STATE_COMPANY_GLOB}/history"
# A estatal forjada nasce em março deste ano e fecha meses até o fim do ano antes da partida
STATE_FOUNDED_YEAR = 2015
STATE_LAST_YEAR = 2020


def state_month(year: int, month: int) -> dict[str, str | None]:
    """
    Dado forjado: o resultado de um mês por ação. Janeiro e fevereiro espremem, maio a agosto
    seguram o preço em 10% e junho dá prejuízo.
    """
    row: dict[str, str | None] = {
        "month": f"{year}-{month:02d}-01",
        "reason": "FOUNDING",
        "profit": None,
        "dividend": None,
        "dividend_policy": None,
        "control": None,
        "payout": None,
    }
    if (year, month) == (STATE_FOUNDED_YEAR, 3):
        return row
    squeeze = month <= 2
    held = 5 <= month <= 8
    loss = month == 6
    paid = Decimal("0.80" if squeeze else "0.35" if held else "0.50")
    profit = (
        Decimal("-0.12")
        if loss
        else Decimal("0.18") + Decimal("0.02") * (year - STATE_FOUNDED_YEAR)
    )
    profit += Decimal("0.005") * month
    dividend = Decimal(0) if loss else (profit * paid).quantize(Decimal("0.01"))
    return row | {
        "reason": "LOSS" if loss else "PAID",
        "profit": str(profit),
        "dividend": str(dividend),
        "dividend_policy": "SQUEEZE" if squeeze else "NORMAL",
        "control": "P10" if held else "NONE",
        "payout": str(paid),
    }


def state_months(year: int) -> list[dict[str, str | None]]:
    first = 3 if year == STATE_FOUNDED_YEAR else 1
    return [state_month(year, month) for month in range(first, 13)]


def state_totals(year: int) -> dict[str, str]:
    months = state_months(year)
    return {
        key: str(sum((Decimal(m[key] or "0") for m in months), Decimal(0)))
        for key in ("profit", "dividend")
    }


def answer_state_year(route: Route) -> None:
    """O ano pedido da estatal forjada; sem ano, o último."""
    query = parse_qs(urlparse(route.request.url).query)
    year = int(query.get("year", [str(STATE_LAST_YEAR)])[0])
    route.fulfill(
        json={
            "year": year,
            "years": list(range(STATE_FOUNDED_YEAR, STATE_LAST_YEAR + 1)),
            "months": state_months(year),
            "totals": state_totals(year),
            "previous": state_totals(year - 1) if year > STATE_FOUNDED_YEAR else None,
        }
    )


def answer_state_history(route: Route) -> None:
    """O preço oscila em volta de um valor justo que sobe devagar."""
    months = [
        m["month"]
        for year in range(STATE_FOUNDED_YEAR, STATE_LAST_YEAR + 1)
        for m in state_months(year)
    ]
    route.fulfill(
        json=[
            {
                "month": month,
                "price": f"{(10 + index * 0.25) * (1 + (index % 7 - 3) / 40):.2f}",
                "fair_value": f"{10 + index * 0.25:.4f}",
            }
            for index, month in enumerate(months)
        ]
    )


def founded_state_company(body: dict | list, *, president: bool) -> None:
    """
    Dado forjado: a estatal da tela vem fundada pelo governo. Com `president`, o host comanda
    a estatal e já deu uma ordem que vale no mês seguinte.
    """
    assert isinstance(body, dict)
    body |= {
        "origin": "FOUNDED",
        "status": "ACTIVE",
        "founded_on": f"{STATE_FOUNDED_YEAR}-03-12",
        "size": "MEDIUM",
        "government_share": "0.60",
        "price": "26.80",
        "fair_value": "28.40",
        "dividends": state_totals(STATE_LAST_YEAR)["dividend"],
        "dividend_policy": "NORMAL",
        "policies": [
            {"dividend_policy": "REINVEST", "payout": "0.25"},
            {"dividend_policy": "NORMAL", "payout": "0.50"},
            {"dividend_policy": "SQUEEZE", "payout": "0.80"},
        ],
        "beta": "0.8",
        "privatized_on": None,
        "can_command": president,
        "next_order": {
            "starts_on": "2021-02-01",
            "dividend_policy": "REINVEST",
            "current_payout": "0.50",
        }
        if president
        else None,
        "holders": {
            "government": "7800000000",
            "maker": "2600000000",
            "players": "1300000000",
            "bots": "1300000000",
            "funds": "0",
            "you": "0",
        },
    }


def open_founded_state_company(page: Page, *, president: bool = False) -> None:
    """
    A página da estatal fundada. O detalhe, os anos e a história são forjados sobre a resposta
    real, porque a partida da receita não tem meses fechados.
    """
    fund_match(page, funds=False, government=True, state_company=True)
    patch_get(
        page,
        STATE_COMPANY_GLOB,
        lambda body: founded_state_company(body, president=president),
    )
    page.route(STATE_YEAR_PATTERN, answer_state_year)
    page.route(STATE_HISTORY_GLOB, answer_state_history)
    sidebar(page, "Renda variável").click()
    page.get_by_role("row", name=re.compile(rf"^{STATE_COMPANY_TICKER}")).click()
    page.get_by_text(f"Lucro por ação em {STATE_LAST_YEAR}").wait_for()
    page.get_by_text("Preço no fim do mês").wait_for()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def stock_state_company_detail(page: Page) -> None:
    """
    Detalhe da estatal fundada: o cabeçalho com a origem, o valor justo, os dividendos e o
    beta, o resultado do ano, o preço desde a fundação, quem tem as ações e a política, sem o
    botão de mudar para quem não preside.
    """
    open_founded_state_company(page)
    expect(page.get_by_text("Quem escolhe é o presidente.")).to_be_visible()
    expect(page.get_by_role("button", name="Mudar")).to_have_count(0)


def stock_state_company_president(page: Page) -> None:
    """
    A estatal vista pelo presidente, com uma ordem a caminho: "Mudar" abre o Comandar sobre a
    própria página.
    """
    open_founded_state_company(page, president=True)
    expect(page.get_by_text("A partir de 01 fev: Reinvestir.")).to_be_visible()
    address = page.url
    page.get_by_role("button", name="Mudar").click()
    dialog = page.get_by_role("dialog")
    expect(dialog).to_be_visible()
    expect(page).to_have_url(address)
    page.keyboard.press("Escape")
    expect(dialog).to_be_hidden()


def stock_state_company_closed_year(page: Page) -> None:
    """A estatal no ano da fundação, escolhido em "Anteriores": os totais trocam com o ano."""
    open_founded_state_company(page)
    page.get_by_role("button", name="Anteriores").click()
    page.get_by_role("button", name=str(STATE_FOUNDED_YEAR), exact=True).click()
    expect(page.get_by_text(f"Lucro por ação em {STATE_FOUNDED_YEAR}")).to_be_visible()
    expect(page.get_by_text(f"Lucro por ação em {STATE_LAST_YEAR}")).to_be_hidden()
    expect(page.get_by_text("Primeiro ano: a estatal foi fundada")).to_be_visible()


STATE_COMPANIES_GLOB = "**/api/government/state-companies"

# Os pares que o painel entrega ao presidente como livres: o host da receita não governa, e o
# servidor devolve a lista vazia a quem não é presidente
STATE_FREE_NAMES = {
    "FUEL": [
        {"name": "Combustíveis do Brasil", "ticker": "CBRS3"},
        {"name": "Petróleo Nacional", "ticker": "PNAC3"},
        {"name": "Refinarias Unidas do Brasil", "ticker": "RFUB3"},
    ],
    "ENERGY": [
        {"name": "Centrais Elétricas do Norte", "ticker": "ELNO3"},
        {"name": "Energia Federal do Brasil", "ticker": "EFBR3"},
    ],
    "BANK": [
        {"name": "Banco Federal de Fomento", "ticker": "BFFO3"},
        {"name": "Banco Nacional do Povo", "ticker": "BNPO3"},
    ],
}


def found_state_company_dialog(
    page: Page, free_names: dict[str, list[dict[str, str]]]
) -> None:
    """A aba Estatais do host como presidente (dado forjado), com o diálogo de fundar aberto e os pares livres de `free_names`."""
    fund_match(page, funds=False, government=True)

    def panel(body: dict | list) -> None:
        assert isinstance(body, dict)
        body["is_president"] = True
        for rule in body["rules"]["levers"]:
            rule["free_names"] = free_names.get(rule["lever"], [])

    patch_get(page, STATE_COMPANIES_GLOB, panel)
    page.goto("/government")
    page.get_by_role("tab", name="Estatais").click()
    page.get_by_role("button", name="Fundar estatal").first.click()
    page.get_by_role("heading", name="Fundar uma estatal").wait_for()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def found_state_company_drawn(page: Page) -> None:
    """O diálogo de fundar uma estatal abre com o nome e o ticker de um par sorteado da alavanca."""
    found_state_company_dialog(page, STATE_FREE_NAMES)


def found_state_company_exhausted(page: Page) -> None:
    """Sem par livre na alavanca, o diálogo de fundar abre com nome e ticker vazios."""
    found_state_company_dialog(page, {})


def offers_page(page: Page) -> None:
    """A página Ofertas públicas com a oferta inicial da gestora do host aberta."""
    fund_match(page, stage="offer-open")
    page.goto("/offers")
    page.get_by_role("heading", name="Abertas a qualquer investidor").wait_for()
    page.wait_for_load_state("networkidle")


def offers_empty(page: Page) -> None:
    """A página Ofertas públicas numa sala sem oferta aberta."""
    fund_match(page, stage="none")
    page.goto("/offers")
    page.get_by_role("heading", name="Nenhuma oferta aberta agora").wait_for()
    page.wait_for_load_state("networkidle")


def offers_window(page: Page) -> None:
    """
    A janela central da abertura de oferta pública. A gestora do host está fechada com cotas
    e abre a oferta pela API com a partida em pé: a manchete chega pelo tempo real e a janela
    fica no ar por alguns segundos.
    """
    fund_match(page, stage="contributed")
    fund_id = api_json(page, "/api/funds")[0]["id"]
    api_send(page, "POST", f"/api/funds/{fund_id}/offer", {"quotas": 20})
    page.get_by_role("dialog", name="Edição extra do jornal").wait_for()


def fixed_income_with_profession(page: Page, profession: str) -> None:
    """Lobby com profissões, a profissão `profession` escolhida, partida iniciada e a página Renda fixa aberta."""
    lobby_with_professions(page)
    api_send(
        page, "PUT", "/api/simulation/players/me/profession", {"profession": profession}
    )
    page.get_by_role("button", name="Iniciar nova simulação").click()
    page.get_by_role("heading", name="Carteira").wait_for()
    page.goto("/fixed-income")
    page.get_by_role("heading", name="Renda fixa").first.wait_for()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def fixed_income_house_cdb(page: Page) -> None:
    """Renda fixa do Bancário no primeiro mês: as três linhas do "Banco da casa" (1, 2 e 3 anos) com a etiqueta "da sua profissão"."""
    fixed_income_with_profession(page, "BANKER")
    expect(page.get_by_text("Banco da casa")).to_have_count(3)
    expect(page.get_by_text("Da sua profissão")).to_have_count(3)


def fixed_income_without_house_cdb(page: Page) -> None:
    """Renda fixa de um CLT no primeiro mês: nenhuma linha do "Banco da casa" e nenhuma etiqueta "da sua profissão"."""
    fixed_income_with_profession(page, "CLT")
    expect(page.get_by_text("Banco da casa")).to_have_count(0)
    expect(page.get_by_text("Da sua profissão")).to_have_count(0)


def page_with_profession(
    page: Page, profession: str, path: str, *, rules: dict | None = None
) -> None:
    """Lobby com profissões (e as regras `rules` por cima), a profissão `profession` escolhida, partida iniciada e a página `path` aberta."""
    lobby_with_professions(page, rules=rules)
    api_send(
        page, "PUT", "/api/simulation/players/me/profession", {"profession": profession}
    )
    page.get_by_role("button", name="Iniciar nova simulação").click()
    page.get_by_role("heading", name="Carteira").wait_for()
    page.goto(path)
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def goal_clt(page: Page) -> None:
    """Meta de um CLT no primeiro mês: o card de vida com o selo e as etiquetas da profissão."""
    page_with_profession(page, "CLT", "/goal")
    expect(page.get_by_text("CLT").first).to_be_visible()


def credit_public_servant_payroll(page: Page) -> None:
    """Crédito de um Servidor com um consignado de 5 mil em 24 meses: fora da tabela "Seus empréstimos", dentro do total de dívida."""
    page_with_profession(page, "PUBLIC_SERVANT", "/credit")
    api_send(page, "POST", "/api/credit/payroll", {"amount": "5000", "term_months": 24})
    page.reload()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def portfolio_clt(page: Page) -> None:
    """Carteira de um CLT no primeiro mês, com a linha do FGTS no patrimônio."""
    page_with_profession(page, "CLT", "/portfolio")
    page.get_by_role("heading", name="Carteira").first.wait_for()


def profession_page(
    page: Page, profession: str, contract_payroll: bool = False
) -> None:
    """Página Profissão da profissão `profession`; `contract_payroll` assina antes um consignado de 5 mil em 24 meses."""
    page_with_profession(page, profession, "/profession")
    if contract_payroll:
        api_send(
            page, "POST", "/api/credit/payroll", {"amount": "5000", "term_months": 24}
        )
        page.reload()
        page.wait_for_load_state("networkidle")
        dismiss_topic(page)
    page.get_by_role("heading", name="Profissão").first.wait_for()


def profession_clt(page: Page) -> None:
    """Profissão de um CLT no primeiro mês: cabeçalho, FGTS e hora extra, séries e histórico."""
    profession_page(page, "CLT")
    expect(page.get_by_text("FGTS").first).to_be_visible()


def profession_public_servant(page: Page) -> None:
    """Profissão de um Servidor com um consignado: a margem em barra e o contrato na tabela."""
    profession_page(page, "PUBLIC_SERVANT", contract_payroll=True)
    expect(page.get_by_text("Margem consignável").first).to_be_visible()


def profession_banker(page: Page) -> None:
    """Profissão de um Bancário no primeiro mês: os três CDBs da casa com o teto cheio por aplicar."""
    profession_page(page, "BANKER")
    expect(page.get_by_text("CDB da casa", exact=False).first).to_be_visible()


def profession_exporter(page: Page) -> None:
    """Profissão de um Exportador no primeiro mês: sem trava, com os dois prazos e o mix inicial de 100% exportado."""
    profession_page(page, "EXPORTER")
    expect(page.get_by_text("trava de câmbio e mix").first).to_be_visible()


def profession_exporter_lock(page: Page) -> None:
    """Profissão de um Exportador com a trava de 50% da receita por 12 meses contratada pela API."""
    page_with_profession(page, "EXPORTER", "/profession")
    api_send(
        page, "POST", "/api/simulation/exchange-lock", {"share": "0.5", "months": 12}
    )
    page.reload()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)
    expect(page.get_by_text("Trava ativa").first).to_be_visible()


def profession_freelancer_priced(page: Page, factor: float) -> None:
    """Página Profissão de um Autônomo com o preço salvo pela API em `factor` vezes a referência do mercado."""
    page_with_profession(
        page, "FREELANCER", "/profession", rules={"inflation_adjusted": True}
    )
    profession = page.request.get(
        urljoin(page.url, "/api/simulation/profession")
    ).json()
    reference = float(profession["mechanic"]["reference"])
    api_send(
        page, "POST", "/api/simulation/price", {"price": f"{reference * factor:.2f}"}
    )
    page.reload()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)
    page.get_by_role("heading", name="Profissão").first.wait_for()


def profession_freelancer(page: Page) -> None:
    """Profissão de um Autônomo com o preço de 9% acima da referência salvo no mês: os cartões, o formulário travado até o mês seguinte e a tabela."""
    profession_freelancer_priced(page, 1.09)
    expect(page.get_by_text("tabela de preços").first).to_be_visible()


def profession_freelancer_stalled(page: Page) -> None:
    """Profissão de um Autônomo com o preço salvo 10% abaixo da referência: o aviso de que a inflação come a renda."""
    profession_freelancer_priced(page, 0.9)
    expect(
        page.get_by_text("A inflação está comendo a sua renda").first
    ).to_be_visible()


PROFESSION_GLOB = "**/api/simulation/profession"
PORTFOLIO_GLOB = "**/api/portfolio"
# O capital que a empresa do Empreendedor já acumulou nas receitas forjadas, e o que ele valia há 3 meses
FORGED_CAPITAL = "38000.00"
FORGED_CAPITAL_BEFORE = "36000.00"


def profession_entrepreneur(page: Page) -> None:
    """
    Profissão de um Empreendedor com 30% do lucro reinvestido, salvo pela API. O capital é dado
    forjado (a partida acaba de começar e ele nasce zerado): R$ 38.000, com o PIB positivo a 0,9% ao mês.
    """
    page_with_profession(page, "ENTREPRENEUR", "/profession")
    api_send(page, "POST", "/api/simulation/reinvest-share", {"share": "0.3"})

    def mechanic(body: dict | list) -> None:
        assert isinstance(body, dict)
        block = body["mechanic"]
        capital = float(FORGED_CAPITAL)
        block.update(
            status="ACTIVE",
            capital=FORGED_CAPITAL,
            capital_months_ago=FORGED_CAPITAL_BEFORE,
            rate="0.009",
            growth="0.014",
            income=f"{capital * 0.009:.2f}",
            recession=False,
            negative_quarters=0,
        )
        block["sale_options"] = [
            {
                "share": str(share),
                "part": f"{capital * share:.2f}",
                "proceeds": f"{capital * share * 0.8:.2f}",
            }
            for share in (0.1, 0.25, 0.5, 1)
        ]

    patch_get(page, PROFESSION_GLOB, mechanic)
    page.reload()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)
    expect(page.get_by_text("Sua mecânica: reinvestimento").first).to_be_visible()
    expect(page.get_by_text("Capital da empresa").first).to_be_visible()


def portfolio_entrepreneur(page: Page) -> None:
    """Carteira de um Empreendedor com R$ 38.000 de capital da empresa (dado forjado): a linha do patrimônio travado com o ⓘ da regra de saída."""
    page_with_profession(page, "ENTREPRENEUR", "/profession")

    def portfolio(body: dict | list) -> None:
        assert isinstance(body, dict)
        capital = float(FORGED_CAPITAL)
        assets = float(body["cash"]) + capital
        body["locked_assets"] = [
            {
                "kind": "COMPANY_CAPITAL",
                "value": FORGED_CAPITAL,
                "networth_pct": f"{capital / assets:.4f}",
                "exit_rule": "Só vira caixa vendendo uma parte, com desconto de 20%.",
            }
        ]
        body["locked_value"] = FORGED_CAPITAL
        body["assets_value"] = f"{assets:.2f}"
        body["cash_pct"] = f"{float(body['cash']) / assets:.4f}"
        body["locked_networth_pct"] = f"{capital / assets:.4f}"

    patch_get(page, PORTFOLIO_GLOB, portfolio)
    page.goto("/portfolio")
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)
    expect(page.get_by_text("Capital da empresa").first).to_be_visible()


def retiree_profession_body(page: Page) -> dict:
    """O corpo atual de GET /api/simulation/profession do jogador da página."""
    return page.request.get(urljoin(page.url, "/api/simulation/profession")).json()


def profession_retiree(page: Page) -> None:
    """Profissão de um Aposentado no primeiro mês: o saldo de 24 rendas e, depois de converter 25% dele pela API, a renda já convertida."""
    page_with_profession(page, "RETIREE", "/profession")
    balance = float(retiree_profession_body(page)["mechanic"]["balance"])
    api_send(
        page,
        "POST",
        "/api/simulation/convert-pension",
        {"amount": f"{balance * 0.25:.2f}"},
    )
    page.reload()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)
    expect(page.get_by_text("Sua mecânica: previdência").first).to_be_visible()
    expect(page.get_by_text("Saldo da previdência").first).to_be_visible()


def profession_retiree_redeem(page: Page) -> None:
    """
    Aposentado com o saldo há 3 anos e 4 meses no plano (dado forjado: a partida acaba de
    começar): faixa de 30%, próxima faixa de 25% em 8 meses, e o diálogo de revisão do resgate aberto.
    """
    page_with_profession(page, "RETIREE", "/profession")

    def mechanic(body: dict | list) -> None:
        assert isinstance(body, dict)
        block = body["mechanic"]
        block.update(
            redeem_rate="0.30",
            months_in_plan=40,
            next_rate="0.25",
            next_rate_months=8,
            next_rate_on="2023-09-01",
        )
        block["brackets"] = [
            {**bracket, "current": bracket["label"] == "2 a 4 anos"}
            for bracket in block["brackets"]
        ]

    patch_get(page, PROFESSION_GLOB, mechanic)
    page.reload()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)
    page.get_by_role("button", name=re.compile(r"^Resgatar R\$")).first.click()
    expect(page.get_by_role("dialog")).to_be_visible()
    expect(page.get_by_text("A tabela do IR pelo tempo no plano")).to_be_visible()


def portfolio_retiree(page: Page) -> None:
    """Carteira de um Aposentado: a linha Previdência no patrimônio travado, com o ⓘ da regra de saída."""
    page_with_profession(page, "RETIREE", "/profession")
    retiree_profession_body(page)
    page.goto("/portfolio")
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)
    expect(page.get_by_text("Previdência").first).to_be_visible()


def welfare_savings_mechanic(body: dict | list) -> None:
    """Pé-de-Meia com R$ 3.200 de saldo e uma sobra de R$ 600 no mês (dado forjado: a partida acaba de começar e o saldo nasce zerado)."""
    assert isinstance(body, dict)
    block = body["mechanic"]
    surplus = 600.0
    rate = float(block["deposit_rate"])
    cap = float(block["deposit_cap"])
    block.update(
        balance="3200.00",
        surplus=f"{surplus:.2f}",
        deposit=f"{min(surplus * rate, cap):.2f}",
    )


def profession_welfare(page: Page) -> None:
    """Profissão de um Auxílio poupando: o saldo do Pé-de-Meia, o depósito do mês, a tarifa social e o convite ao curso técnico."""
    page_with_profession(page, "WELFARE", "/profession")
    patch_get(page, PROFESSION_GLOB, welfare_savings_mechanic)
    page.reload()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)
    expect(
        page.get_by_text(
            "Sua mecânica: Pé-de-Meia, tarifa social e curso técnico"
        ).first
    ).to_be_visible()


def profession_welfare_course(page: Page) -> None:
    """Profissão de um Auxílio no curso técnico, matriculado pela API: a barra de meses, a renda do bico pela metade e o que o curso entrega."""
    page_with_profession(page, "WELFARE", "/profession")
    api_send(page, "POST", "/api/simulation/enroll-course")
    patch_get(page, PROFESSION_GLOB, welfare_savings_mechanic)
    page.reload()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)
    expect(page.get_by_text("Curso técnico em andamento.").first).to_be_visible()


def graduate_ladder_mechanic(
    step: str, done: list[str], months_done: int
) -> Callable[[dict | list], None]:
    """Escada do Recém-formado em andamento: `done` concluídos e `step` em curso há `months_done` meses (dado forjado: a partida acaba de começar e nenhum degrau tem meses andados)."""

    def patch(body: dict | list) -> None:
        assert isinstance(body, dict)
        block = body["mechanic"]
        for row in block["steps"]:
            name = row["step"]
            if name == "GRADUATION":
                continue
            if name in done:
                row.update(status="done", concluded_on="2011-02-01")
            elif name == step:
                row.update(
                    status="current",
                    months_done=months_done,
                    ends_on="2012-08-01",
                )
        in_course = next(row for row in block["steps"] if row["step"] == step)
        previous = [
            row
            for row in block["steps"]
            if row["step"] in done or row["step"] == "GRADUATION"
        ]
        block.update(
            status="ACTIVE",
            final_multiple=previous[-1]["final_multiple"],
            next_final_multiple=in_course["final_multiple"],
            next_step=step,
            next_opens_on="2012-08-01",
            months_left=in_course["months"] - months_done,
        )
        stipend = next(row["stipend"] for row in block["steps"] if row["step"] == step)
        if stipend is not None:
            block["stipend_income"] = stipend

    return patch


def profession_new_graduate(page: Page) -> None:
    """Profissão de um Recém-formado na especialização, morando com os pais: os três números, a escada com o degrau em curso e o próximo travado."""
    page_with_profession(page, "NEW_GRADUATE", "/profession")
    api_send(page, "POST", "/api/simulation/enroll-step", {"step": "SPECIALIZATION"})
    patch_get(page, PROFESSION_GLOB, graduate_ladder_mechanic("SPECIALIZATION", [], 7))
    page.reload()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)
    expect(
        page.get_by_text("Sua mecânica: escada acadêmica e mora com os pais").first
    ).to_be_visible()


def profession_new_graduate_masters(page: Page) -> None:
    """Profissão de um Recém-formado no mestrado (dado forjado: especialização concluída): a bolsa no lugar do salário e o doutorado travado."""
    page_with_profession(page, "NEW_GRADUATE", "/profession")
    patch_get(
        page,
        PROFESSION_GLOB,
        graduate_ladder_mechanic("MASTERS", ["SPECIALIZATION"], 5),
    )
    page.reload()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)
    expect(page.get_by_text("Mestrado em curso").first).to_be_visible()


def portfolio_welfare(page: Page) -> None:
    """Carteira de um Auxílio com R$ 3.200 no Pé-de-Meia (dado forjado): a linha do patrimônio travado com o ⓘ da regra de saída."""
    page_with_profession(page, "WELFARE", "/profession")

    def portfolio(body: dict | list) -> None:
        assert isinstance(body, dict)
        saved = 3200.0
        assets = float(body["cash"]) + saved
        body["locked_assets"] = [
            {
                "kind": "WELFARE_SAVINGS",
                "value": "3200.00",
                "networth_pct": f"{saved / assets:.4f}",
                "exit_rule": "Libera a cada 2 anos, se o caixa não ficou negativo no período.",
            }
        ]
        body["locked_value"] = "3200.00"
        body["assets_value"] = f"{assets:.2f}"
        body["cash_pct"] = f"{float(body['cash']) / assets:.4f}"
        body["locked_networth_pct"] = f"{saved / assets:.4f}"

    patch_get(page, PORTFOLIO_GLOB, portfolio)
    page.goto("/portfolio")
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)
    expect(page.get_by_text("Pé-de-Meia").first).to_be_visible()


HOUSE_PICKS_GLOB = "**/api/simulation/house-picks"


def house_item(
    number: int,
    month: str,
    issued_on: str,
    ticker: str,
    side: str,
    price: str,
    target: str,
    deadline: str,
    result: str | None = None,
    result_price: str | None = None,
) -> dict:
    """Uma recomendação da casa forjada, no formato do relatório do Corretor."""
    return {
        "id": number,
        "report_month": month,
        "issued_on": issued_on,
        "ticker": ticker,
        "side": side,
        "price": price,
        "target": target,
        "deadline": deadline,
        "result": result,
        "result_price": result_price,
        "resolved_on": None if result is None else deadline,
    }


def broker_reports_mechanic(body: dict | list) -> None:
    """
    Bloco do Corretor com o relatório de março e o de fevereiro já em parte vencido, o placar
    em 14 de 22 e a comissão de uma sala que negociou R$ 12,4 mi (dado forjado: a partida acaba de
    começar e ainda não tem relatório).
    """
    assert isinstance(body, dict)
    block = body["mechanic"]
    block.update(
        status="ACTIVE",
        current={
            "month": "2012-03-01",
            "issued_on": "2012-03-07",
            "items": [
                house_item(
                    1,
                    "2012-03-01",
                    "2012-03-07",
                    "PETR4",
                    "buy",
                    "30.00",
                    "34.50",
                    "2012-06-29",
                ),
                house_item(
                    2,
                    "2012-03-01",
                    "2012-03-07",
                    "VALE3",
                    "sell",
                    "52.10",
                    "47.00",
                    "2012-05-31",
                ),
                house_item(
                    3,
                    "2012-03-01",
                    "2012-03-07",
                    "ITUB4",
                    "buy",
                    "24.80",
                    "27.10",
                    "2012-04-30",
                ),
            ],
        },
        previous={
            "month": "2012-02-01",
            "issued_on": "2012-02-07",
            "items": [
                house_item(
                    4,
                    "2012-02-01",
                    "2012-02-07",
                    "BBDC4",
                    "buy",
                    "29.10",
                    "33.40",
                    "2012-03-30",
                    "hit",
                    "33.40",
                ),
                house_item(
                    5,
                    "2012-02-01",
                    "2012-02-07",
                    "ABEV3",
                    "sell",
                    "21.00",
                    "18.00",
                    "2012-03-30",
                    "miss",
                    "18.90",
                ),
                house_item(
                    6,
                    "2012-02-01",
                    "2012-02-07",
                    "WEGE3",
                    "buy",
                    "38.00",
                    "42.50",
                    "2012-05-31",
                ),
            ],
        },
        hits=14,
        resolved=22,
        hit_rate="0.6364",
        commission="3100.00",
        commission_rate="0.0005",
        volume="12400000.00",
        brokers=2,
        capped=False,
    )
    block["income"] = f"{float(block['fixed_income']) + 3100.0:.2f}"


def profession_broker(page: Page) -> None:
    """Profissão de um Corretor com o relatório de março e o de fevereiro em parte vencido (dado forjado): o placar, a renda com a comissão e as duas tabelas."""
    page_with_profession(page, "BROKER", "/profession")
    patch_get(page, PROFESSION_GLOB, broker_reports_mechanic)
    page.reload()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)
    expect(page.get_by_text("Relatório de março").first).to_be_visible()


def profession_broker_start(page: Page) -> None:
    """Profissão de um Corretor antes do primeiro relatório: o aviso de quando ele chega e a renda só com o fixo."""
    page_with_profession(page, "BROKER", "/profession")
    expect(page.get_by_text("Ainda sem relatório.").first).to_be_visible()


def broker_picks(body: dict | list) -> None:
    """O relatório vigente forjado: PETR4 para comprar e VALE3 para vender."""
    assert isinstance(body, list)
    body[:] = [
        {"ticker": "PETR4", "side": "buy"},
        {"ticker": "VALE3", "side": "sell"},
    ]


def stocks_list_broker(page: Page) -> None:
    """Renda variável de um Corretor com PETR4 (compra) e VALE3 (venda) no relatório da casa (dado forjado): o selo ao lado do nome."""
    page_with_profession(page, "BROKER", "/variable-income")
    patch_get(page, HOUSE_PICKS_GLOB, broker_picks)
    page.reload()
    page.get_by_role("row", name=re.compile(r"^PETR4")).wait_for()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)
    expect(page.get_by_text("Casa: compra").first).to_be_visible()


# A sala do Locador começa depois de março de 2001, quando o IVG-R passa a existir
LANDLORD_RULES = {"start_date": "2012-01-02", "end_date": "2020-01-02"}


def landlord_totals(block: dict) -> None:
    """Refaz os totais do bloco do Locador (aluguel do mês, imóveis alugados, rendimento) a partir dos imóveis que ele traz."""
    rows = block["properties"]
    income = sum(float(row["rent"]) for row in rows if row["rent"] is not None)
    full = sum(float(row["rent"] or row["rerent"]) for row in rows)
    value = sum(float(row["value"]) for row in rows)
    block.update(
        income=f"{income:.2f}",
        rented=sum(row["status"] != "VACANT" for row in rows),
        total=len(rows),
        total_value=f"{value:.2f}",
        annual_yield=f"{income * 12 / value:.4f}" if value else None,
        full_yield=f"{full * 12 / value:.4f}" if value else None,
    )


def profession_landlord(page: Page) -> None:
    """Profissão de um Locador com um imóvel vago (dado forjado) e a casa à venda (venda pela API): o aluguel do mês, a tabela com os três selos e as 3 ofertas."""
    page_with_profession(page, "LANDLORD", "/profession", rules=LANDLORD_RULES)
    house = next(
        row
        for row in retiree_profession_body(page)["mechanic"]["properties"]
        if row["size"] == "HOUSE"
    )
    api_send(
        page, "POST", "/api/simulation/sell-property", {"property_id": house["id"]}
    )

    def mechanic(body: dict | list) -> None:
        assert isinstance(body, dict)
        block = body["mechanic"]
        vacant = next(
            row for row in block["properties"] if row["size"] == "TWO_BEDROOM"
        )
        vacant.update(
            status="VACANT",
            rent=None,
            next_readjustment=None,
            vacant_months=2,
            rerent=f"{float(vacant['value']) * 0.005:.2f}",
        )
        landlord_totals(block)

    patch_get(page, PROFESSION_GLOB, mechanic)
    page.reload()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)
    expect(page.get_by_text("Sua mecânica: imóveis").first).to_be_visible()
    expect(page.get_by_text("Vendendo").first).to_be_visible()
    expect(page.get_by_text("Vago há 2 meses").first).to_be_visible()


def profession_landlord_without_properties(page: Page) -> None:
    """Profissão de um Locador depois de vender todos os imóveis (dado forjado): renda zero e as ofertas do mês."""
    page_with_profession(page, "LANDLORD", "/profession", rules=LANDLORD_RULES)

    def mechanic(body: dict | list) -> None:
        assert isinstance(body, dict)
        block = body["mechanic"]
        block["properties"] = []
        block["status"] = "AVAILABLE"
        landlord_totals(block)

    patch_get(page, PROFESSION_GLOB, mechanic)
    page.reload()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)
    expect(page.get_by_text("Nenhum imóvel agora.").first).to_be_visible()


def portfolio_landlord(page: Page) -> None:
    """Carteira de um Locador com os 3 imóveis iniciais: a linha Imóveis no patrimônio travado, com o ⓘ da regra de saída."""
    page_with_profession(page, "LANDLORD", "/profession", rules=LANDLORD_RULES)
    page.goto("/portfolio")
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)
    expect(page.get_by_text("Imóveis").first).to_be_visible()


def administrator_experienced_mechanic(body: dict | list) -> None:
    """Administrador no CLT há 14 meses, com 9 meses de Exportador e 3 de Empreendedor, e o edital de abril aberto (dado forjado: a partida acaba de começar e nenhum setor tem meses andados)."""
    assert isinstance(body, dict)
    block = body["mechanic"]
    months = {"CLT": 14, "EXPORTER": 9, "ENTREPRENEUR": 3, "FREELANCER": 0}
    for row in block["sectors"]:
        done = months.get(row["sector"], 0)
        factor = 0.85 + 0.15 * min(done, 12) / 12
        base = float(row["income"]) / float(row["level"])
        row.update(
            months=done,
            level=f"{factor:.2f}",
            senior=done >= 12,
            income=f"{base * factor:.2f}",
        )
    block.update(
        exam_status="open",
        exam_open_until="2012-04-30",
        exam_next_on=None,
    )


def profession_administrator(page: Page) -> None:
    """Profissão de um Administrador no CLT sênior, com experiência em outros setores e edital aberto (dado forjado): a tabela por setor, a troca de setor e a inscrição no concurso."""
    page_with_profession(page, "ADMINISTRATOR", "/profession")
    patch_get(page, PROFESSION_GLOB, administrator_experienced_mechanic)
    page.reload()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)
    expect(page.get_by_text("Sua mecânica: setores e concurso").first).to_be_visible()
    expect(page.get_by_text("Edital aberto").first).to_be_visible()


def profession_administrator_switching(page: Page) -> None:
    """Profissão de um Administrador trocando para o setor Exportador, pedido pela API e sem edital: o aviso da troca com a renda pela metade e o concurso fechado."""
    page_with_profession(page, "ADMINISTRATOR", "/profession")
    api_send(page, "POST", "/api/simulation/switch-sector", {"sector": "EXPORTER"})
    page.reload()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)
    expect(page.get_by_text("Troca em andamento.").first).to_be_visible()
    expect(page.get_by_text("Sem edital").first).to_be_visible()


def futures_login(page: Page) -> None:
    """Entra como host, a conta de `CANVAS_NICKNAME`, e fica no lobby, de onde a configuração de backtest abre."""
    nickname = os.environ.get("CANVAS_NICKNAME")
    if not nickname:
        raise RuntimeError(
            "As receitas de muitos futuros pedem CANVAS_NICKNAME: o nickname do host."
        )
    open_login(page)
    page.get_by_label("Seu nickname").fill(nickname)
    page.get_by_role("button", name="Entrar").click()
    returning = page.get_by_role("button", name="Sou eu, entrar")
    lobby = page.get_by_role("heading", name=re.compile("Lobby|Simulador", re.I))
    returning.or_(lobby).first.wait_for()
    if returning.is_visible():
        returning.click()
    page.wait_for_load_state("networkidle")


def backtest_futures_form(page: Page) -> None:
    """Backtest: a configuração no modo "Muitos futuros", com os valores padrão."""
    futures_login(page)
    page.goto("/backtest/new?modo=futuros")
    page.get_by_role("button", name="Rodar muitos futuros").wait_for()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def backtest_futures_summary(page: Page) -> None:
    """Rodada salva de muitos futuros: o consolidado por estratégia contra o 100% CDI."""
    futures_login(page)
    page.goto("/backtest/futures")
    page.get_by_role("button", name="Ver o consolidado").first.click()
    page.get_by_role("columnheader", name=re.compile("Ganhou do 100% CDI")).wait_for()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def import_assets_batch(page: Page) -> None:
    """Central de dados: três códigos no campo do yFinance, importados de uma vez; o resultado lista os que entraram e o que não foi encontrado (yfinance real, pela rede)."""
    host_login(page)
    page.goto("/import-assets")
    # O painel de adicionar mora na aba Ativos depois que as séries carregam
    page.get_by_role("tab", name="Ativos").click()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)
    page.get_by_label("Código do ativo").fill("BBDC4, WEGE3, XXXX9")
    page.get_by_role("button", name="Importar", exact=True).click()
    # O lote termina com a lista do que não entrou e o botão de tentar de novo
    page.get_by_role("button", name="Tentar de novo com estes").wait_for(
        timeout=120_000
    )
    page.wait_for_load_state("networkidle")


def open_lobby(page: Page, *, news_seen: bool = True) -> None:
    """Entra com o nickname do host até o lobby; uma partida ativa é encerrada pela API para o lobby abrir."""
    open_login(page, news_seen=news_seen)
    page.get_by_label("Seu nickname").fill(demo_settings()["host"]["nickname"])
    page.get_by_role("button", name="Entrar").click()
    returning = page.get_by_role("button", name="Sou eu, entrar")
    returning.or_(page.get_by_role("heading", name="Carteira")).or_(
        page.get_by_role("button", name="Iniciar nova simulação")
    ).first.wait_for()
    if returning.is_visible():
        returning.click()
    page.wait_for_url(re.compile(r"/(lobby)?$"))
    if urlparse(page.url).path != "/lobby":
        stopped = page.request.post(urljoin(page.url, "/api/simulation/stop"))
        if not stopped.ok:
            raise RuntimeError(f"A partida ativa não parou: HTTP {stopped.status}")
        page.goto("/lobby")
    page.get_by_role("button", name="Adicionar bot").wait_for()


def lobby_news_banner(page: Page) -> None:
    """Lobby de quem acabou de atualizar: a faixa com as novidades da versão."""
    open_lobby(page, news_seen=False)
    page.get_by_role("button", name="Ver novidades").wait_for()
    dismiss_topic(page)


def lobby_news_dialog(page: Page) -> None:
    """Lobby com o diálogo de novidades aberto pelo cartão: a versão instalada e as anteriores."""
    open_lobby(page)
    dismiss_topic(page)
    page.get_by_role("button", name=re.compile(r"^Novidades")).click()
    page.get_by_role("heading", name=re.compile("^O que há de novo")).wait_for()


def lobby_news_older_release(page: Page) -> None:
    """O diálogo de novidades com a versão 5.0.0 aberta."""
    lobby_news_dialog(page)
    release = page.get_by_role("button", name=re.compile(r"^5\.0\.0 "))
    release.click()
    release.evaluate("element => element.scrollIntoView({ block: 'start' })")


def open_bot_dialog(page: Page) -> Locator:
    """Abre o diálogo de adicionar bot pela primeira vaga livre do lobby e espera as estratégias."""
    open_lobby(page)
    page.get_by_role("button", name="Adicionar bot").click()
    dialog = page.get_by_role("dialog")
    dialog.get_by_role("radiogroup", name="Estratégia").wait_for()
    return dialog


def bot_preset_picker(page: Page) -> None:
    """Diálogo do bot individual em Comprar e segurar, com a lista da Configuração pronta aberta: nome, selo do nível e nota de cada preset."""
    dialog = open_bot_dialog(page)
    tab = dialog.get_by_role("tab", name="Individual")
    if tab.count():
        tab.click()
    dialog.get_by_role("radio", name=re.compile(r"^Comprar e segurar")).click()
    dialog.locator("#bot-preset").click()
    page.get_by_role("listbox").or_(page.get_by_role("option").first).first.wait_for()


def bot_batch_score_draw(page: Page) -> None:
    """Diálogo do bot em lote, no sorteio para cada bot pela nota: os dois campos de nota e quantos bots cabem."""
    dialog = open_bot_dialog(page)
    dialog.get_by_role("tab", name="Em lote").click()
    dialog.get_by_role("radio", name=re.compile("Sortear para cada bot")).click()
    dialog.get_by_role("radio", name="Pela nota").or_(
        dialog.get_by_role("button", name="Pela nota")
    ).first.click()
    expect(dialog.locator("#bot-draw-min")).to_be_visible()


def lobby_with_bots(page: Page) -> None:
    """Lobby com bots sorteados de qualquer estratégia: a linha de cada um mostra o nome e a estratégia."""
    open_lobby(page)
    add_lobby_bots(page)


def add_lobby_bots(page: Page) -> None:
    """Na sala já aberta, adiciona 5 bots em lote, sorteados de qualquer estratégia, se a sala ainda não tem bot."""
    bots = re.compile(r"\d+ bots")
    if page.get_by_text(bots).count() == 0:
        page.get_by_role("button", name="Adicionar bot").click()
        dialog = page.get_by_role("dialog")
        dialog.get_by_role("radiogroup", name="Estratégia").wait_for()
        dialog.get_by_role("tab", name="Em lote").click()
        dialog.get_by_role("radio", name=re.compile("Sortear para cada bot")).click()
        dialog.locator("#bot-quantity").fill("5")
        dialog.get_by_role("button", name=re.compile(r"^Adicionar 5 bots")).click()
        dialog.wait_for(state="hidden")
    expect(page.get_by_text(bots).first).to_be_visible()


def how_to_play_topic(page: Page, title: str) -> None:
    """A janela do Como jogar aberta no tópico, no fim da cena: com movimento reduzido o player abre parado no último passo."""
    page.emulate_media(reduced_motion="reduce")
    start_match(page)
    dismiss_topic(page)
    page.get_by_role("button", name=re.compile("Como jogar")).first.click()
    dialog = page.get_by_role("dialog")
    # O seletor do Playwright delimita a expressão com barra: a do título vai escapada
    label = re.escape(title).replace("/", r"\/")
    dialog.get_by_role("button", name=re.compile(f"^{label}")).click()
    expect(dialog.get_by_role("heading", name=title).first).to_be_visible()
    # A figura é carregada sob demanda: o esqueleto sai quando ela chega
    dialog.locator("[aria-busy=true]").wait_for(state="hidden")


# Os tópicos com cena animada: o nome do estado e o título que abre cada um
HOW_TO_PLAY_TOPICS = {
    "opcoes-call-e-put": "Opções: call e put",
    "risco-e-retorno": "Risco e retorno",
    "inflacao": "Inflação e poder de compra",
    "juros-compostos": "Juros compostos",
    "liquidez-e-prazo": "Liquidez e prazo",
    "ordem-a-mercado-e-limitada": "Ordem a mercado e limitada",
    "preco-medio": "Preço médio",
    "ir-na-venda": "IR na venda e isenção",
    "stop-loss": "Stop loss",
    "stop-a-mercado-ou-limitada": "Stop a mercado ou limitada",
    "alvo-e-protecao": "Alvo e proteção",
    "medias-moveis": "Médias móveis",
    "bollinger": "Bandas de Bollinger",
    "ifr": "IFR · Índice de Força Relativa",
    "estocastico": "Estocástico",
    "ifr-ou-estocastico": "IFR ou estocástico?",
    "macd": "MACD",
    "atr": "ATR · amplitude média",
    "obv": "OBV · saldo de volume",
    "resumo-tecnico": "Resumo técnico",
    "padrao-de-vela": "Como ler um padrão de vela",
    "alavancagem": "Alavancagem",
    "comprar-com-margem": "Comprar com margem",
    "vender-a-descoberto": "Vender a descoberto",
    "corte-de-perdas": "Corte de perdas forçado",
    "quitar-antes": "Quitar antes e custo da dívida",
    "nota-de-risco": "Nota de risco",
    "ir-e-iof": "IR e IOF da renda fixa",
    "marcacao-a-mercado": "Marcação a mercado",
    "juro-real": "Juro real e inflação",
    "agio-e-pvp": "Ágio e P/VP",
    "taxa-de-administracao": "Taxa de administração",
    "taxa-de-performance": "Taxa de performance e marca d'água",
    "rendimento-da-gestora": "Rendimento da gestora",
    "controle-da-gestora": "Controle da gestora",
    "fusao-de-gestoras": "Fusão de gestoras",
    "previsao-da-meta": "A previsão da meta",
    "retorno-anual-e-acumulado": "Retorno anual e acumulado",
    "sharpe-e-sortino": "Índices de Sharpe e Sortino",
    "giro": "Giro da carteira",
    "nota-da-partida": "A nota da partida",
    "origem-do-retorno": "De onde veio o retorno",
    "correlacao": "Correlação",
    "carreira-do-recem-formado": "A carreira do Recém-formado",
}


def how_to_play(title: str) -> Callable[[Page], None]:
    def recipe(page: Page) -> None:
        how_to_play_topic(page, title)

    recipe.__doc__ = f"{title} no fecho da cena."
    return recipe


def achievement_toast(page: Page) -> None:
    """
    O aviso de "Agora sou sócio": a compra de 100 PETR4 a mercado destrava a conquista no
    pregão seguinte, e o mouse em cima do aviso segura a contagem para o retrato.
    """
    stock_detail(page)
    page.locator("#order-size").fill("100")
    page.get_by_role("button", name=re.compile(r"^Comprar 100 PETR4")).click()
    expect(page.get_by_text(re.compile(r"Comprou"))).to_be_visible()
    api_send(page, "POST", "/api/set-speed", {"speed": 10})
    toast = page.locator("[data-sonner-toast]").filter(has_text="Agora sou sócio")
    toast.wait_for(timeout=60_000)
    toast.hover()
    page.get_by_role("button", name="Pausar simulação").click()
    toast.hover()
    expect(toast).to_be_visible()


def achievement_highlight(page: Page) -> None:
    """
    O botão de ver do aviso da primeira compra: a tela de Conquistas abre com as conquistas
    do aviso marcadas por um anel dourado.
    """
    achievement_toast(page)
    page.locator("[data-sonner-toast]").get_by_role(
        "button", name=re.compile(r"^Ver (conquista|as )")
    ).click()
    row = page.locator("#achievement-first_buy")
    row.wait_for()
    expect(row).to_be_in_viewport()
    # O anel dourado some em 1,5 s e o retrato congela a animação no fim: a marca fica no atributo
    expect(row).to_have_attribute("data-highlighted", "true")


def achievements_default(page: Page) -> None:
    """
    A tela de Conquistas com a primeira compra desbloqueada: uma seção por categoria,
    desbloqueadas primeiro, e o painel com o resumo do jogo base e as expansões.
    """
    achievement_toast(page)
    page.get_by_role("link", name=re.compile(r"^Conquistas")).first.click()
    page.locator("#achievement-first_buy").wait_for()
    page.wait_for_load_state("networkidle")
    # A tela é retratada sem os avisos de cima: o de conquista fecha pelo X e o da compra some sozinho
    page.get_by_role("button", name="Fechar aviso").click()
    expect(page.locator("[data-sonner-toast]")).to_have_count(0, timeout=30_000)


# --- Eleição de 2022 forjada: o 1º turno sai sem vencedor; o 2º turno, ou a virada, vem depois ---

ELECTION_YEAR = 2022
FIRST_ROUND_DAY = "2022-10-02"
RUNOFF_DAY = "2022-10-30"
IMPEACHMENT_DAY = "2025-06-01"
ELECTION_GLOB = "**/api/government/election"
MAP_GLOB = "**/api/government/map"
SOCKET_GLOB = re.compile(r".*/socket\.io/.*")
# O partido do jogador ficou de fora do 2º turno
VIEWER_PARTY_ID = 3
# Além do de quem vê, só este partido de fora tem um jogador à frente; os outros são do computador
RIVAL_FOUNDERS = {4: "Paulo"}
# Os dois primeiros do 1º turno disputam o 2º
FINALISTS = (1, 2)
# Partidos abaixo dessa fração dos votos válidos não ganham cadeira
BARRIER = Decimal("0.05")
HOUSE_SEATS = 101
# As cadeiras de cada partido na casa anterior
PREVIOUS_SEATS = {1: 38, 2: 34, 3: 15, 4: 8, 5: 6}
# Pontos por 100 eleitores: só 80 de cada 100 votam
TURNOUT = Decimal("80")
# Os de fora apoiam um finalista (chave: id do partido que apoia; valor: id do finalista apoiado)
ENDORSEMENTS: dict[int, int | None] = {3: 2, 4: 1, 5: None}


class ForgedParty(NamedTuple):
    id: int
    abbr: str
    name: str
    color: str
    candidate: str


FORGED_PARTIES = (
    ForgedParty(1, "PAS", "Partido da Ação Social", "#1d4ed8", "Marina Costa"),
    ForgedParty(2, "PDC", "Partido Democrata Cívico", "#dc2626", "Renato Vidal"),
    ForgedParty(3, "PVL", "Partido Verde Local", "#16a34a", "Helena Duarte"),
    ForgedParty(4, "PTR", "Partido do Trabalho Regional", "#eab308", "Paulo Nery"),
    ForgedParty(5, "PNM", "Partido Nacional Municipal", "#7c3aed", "Jorge Tavares"),
)
# Fatia de cada partido nos votos válidos (fração)
FIRST_ROUND_SHARES = {
    1: Decimal("0.432"),
    2: Decimal("0.386"),
    3: Decimal("0.091"),
    4: Decimal("0.057"),
    5: Decimal("0.034"),
}
# A virada: quem ficou em 2º no 1º turno vence por 50,9% a 49,1%
RUNOFF_SHARES = {1: Decimal("0.491"), 2: Decimal("0.509")}
RUNOFF_WINNER = 2
# Quem venceu em cada região, por turno: é o que pinta os 27 estados do mapa
FIRST_ROUND_WINNERS = {
    "NORTH": 2,
    "NORTHEAST": 1,
    "MIDWEST": 1,
    "SOUTHEAST": 1,
    "SOUTH": 2,
}
RUNOFF_WINNERS = {"NORTH": 2, "NORTHEAST": 1, "MIDWEST": 2, "SOUTHEAST": 2, "SOUTH": 2}


def party_by_id(party_id: int) -> ForgedParty:
    return next(party for party in FORGED_PARTIES if party.id == party_id)


def forged_parties(viewer: str) -> list[dict[str, Any]]:
    """Os partidos como o painel da eleição os entrega, no que a edição lê."""
    founders = {VIEWER_PARTY_ID: viewer} | RIVAL_FOUNDERS
    return [
        {
            "id": party.id,
            "abbr": party.abbr,
            "name": party.name,
            "color": party.color,
            "founder": founders.get(party.id),
            "is_computer": party.id not in founders,
        }
        for party in FORGED_PARTIES
    ]


def round_party(party: ForgedParty, share: Decimal) -> dict[str, Any]:
    return {
        "party_id": party.id,
        "abbr": party.abbr,
        "name": party.name,
        "color": party.color,
        "is_computer": party.id != VIEWER_PARTY_ID,
        "candidate": {"nickname": None, "name": party.candidate, "color": party.color},
        "vice": None,
        "points": str(share * TURNOUT),
        "share": str(share),
        "promises": [],
    }


def forged_round(
    round_no: int,
    day: str,
    shares: dict[int, Decimal],
    winner: int | None,
    not_voted: str,
    headline: tuple[str, str],
) -> dict[str, Any]:
    """Um turno apurado: a fatia de cada partido que disputou, os finalistas e o vencedor, se já há."""
    return {
        "date": day,
        "election_year": ELECTION_YEAR,
        "round": round_no,
        "headline": headline[0],
        "dek": headline[1],
        "parties": [
            round_party(party, shares[party.id])
            for party in FORGED_PARTIES
            if party.id in shares
        ],
        "finalists": list(FINALISTS),
        "winner": winner,
        "groups": [],
        "not_voted": not_voted,
        "declarations": [],
        "donations": [],
    }


def forged_race() -> dict[str, Any]:
    """O 2º turno que o 1º abre: nenhum partido de fora declarou apoio, e o de quem vê pode declarar."""
    return {
        "finalists": list(FINALISTS),
        "polls": [],
        "next_poll": None,
        "transfers": [
            {
                "party_id": party_id,
                "groups": [],
                "voted": "0",
                "sent": [],
                "undecided": "0",
                "declared": False,
                "endorsed_party_id": None,
            }
            for party_id in ENDORSEMENTS
        ],
        "declarations": [],
        "contributions": [],
        "my_contribution": None,
        "can_declare": True,
        "can_contribute": False,
        "can_add_promise": False,
        "promise_limit": 0,
    }


def elected_house(real: dict[str, Any]) -> dict[str, Any]:
    """A casa eleita em 2022: as cadeiras pelos partidos acima da barreira, pelo método dos maiores restos."""
    above = [
        party for party in FORGED_PARTIES if FIRST_ROUND_SHARES[party.id] >= BARRIER
    ]
    total = sum(FIRST_ROUND_SHARES[party.id] for party in above)
    quotas = {
        party.id: FIRST_ROUND_SHARES[party.id] / total * HOUSE_SEATS for party in above
    }
    seats = {party_id: int(quota) for party_id, quota in quotas.items()}
    leftover = HOUSE_SEATS - sum(seats.values())
    by_remainder = sorted(
        quotas, key=lambda pid: quotas[pid] - seats[pid], reverse=True
    )
    for party_id in by_remainder[:leftover]:
        seats[party_id] += 1
    blocs = [
        {
            "key": party.id,
            "party_id": party.id,
            "abbr": party.abbr,
            "name": party.name,
            "color": party.color,
            "is_computer": party.id != VIEWER_PARTY_ID,
            "votes": str(FIRST_ROUND_SHARES[party.id]),
            "seats": seats.get(party.id, 0),
            "previous_seats": PREVIOUS_SEATS[party.id],
            "governing": False,
            "votes_cast": 0,
            "yes_share": None,
            "defection_share": None,
            "is_mine": party.id == VIEWER_PARTY_ID,
            "federation_id": None,
            "orienting_party_id": None,
        }
        for party in FORGED_PARTIES
    ]
    below = [
        party.abbr for party in FORGED_PARTIES if FIRST_ROUND_SHARES[party.id] < BARRIER
    ]
    return real | {
        "elected": FIRST_ROUND_DAY,
        "takes_office": "2023-01-01",
        "seats": HOUSE_SEATS,
        "majority": HOUSE_SEATS // 2 + 1,
        "blocs": blocs,
        "below": below,
        "slates": [],
        "federations": [],
    }


def forged_map_result(
    round_no: int,
    day: str,
    previous_day: str,
    shares: dict[int, Decimal],
    winners: dict[str, int],
    places_meta: list[dict[str, Any]],
) -> dict[str, Any]:
    """
    A apuração do turno em cada estado e região. O vencedor da região leva cada estado dela com
    uma linha de vantagem; a região soma os votos dos seus estados, para o veredito do jogador
    ler o mesmo número que o mapa.
    """
    places: list[dict[str, Any]] = []
    points_by_state: dict[str, dict[int, Decimal]] = {}
    for place in places_meta:
        if place["kind"] != "STATE":
            continue
        points = {party_id: share * TURNOUT for party_id, share in shares.items()}
        points[winners[place["region"]]] = max(points.values()) + Decimal(1)
        points_by_state[place["code"]] = points
    for place in places_meta:
        if place["kind"] == "STATE":
            points = points_by_state[place["code"]]
        else:
            members = [
                points_by_state[state["code"]]
                for state in places_meta
                if state["kind"] == "STATE" and state["region"] == place["code"]
            ]
            points = {
                party_id: sum(member[party_id] for member in members)
                for party_id in shares
            }
        total = sum(points.values())
        places.append(
            {
                "code": place["code"],
                "entries": [
                    {
                        "party_id": party_id,
                        "share": str(value / total * 100),
                        "points": str(value),
                    }
                    for party_id, value in points.items()
                ],
                "previous_entries": [],
            }
        )
    return {
        "round": round_no,
        "previous_date": previous_day,
        "date": day,
        "national": [
            {
                "party_id": party_id,
                "share": str(share * 100),
                "points": str(share * TURNOUT),
            }
            for party_id, share in shares.items()
        ],
        "places": places,
    }


def forge_pause(page: Page, *, day: str, reason: str) -> None:
    """Dado forjado: a partida pausada no dia pedido, pelo motivo pedido."""

    def change(state: dict | list) -> None:
        assert isinstance(state, dict)
        state["current_date"] = day
        state["pause_reason"] = reason
        state["speed"] = 0

    patch_get(page, STATE_GLOB, change)


FIRST_ROUND_HEADLINE = (
    "PAS e PDC vão ao 2º turno",
    "O PAS teve 43,2% dos válidos e o PDC, 38,6%. A votação é em 30 de outubro.",
)
RUNOFF_HEADLINE = (
    "Virada: Renato Vidal (PDC) vence o 2º turno, com 50,9% dos votos válidos",
    "O PAS tinha liderado o 1º turno e perdeu a eleição. A posse é em 1º de janeiro.",
)
IMPEACHMENT_HEADLINE = (
    "Casa tira Marina Costa (PAS) da Presidência por 71 a 30; Renato Vidal assume",
    "A aprovação ficou abaixo do piso por meses seguidos.",
)


def forge_election_round(page: Page, round_no: int) -> None:
    """
    Dado forjado: o turno `round_no` de 2022 acabou de ser apurado e a partida pausa nele. O
    painel da eleição traz os turnos apurados, o do governo traz a casa eleita e o mapa pinta
    os estados. O 1º turno não tem vencedor; o 2º é a virada do 2º colocado.
    """
    first = round_no == 1
    day = FIRST_ROUND_DAY if first else RUNOFF_DAY
    shares = FIRST_ROUND_SHARES if first else RUNOFF_SHARES
    winners = FIRST_ROUND_WINNERS if first else RUNOFF_WINNERS
    previous_day = "2022-09-25" if first else "2022-10-23"
    viewer = demo_settings()["host"]["nickname"]
    rounds = [
        forged_round(
            1,
            FIRST_ROUND_DAY,
            FIRST_ROUND_SHARES,
            None,
            "20.0",
            FIRST_ROUND_HEADLINE,
        )
    ]
    if not first:
        runoff = forged_round(
            2,
            RUNOFF_DAY,
            RUNOFF_SHARES,
            RUNOFF_WINNER,
            "18.5",
            RUNOFF_HEADLINE,
        )
        runoff["declarations"] = [
            {
                "date": FIRST_ROUND_DAY,
                "party_id": party_id,
                "nickname": viewer if party_id == VIEWER_PARTY_ID else None,
                "endorsed_party_id": endorsed,
            }
            for party_id, endorsed in ENDORSEMENTS.items()
        ]
        rounds.append(runoff)
    forge_pause(
        page,
        day=day,
        reason="FIRST_ROUND_RESULT" if first else "RUNOFF_RESULT",
    )

    def panel(body: dict | list) -> None:
        assert isinstance(body, dict)
        body["today"] = day
        body["phase"] = "BETWEEN_ROUNDS" if first else "AWAITING_TERM"
        body["election_year"] = ELECTION_YEAR
        body["dates"].update(
            first_round=FIRST_ROUND_DAY,
            runoff=RUNOFF_DAY,
            donation_deadline="2022-10-28",
            inauguration="2023-01-01",
        )
        body["can_donate"] = first
        body["finalists"] = list(FINALISTS)
        body["parties"] = forged_parties(viewer)
        body["my_party"] = {
            "party_id": VIEWER_PARTY_ID,
            "is_founder": True,
            "is_candidate": False,
            "contribution": "0",
            "congress": "0",
            "cash": "0",
            "fund": "0",
            "guidance": [],
            "seats": 0,
        }
        body["runoff_race"] = forged_race() if first else None
        body["results"] = rounds
        body["last_result"] = rounds[-1]

    def government(body: dict | list) -> None:
        assert isinstance(body, dict)
        body["today"] = day
        body["congress"]["elected"] = elected_house(body["congress"]["house"])

    def election_map(body: dict | list) -> None:
        assert isinstance(body, dict)
        body["result"] = forged_map_result(
            round_no, day, previous_day, shares, winners, body["places"]
        )
        body["parties"] = [
            {
                "id": party.id,
                "abbr": party.abbr,
                "name": party.name,
                "color": party.color,
            }
            for party in FORGED_PARTIES
        ]
        body["viewer_party_id"] = VIEWER_PARTY_ID
        body["first_round"] = FIRST_ROUND_DAY
        body["runoff"] = RUNOFF_DAY
        body["phase"] = "BETWEEN_ROUNDS" if first else "AWAITING_TERM"

    patch_get(page, ELECTION_GLOB, panel)
    patch_get(page, GOVERNMENT_GLOB, government)
    patch_get(page, MAP_GLOB, election_map)


def open_edition(page: Page, headline: str) -> list[WebSocketRoute]:
    """
    Recarrega a Carteira com as rotas forjadas ligadas e espera a edição extra da pausa. O
    socket é forjado, para o estado real não sobrepor o forjado; os avisos saem por ele.
    """
    sockets = capture_socket(page)
    page.reload()
    page.get_by_role("heading", name="Carteira").wait_for()
    page.wait_for_load_state("networkidle")
    expect(page.get_by_role("dialog", name=headline)).to_be_visible()
    return sockets


def election_first_round_runoff(page: Page) -> None:
    """
    Dado forjado: o 1º turno de 2022 (2 de outubro) sai sem vencedor. Os dois primeiros vão ao
    2º turno e o partido do jogador ficou de fora, ainda sem declarar apoio. A partida pausa no
    resultado; o painel do governo traz a casa eleita e o mapa pinta os 27 estados.
    """
    fund_match(page, funds=False, government=True)
    forge_election_round(page, 1)
    open_edition(page, FIRST_ROUND_HEADLINE[0])


def election_runoff_turnaround(page: Page) -> None:
    """
    Dado forjado: o 2º turno de 2022 (30 de outubro) vira o jogo. Quem ficou em 2º no 1º turno
    vence por 50,9% a 49,1%; os dois turnos vêm no painel e o mapa mostra o 2º turno.
    """
    fund_match(page, funds=False, government=True)
    forge_election_round(page, 2)
    open_edition(page, RUNOFF_HEADLINE[0])


def capture_socket(page: Page) -> list[WebSocketRoute]:
    """
    O socket do app vira um socket forjado: o handshake do socket.io é respondido aqui e o
    servidor não recebe nada. Assim o aviso forjado é o único que chega, sem o dado real.
    """
    routes: list[WebSocketRoute] = []

    def handle(route: WebSocketRoute) -> None:
        route.send(
            '0{"sid":"forjado","upgrades":[],"pingInterval":25000,"pingTimeout":20000,"maxPayload":1000000}'
        )

        def answer(message: str | bytes) -> None:
            if message == "40":
                route.send('40{"sid":"forjado"}')
            elif message == "2":
                route.send("3")

        route.on_message(answer)
        routes.append(route)

    page.route_web_socket(SOCKET_GLOB, handle)
    return routes


def forged_impeachment() -> dict[str, Any]:
    """A queda com o vice assumindo, como o painel do governo a entrega."""

    def person(party_id: int, name: str) -> dict[str, Any]:
        return {"nickname": None, "name": name, "color": party_by_id(party_id).color}

    return {
        "date": IMPEACHMENT_DAY,
        "term_end": "2026-12-31",
        "next_election": "2026-10-04",
        "headline": IMPEACHMENT_HEADLINE[0],
        "dek": IMPEACHMENT_HEADLINE[1],
        "president": person(1, "Marina Costa"),
        "party_abbr": "PAS",
        "successor": person(1, "Renato Vidal"),
        "heir": None,
        "months": 6,
        "floor": 25,
        "yes": 71,
        "no": 30,
        "votes_needed": 68,
    }


def government_impeachment(page: Page) -> None:
    """
    Dado forjado: a casa aprova o impeachment do presidente, com o vice assumindo. A partida
    pausa por ele e o painel do governo traz a queda.
    """
    fund_match(page, funds=False, government=True)
    forge_pause(page, day=IMPEACHMENT_DAY, reason="IMPEACHMENT")

    def government(body: dict | list) -> None:
        assert isinstance(body, dict)
        body["today"] = IMPEACHMENT_DAY
        body["last_impeachment"] = forged_impeachment()

    patch_get(page, GOVERNMENT_GLOB, government)
    open_edition(page, IMPEACHMENT_HEADLINE[0])


GUIDANCE_GLOB = "**/api/government/congress/guidance"
MEASURE_GLOB = "**/api/government/measures/*"
# As três medidas da fila forjada (título, tipo, efeito no resultado em fração do PIB, em reais
# por ano, pontos de inflação, chance de passar) e as duas já votadas (título, tipo, Sim, Não)
FORGED_QUEUE = (
    (
        "Empresas: IR de 29% sobre o lucro",
        "CORPORATE_INCOME_TAX_RATE",
        "-0.0045",
        "-58000000000",
        "0",
        0.88,
    ),
    (
        "Consumo: imposto de 30%",
        "CONSUMPTION_TAX_RATE",
        "0.008",
        "103000000000",
        "0.6",
        0.34,
    ),
    (
        "Isenção de vendas de ações acaba",
        "STOCK_EXEMPTION",
        "0.0002",
        "2500000000",
        "0",
        0.61,
    ),
)
FORGED_VOTED = (
    ("LCI e LCA: IR de 5%", "LCI_LCA_RATE", 54, 47),
    ("Pessoas: IR médio de 12%", "PERSONAL_INCOME_TAX_RATE", 44, 57),
)


def forged_vote(blocs: list[dict[str, Any]], **score: Any) -> dict[str, Any]:
    """O placar de uma votação sobre as bancadas reais da casa; `score` é o previsto ou o apurado."""
    return {
        "blocs": [
            {
                "key": bloc["key"],
                "abbr": bloc["abbr"],
                "color": bloc["color"],
                "seats": bloc["seats"],
                "orientation": index % 2 == 0,
                "guided": False,
                "expected_defectors": 2,
                "yes": None,
                "no": None,
                "defected": None,
                "cause": None,
                "cause_share": None,
                "by_deal": False,
            }
            for index, bloc in enumerate(blocs)
        ],
        "needed": 51,
        "yes": None,
        "no": None,
        "defected": None,
        "low": None,
        "high": None,
        "pass_chance": None,
        "guide": None,
        "own_bloc": None,
    } | score


def forged_measure(
    measure_id: int, title: str, kind: str, day: str, **fields: Any
) -> dict[str, Any]:
    return {
        "id": measure_id,
        "kind": kind,
        "title": title,
        "sector": None,
        "segment": None,
        "stake": None,
        "value": "0.1",
        "proposer": "PAS",
        "proposed": day,
        "status": "QUEUED",
        "vote_date": None,
        "vote": None,
        "effective": None,
        "waiting_days": None,
        "days_left": None,
        "impact": 1,
        "budget_effect": "0",
        "budget_amount": "0",
        "inflation_effect": "0",
        "fulfills_promise": False,
        "can_withdraw": False,
        "can_repropose": False,
    } | fields


def forge_queue(body: dict | list, *, president: bool) -> None:
    """
    Dado forjado: a fila e as votadas sobre a casa real, vistas pelo líder da maior bancada.
    Presidente, ele propôs a fila, que já vem em Sim, e retira e propõe de novo; sem a
    presidência, ainda não orientou nada.
    """
    assert isinstance(body, dict)
    today = date.fromisoformat(body["today"])
    blocs = [bloc for bloc in body["congress"]["house"]["blocs"] if bloc["seats"] > 0]
    mine = max(blocs, key=lambda bloc: bloc["seats"])
    queue = []
    for index, (title, kind, effect, amount, inflation, chance) in enumerate(
        FORGED_QUEUE
    ):
        vote = forged_vote(blocs, low=44, high=58, pass_chance=chance)
        own = next(item for item in vote["blocs"] if item["key"] == mine["key"])
        # O presidente propôs a fila: o voto da bancada dele já vem em Sim
        if president:
            own["guided"], own["orientation"] = True, True
        vote["own_bloc"] = {
            "bloc_key": mine["key"],
            "led_by": None,
            "leader": demo_settings()["host"]["nickname"],
            "guided_by": None,
        }
        vote["guide"] = {
            "bloc_key": mine["key"],
            "abbr": mine["abbr"],
            "seats": mine["seats"],
            "deadline": body["next_vote"],
            "led_by": None,
            "default_orientation": own["orientation"],
            "pulled_value": None,
            "scenarios": [
                {
                    "orientation": yes,
                    "low": 44,
                    "high": 58,
                    "expected_defectors": 2,
                    "pass_chance": scenario,
                    "cause": None,
                    "cause_share": None,
                }
                for yes, scenario in (
                    (True, min(chance + 0.08, 0.97)),
                    (False, max(chance - 0.45, 0.03)),
                )
            ],
            "yes_moves": [],
            "by_deal": False,
        }
        queue.append(
            forged_measure(
                index + 1,
                title,
                kind,
                body["today"],
                vote=vote,
                budget_effect=effect,
                budget_amount=amount,
                inflation_effect=inflation,
                fulfills_promise=index == 0,
                can_withdraw=president,
            )
        )
    for index, (title, kind, yes, no) in enumerate(FORGED_VOTED):
        approved = yes > no
        queue.append(
            forged_measure(
                len(FORGED_QUEUE) + index + 1,
                title,
                kind,
                body["today"],
                status="APPROVED" if approved else "REJECTED",
                vote_date=body["today"],
                vote=forged_vote(blocs, yes=yes, no=no, defected=3),
                effective=(today + timedelta(days=60)).isoformat()
                if approved
                else None,
                can_repropose=president and not approved,
            )
        )
    body["is_president"] = president
    # Antes da primeira posse a página do governo não tem abas
    body["computer_until_inauguration"] = False
    body["queue"] = queue
    body["queue_budget"] = {
        "total": "0.0037",
        "total_amount": "47500000000",
        "result_now": "-0.021",
        "result_if_passes": "-0.0173",
    }


def open_congress(page: Page) -> None:
    """A aba Congresso do governo."""
    page.goto("/government")
    page.get_by_role("tab", name="Congresso").click()
    page.get_by_role("heading", name="Medidas a caminho").wait_for()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def check_row_click(page: Page) -> None:
    """A linha inteira abre a votação: o clique fora do título cai no botão dele."""
    row = (
        page.get_by_role("listitem")
        .filter(has=page.get_by_role("button", name="Sim", exact=True))
        .first
    )
    box = row.bounding_box()
    assert box is not None
    page.mouse.click(box["x"] + box["width"] * 0.6, box["y"] + box["height"] / 2)
    expect(page.get_by_role("dialog")).to_be_visible()
    page.keyboard.press("Escape")
    expect(page.get_by_role("dialog")).to_have_count(0)
    # A foto sai sem o contorno de foco que o diálogo devolve ao título
    page.locator(":focus").blur()
    page.mouse.move(0, 0)


def congress_president(page: Page) -> None:
    """
    Dado forjado: o presidente que lidera a maior bancada vê o Sim do que propôs já marcado.
    A linha abre a votação; o Retirar age sem abri-la.
    """
    fund_match(page, funds=False, government=True)
    patch_get(page, GOVERNMENT_GLOB, lambda body: forge_queue(body, president=True))
    page.route(MEASURE_GLOB, lambda route: route.fulfill(status=204))
    open_congress(page)
    check_row_click(page)
    page.get_by_role("button", name="Retirar").first.click()
    expect(page.get_by_role("dialog")).to_have_count(0)
    page.mouse.move(0, 0)


def congress_leader(page: Page) -> None:
    """
    Dado forjado: o líder de bancada vê os dois votos sem nada marcado; o Sim orienta sem abrir
    a votação, e o resto da linha a abre.
    """
    fund_match(page, funds=False, government=True)
    patch_get(page, GOVERNMENT_GLOB, lambda body: forge_queue(body, president=False))
    page.route(GUIDANCE_GLOB, lambda route: route.fulfill(status=204))
    open_congress(page)
    ballot = page.get_by_role("group", name=re.compile("^Voto do ")).first
    expect(ballot.get_by_role("button", pressed=True)).to_have_count(0)
    ballot.get_by_role("button", name="Sim").click()
    expect(page.get_by_role("dialog")).to_have_count(0)
    check_row_click(page)


def congress_empty(page: Page) -> None:
    """Dado forjado: a aba Congresso sem medida nenhuma a caminho."""
    fund_match(page, funds=False, government=True)

    def panel(body: dict | list) -> None:
        assert isinstance(body, dict)
        body["computer_until_inauguration"] = False
        body["queue"] = []

    patch_get(page, GOVERNMENT_GLOB, panel)
    open_congress(page)
    expect(page.get_by_text("Nenhuma medida a caminho")).to_be_visible()


def congress_vote(page: Page) -> None:
    """Dado forjado: o líder de bancada com a votação de uma medida da fila aberta."""
    fund_match(page, funds=False, government=True)
    patch_get(page, GOVERNMENT_GLOB, lambda body: forge_queue(body, president=False))
    open_congress(page)
    row = (
        page.get_by_role("listitem")
        .filter(has=page.get_by_role("button", name="Sim", exact=True))
        .first
    )
    box = row.bounding_box()
    assert box is not None
    page.mouse.click(box["x"] + box["width"] * 0.6, box["y"] + box["height"] / 2)
    expect(page.get_by_role("dialog")).to_be_visible()
    page.mouse.move(0, 0)
    page.wait_for_timeout(300)


def lobby_outside_match(page: Page) -> None:
    """Lobby do host sem partida ativa, com os cartões do que se usa fora da partida."""
    lobby_with_professions(page)
    page.get_by_text("Simulações salvas").wait_for()


def lobby_outside_match_guest(page: Page) -> None:
    """Dado forjado: o mesmo lobby para quem não é o host, com os cartões travados."""
    lobby_with_professions(page)

    def guest(body: dict | list) -> None:
        assert isinstance(body, dict)
        body["role"] = "PLAYER"
        body["permissions"] = []

    patch_get(page, "**/api/simulation/settings", guest)
    page.reload()
    page.get_by_text("Simulações salvas").wait_for()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


# Uma partida Clássica com a expansão Vida e profissão ligada
CLASSIC_LIFE_RULES = {
    "game_type": "CLASSIC",
    "start_date": "2024-01-02",
    "end_date": "2026-01-05",
    "government_enabled": False,
    "monthly_salary": "8000",
}


def rules_sheet_with_life(page: Page, tab: str) -> Locator:
    """A janela de regras de uma Clássica com a expansão Vida e profissão ligada, na aba `tab`."""
    lobby_with_professions(page, rules=CLASSIC_LIFE_RULES)
    page.get_by_role("button", name="Editar regras").click()
    dialog = page.get_by_role("dialog")
    dialog.get_by_role("tab", name=re.compile(rf"^{tab}")).click()
    page.wait_for_load_state("networkidle")
    return dialog


def lobby_life_expansion(page: Page) -> None:
    """Aba Expansões com o cartão Vida e profissão ligado e à vista, numa Clássica."""
    dialog = rules_sheet_with_life(page, "Expansões")
    dialog.get_by_role("switch", name="Ligar Vida e profissão").evaluate(
        "element => element.scrollIntoView({block: 'start'})"
    )


def lobby_life_rules(page: Page) -> None:
    """Aba Regras de uma Clássica com a expansão ligada: o saldo inicial sem o campo do aporte."""
    dialog = rules_sheet_with_life(page, "Regras")
    expect(dialog.get_by_text("Aporte mensal")).to_have_count(0)


def life_page(page: Page) -> None:
    """Página Vida financeira de um Servidor numa Clássica, no primeiro mês, com o menu lateral."""
    page_with_profession(page, "PUBLIC_SERVANT", "/life", rules=CLASSIC_LIFE_RULES)
    page.get_by_role("heading", name="Vida financeira").first.wait_for()


def life_statement_thirteenth(page: Page) -> None:
    """Extrato de um Servidor depois de dezembro, filtrado em Vida: o 13º salário à vista."""
    page_with_profession(page, "PUBLIC_SERVANT", "/portfolio", rules=CLASSIC_LIFE_RULES)
    api_send(page, "POST", "/api/set-speed", {"speed": 100})
    page.reload()
    clock = page.get_by_text(re.compile(r"^(Pausado · )?\d{2} jan 2025"))
    dialog = page.get_by_role("dialog")
    deadline = time.monotonic() + 200
    while not clock.count():
        if time.monotonic() > deadline:
            raise RuntimeError("A partida não chegou a janeiro de 2025.")
        if dialog.count():
            page.keyboard.press("Escape")
        page.wait_for_timeout(200)
    api_send(page, "POST", "/api/set-speed", {"speed": 0})
    sidebar(page, "Extrato").click()
    page.get_by_role("heading", name="Extrato").first.wait_for()
    page.get_by_role("checkbox", name="Vida").click()
    expect(page.get_by_text("13º salário").first).to_be_visible()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


BANK_NAME = "Banco Aurora"
BANK_TICKER = "AURO3"
# Meses de banco antes do retrato: o bastante para haver crédito, emissão e mês fechado
BANK_HISTORY_UNTIL = "2012-05-10"


def bank_match(page: Page) -> int:
    """
    Leva o host a uma partida com a Expansão Banco, o banco dele fundado e alguns meses de
    operação, e devolve o id do banco. A partida que já tem o banco é reaproveitada.
    """
    host_login(page)
    nickname = demo_settings()["host"]["nickname"]
    running = api_json(page, "/api/simulation/status").get("simulation")
    if running:
        if not running["bank_enabled"]:
            raise RuntimeError(
                "Há uma partida aberta sem a Expansão Banco: encerre antes."
            )
    else:
        page.goto("/lobby")
        page.get_by_role("button", name="Minha preparação").wait_for()
        # Os bots da sala são os que fundam os bancos de bot: entram antes da partida
        add_lobby_bots(page)
        rules = api_json(page, "/api/simulation/settings")["simulation"] | {
            "game_type": "CLASSIC",
            "bank_enabled": True,
            "bot_banks": 3,
            "funds_enabled": False,
            "government_enabled": False,
            "life_enabled": False,
            "derivatives_enabled": False,
            "first_election": None,
            "start_date": "2012-01-02",
            "end_date": "2022-01-03",
            "starting_cash": "1000000",
        }
        api_send(page, "PUT", "/api/simulation/settings", rules)
        api_send(page, "POST", "/api/simulation/create", rules)
    mine = [
        bank
        for bank in api_json(page, "/api/banks")["banks"]
        if bank["owner"] == nickname
    ]
    if not mine:
        api_send(
            page,
            "POST",
            "/api/banks",
            {"name": BANK_NAME, "ticker": BANK_TICKER, "capital": "500000"},
        )
        mine = api_json(page, "/api/banks")["banks"]
        raise_on_every_product(page, mine[0]["id"])
        run_until(page, BANK_HISTORY_UNTIL)
    page.goto("/")
    page.get_by_role("heading", name="Carteira").wait_for()
    dismiss_topic(page)
    return mine[0]["id"]


def raise_on_every_product(page: Page, bank_id: int) -> None:
    """Põe os quatro títulos à venda no teto da taxa, para o banco ter o que o público aplicou."""
    products = api_json(page, f"/api/banks/{bank_id}")["products"]
    api_send(
        page,
        "PUT",
        f"/api/banks/{bank_id}/capture",
        {
            "capture": {
                rule["product"]: {
                    "enabled": True,
                    "rate": rule["rate_cap"],
                    "monthly_volume": "200000",
                }
                for rule in products
            }
        },
    )


def run_until(page: Page, day: str) -> None:
    """Deixa a partida correr até o pregão `day` e pausa."""
    deadline = time.monotonic() + 200
    api_send(page, "POST", "/api/set-speed", {"speed": 10})
    while api_json(page, "/api/get-simulation-state")["current_date"] < day:
        if time.monotonic() > deadline:
            raise RuntimeError(f"A partida não chegou a {day}.")
        page.wait_for_timeout(200)
    api_send(page, "POST", "/api/set-speed", {"speed": 0})


def bank_panel(page: Page, tab: str, ready: str) -> None:
    """A página do banco do host na aba `tab`."""
    page.goto(f"/banks/{bank_match(page)}?tab={tab}")
    page.get_by_text(ready).first.wait_for()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def bank_overview(page: Page) -> None:
    """A aba Suas ações: o que há para decidir e para onde foi o dinheiro do banco."""
    bank_panel(page, "actions", "Para onde foi o dinheiro")


def bank_credit(page: Page) -> None:
    """A aba de crédito: as divisões por nota e por linha e a tabela do que foi emprestado."""
    bank_panel(page, "credit", "Salvar crédito")


def bank_list(page: Page) -> None:
    """A lista de bancos da sala, com o banco do jogador em cima, e o ranking de crédito."""
    bank_match(page)
    page.goto("/banks")
    page.locator('[data-slot="card-title"]', has_text="Seu banco").wait_for()
    page.get_by_text("Ranking de crédito").wait_for()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def forge_debentures(page: Page, *, claims: bool, holdings: bool) -> None:
    """
    Dado forjado das debêntures, no formato exato dos tipos gerados: a nota que caiu e o
    calote aparecem sem esperar os meses da partida. As datas partem do dia da partida.
    """
    today = date.fromisoformat(
        api_json(page, "/api/get-simulation-state")["current_date"]
    )

    def iso(days: int) -> str:
        return (today + timedelta(days=days)).isoformat()

    def offer(number: int, name: str, ticker: str, grade: str, **extra: Any) -> dict:
        return {
            "asset_uuid": f"0b7f8f8e-1111-4c1e-9d0a-00000000000{number}",
            "name": f"Debênture {name} {today.year + 3}",
            "issuer": {"name": name, "ticker": ticker, "company_id": None},
            "kind": "COMMON",
            "grade": grade,
            "rate_index": "CDI",
            "spread": "0.015",
            "effective_annual_rate": "0.1165",
            "maturity_date": iso(3 * 365),
            "income_tax_rate_at_maturity": "0.15",
            "volume": "3000000.00",
            "available": "1250000.00",
            "min_amount": "1000.00",
            "offered_until": iso(25),
            **extra,
        }

    offers = [
        offer(1, "Vale", "VALE3", "A"),
        offer(
            2,
            "Taesa",
            "TAEE11",
            "AA",
            kind="INCENTIVIZED",
            rate_index="IPCA",
            spread="0.0634",
            effective_annual_rate="0.1072",
            maturity_date=iso(5 * 365),
            income_tax_rate_at_maturity="0",
            available="2400000.00",
        ),
        offer(
            3,
            "Magazine Luiza",
            "MGLU3",
            "BB",
            spread="0.035",
            effective_annual_rate="0.1385",
            maturity_date=iso(2 * 365),
            available="180000.00",
            volume="1500000.00",
        ),
    ]
    holding = {
        "asset_uuid": "0b7f8f8e-1111-4c1e-9d0a-000000000009",
        "name": f"Debênture Gol {today.year + 2}",
        "issuer": {"name": "Gol", "ticker": "GOLL4", "company_id": None},
        "kind": "COMMON",
        "grade_at_purchase": "A",
        "grade": "CCC",
        "rate_index": "CDI",
        "spread": "0.015",
        "maturity_date": iso(2 * 365),
        "invested": "10000.00",
        "curve_value": "10000.00",
        "market_value": "9168.97",
        "net_sale_value": "9168.97",
    }
    claim = {
        "claim_id": 7,
        "issuer": {"name": "Oi", "ticker": "OIBR3", "company_id": None},
        "defaulted_on": iso(-5),
        "owed": "10000.00",
        "cash_offer": "2000.00",
        "cash_offer_until": iso(25),
        "settles_on": iso(360),
        "min_recovery": "1000.00",
        "max_recovery": "7000.00",
        "paid": None,
    }
    market = {
        "offers": offers,
        "holdings": [holding] if holdings else [],
        "claims": [claim] if claims else [],
    }

    def respond(route: Route, body: dict[str, Any]) -> None:
        route.fulfill(
            status=200, content_type="application/json", body=json.dumps(body)
        )

    def amount_of(route: Route) -> Decimal:
        query = parse_qs(urlparse(route.request.url).query)
        return Decimal(query.get("amount", ["0"])[0])

    def on_projection(route: Route) -> None:
        amount = amount_of(route)
        gross = (amount * Decimal("1.1165") ** 3).quantize(Decimal("0.01"))
        tax = ((gross - amount) * Decimal("0.15")).quantize(Decimal("0.01"))
        respond(
            route,
            {
                "amount": str(amount),
                "gross": str(gross),
                "income_tax": str(tax),
                "net": str(gross - tax),
            },
        )

    def on_sale_preview(route: Route) -> None:
        # Sem valor no pedido, a venda é do título inteiro
        amount = amount_of(route) or Decimal(holding["market_value"])
        share = amount / Decimal(holding["market_value"])
        curve = (Decimal(holding["curve_value"]) * share).quantize(Decimal("0.01"))
        respond(
            route,
            {
                "amount": str(amount),
                "curve_value": str(curve),
                "market_value": str(amount),
                "income_tax": "0.00",
                "net": str(amount),
            },
        )

    def on_grade(route: Route) -> None:
        ticker = urlparse(route.request.url).path.rsplit("/", 1)[-1]
        months = [
            (today.replace(day=1) - timedelta(days=30 * back)).replace(day=1)
            for back in range(11, -1, -1)
        ]
        grades = ["AA", "AA", "AA", "A", "A", "AA", "A", "A", "BBB", "A", "A", "A"]
        respond(
            route,
            {
                "ticker": ticker,
                "grade": "A",
                "volatility": "0.30",
                "drawdown": "0.15",
                "history": [
                    {"month": month.isoformat(), "grade": grade}
                    for month, grade in zip(months, grades, strict=True)
                ],
            },
        )

    def listing(
        source: dict[str, Any], *, held: str | None = None, in_catalog: bool = True
    ) -> dict[str, Any]:
        """A debênture no formato da lista de renda fixa."""
        exempt = Decimal(source.get("income_tax_rate_at_maturity", "0.15")) == 0
        return {
            "asset_uuid": source["asset_uuid"],
            "name": source["name"],
            "issuer": source["issuer"]["name"],
            "investment_type": "Debênture incentivada" if exempt else "Debênture",
            "rate_index": source["rate_index"],
            "maturity_date": source["maturity_date"],
            "interest_rate": source["spread"],
            "daily_liquidity": False,
            "player_cap": None,
            "offered_until": source.get("offered_until"),
            "risk_premium": None,
            "index_rate": "0.10",
            "effective_annual_rate": source.get("effective_annual_rate"),
            "tax_exempt": exempt,
            "income_tax_rate_at_start": "0" if exempt else "0.225",
            "income_tax_rate_at_maturity": "0" if exempt else "0.15",
            "fx_rate": None,
            "fx_iof_rate": None,
            "profession_offer": False,
            "bank_id": None,
            "available": source.get("available"),
            "in_catalog": in_catalog,
            "fgc_covered": False,
            "credit_grade": source["grade"],
            "ticker": source["issuer"]["ticker"],
            "min_amount": source.get("min_amount"),
            "defaulted_on": None,
            "held_value": held,
        }

    listings = [listing(item) for item in offers]
    if holdings:
        listings.append(
            listing(holding, held=holding["market_value"], in_catalog=False)
        )

    def on_list(route: Route) -> None:
        response = route.fetch()
        route.fulfill(response=response, json=response.json() + listings)

    def on_title(route: Route) -> None:
        uuid = urlparse(route.request.url).path.rsplit("/", 1)[-1]
        respond(route, next(item for item in listings if item["asset_uuid"] == uuid))

    page.route(re.compile(r"/api/fixed-income(\?.*)?$"), on_list)
    page.route(re.compile(r"/api/fixed-income/0b7f8f8e-[^/]+$"), on_title)
    page.route(
        re.compile(r"/api/debentures(\?.*)?$"), lambda route: respond(route, market)
    )
    page.route(re.compile(r"/api/debentures/[^/]+/projection"), on_projection)
    page.route(re.compile(r"/api/debentures/[^/]+/sale-preview"), on_sale_preview)
    page.route(re.compile(r"/api/debentures/grades/"), on_grade)


def open_debentures(page: Page, *, claims: bool, holdings: bool) -> None:
    start_match(page)
    forge_debentures(page, claims=claims, holdings=holdings)
    page.goto("/fixed-income")
    page.get_by_text("Debênture não tem FGC.").wait_for()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


# ========
# Empresas
# ========
# As telas leem respostas forjadas no formato do DTO: o estado nasce pronto, sem esperar os meses da partida.

COMPANY_ID = 3
COMPANY_TODAY = "2021-10-01"
RETAIL_SECTOR = {
    "sector": "RETAIL",
    "driver_value": "0.104",
    "demand_factor": "0.958",
    "market_units": 24000,
    "average_price": "100.00",
    "material_price": "40.00",
    "factory_cost": "40000.00",
    "factory_capacity": 1200,
    "factory_wages": "25000.00",
    "computer_share": "0.62",
}
COMPANY_SECTORS = [
    RETAIL_SECTOR,
    RETAIL_SECTOR
    | {
        "sector": "BUILDER",
        "driver_value": "0.061",
        "demand_factor": "0.94",
        "market_units": 2400,
        "average_price": "1000.00",
        "material_price": "450.00",
        "factory_cost": "40000.00",
        "factory_capacity": 120,
        "factory_wages": "26400.00",
        "computer_share": "0.71",
    },
    RETAIL_SECTOR
    | {
        "sector": "EXPORTER",
        "driver_value": "5.32",
        "demand_factor": "1",
        "market_units": 90000,
        "average_price": "106.40",
        "material_price": "42.56",
        "factory_cost": "40000.00",
        "factory_capacity": 4500,
        "factory_wages": "95760.00",
        "computer_share": "0.88",
    },
    RETAIL_SECTOR
    | {
        "sector": "INDUSTRY",
        "driver_value": "0.029",
        "demand_factor": "1.036",
        "market_units": 60000,
        "average_price": "40.00",
        "material_price": "18.00",
        "factory_cost": "40000.00",
        "factory_capacity": 3000,
        "factory_wages": "26400.00",
        "computer_share": "0.79",
    },
]


def company_month(month: str, sold: int, price: str, limit: str = "DEMAND") -> dict:
    """Um mês fechado no molde do exemplo da conta: 1.000 produzidas a R$ 65 cada."""
    revenue = sold * float(price)
    cost = sold * 65
    before_tax = revenue - cost - 8000 - 5000 - 3500
    tax = max(0.0, before_tax * 0.34)
    profit = before_tax - tax
    stocked = 1000 - sold
    return {
        "month": month,
        "produced": 1000,
        "sold": sold,
        "stock_units": max(0, stocked),
        "price": price,
        "material_cost_per_unit": "40.00",
        "revenue": f"{revenue:.2f}",
        "cost_of_goods": f"{cost:.2f}",
        "quality_cost": "8000.00",
        "depreciation": "5000.00",
        "interest": "3500.00",
        "fines": "0.00",
        "severance": "0.00",
        "tax": f"{tax:.2f}",
        "profit": f"{profit:.2f}",
        "cash_change": f"{profit - stocked * 65 + 5000:.2f}",
        "equity": "108400.00",
        "market_share": f"{sold / 24000:.4f}",
        "limit": limit,
    }


COMPANY_MONTHS = [
    company_month("2021-04-01", 820, "104.00"),
    company_month("2021-05-01", 870, "102.00"),
    company_month("2021-06-01", 1000, "100.00", "CAPACITY"),
    company_month("2021-07-01", 760, "100.00"),
    company_month("2021-08-01", 880, "100.00"),
    company_month("2021-09-01", 900, "100.00"),
]
COMPANY_SUMMARY = {
    "company_id": COMPANY_ID,
    "name": "Lojas Ipê",
    "ticker": "LIPE3",
    "owner_nickname": "",
    "sector": "RETAIL",
    "founded_on": "2021-04-01",
    "listed": False,
    "broken_on": None,
    "market_share": "0.0375",
    "grade": "BBB",
    "is_mine": True,
}
ROOM_COMPANIES = [
    COMPANY_SUMMARY,
    COMPANY_SUMMARY
    | {
        "company_id": 4,
        "name": "Aço Serra",
        "ticker": "ASER3",
        "owner_nickname": "Bruno",
        "sector": "INDUSTRY",
        "founded_on": "2021-05-03",
        "listed": True,
        "market_share": "0.081",
        "grade": None,
        "is_mine": False,
    },
    COMPANY_SUMMARY
    | {
        "company_id": 5,
        "name": "Construtora Alvorada",
        "ticker": "CALV3",
        "owner_nickname": "Carla",
        "sector": "BUILDER",
        "founded_on": "2021-04-01",
        "market_share": "0.052",
        "grade": "A",
        "is_mine": False,
    },
    COMPANY_SUMMARY
    | {
        "company_id": 6,
        "name": "Rio Grande Export",
        "ticker": "RGEX3",
        "owner_nickname": "Bot Diego",
        "sector": "EXPORTER",
        "founded_on": "2021-04-01",
        "broken_on": "2021-08-31",
        "market_share": "0",
        "grade": "CCC",
        "is_mine": False,
    },
]


def company_panel(nickname: str) -> dict:
    """O painel do dono: 2 fábricas (1 em obra), o último mês fechado e o caixa para 2,6 meses."""
    return (
        COMPANY_SUMMARY
        | {"owner_nickname": nickname}
        | {
            "plan": {
                "price": "100.00",
                "production": 1000,
                "quality_budget": "8000.00",
                "payout": "0.2500",
            },
            "next_plan": {
                "price": "96.00",
                "production": 1100,
                "quality_budget": "9000.00",
                "payout": "0.2500",
            },
            "quality": "1.04",
            "balance": {
                "cash": "21840.00",
                "stock_units": 100,
                "stock_value": "6500.00",
                "factories_value": "76333.33",
                "debt": "0.00",
                "equity": "104673.33",
            },
            "factories": [
                {
                    "factory_id": 11,
                    "opened_on": "2021-04-01",
                    "ready_on": "2021-04-01",
                    "book_value": "36333.33",
                    "ready": True,
                },
                {
                    "factory_id": 12,
                    "opened_on": "2021-08-02",
                    "ready_on": "2022-02-01",
                    "book_value": "40000.00",
                    "ready": False,
                },
            ],
            "last_month": COMPANY_MONTHS[-1],
            "months_of_cash": "2.6",
            "sector_info": RETAIL_SECTOR,
        }
    )


def company_shares(company: dict, *, player_id: int) -> dict:
    """As ações de uma empresa da sala: capital fechado, todas com o dono."""
    holder_id = player_id if company["is_mine"] else player_id + 1
    mine = "1000" if company["is_mine"] else "0"
    return {
        "id": company["company_id"],
        "ticker": company["ticker"],
        "name": company["name"],
        "owner_player_id": holder_id,
        "owner": company["owner_nickname"],
        "frozen_until": None,
        "quotas": "1000",
        "nav": "104.67",
        "price": None,
        "reference_price": None,
        "contribution_price": "104.67",
        "contribution_step": "0.00",
        "roe": None,
        "roe_months": 6,
        "selic": "0.0625",
        "premium": "0",
        "rules": {
            "offer_sessions": 5,
            "preference_sessions": 5,
            "leftover_sessions": 5,
            "assembly_sessions": 5,
            "invite_sessions": 5,
            "premium_factor": "2",
            "premium_limit": "0.5",
            "premium_min_months": 6,
        },
        "holders": [
            {
                "kind": "player",
                "player_id": holder_id,
                "nickname": company["owner_nickname"],
                "color": None,
                "quotas": "1000",
                "share": "1",
            }
        ],
        "my_quotas": mine,
        "listed_on": None,
        "offer_quotas": None,
        "offer_sold": None,
        "offer_price": None,
        "offer_raised": None,
        "offer_session": None,
        "offer_ends_on": None,
        "offer_closed_on": None,
        "offer_buyers": None,
        "issuance": None,
        "buyback": None,
        "buyback_room": "0.00",
        "investor_money": {
            "total": "500000.00",
            "free": "500000.00",
            "offer_quotas_covered": None,
            "groups": [],
            "bank_shares": False,
            "company_shares": False,
        },
        "assembly": {
            "options": [],
            "convene_quotas": "100",
            "my_quotas": mine,
            "blocked_founding_until": None,
            "current": [],
            "history": [],
        },
    }


def company_contracts() -> dict:
    """Os contratos do painel: uma proposta da indústria esperando resposta."""
    supplier = {"company_id": 4, "name": "Aço Serra", "owner_nickname": "Bruno"}
    return {
        "contracts": [
            {
                "contract_id": 22,
                "supplier": supplier,
                "buyer": {
                    "company_id": COMPANY_ID,
                    "name": "Lojas Ipê",
                    "owner_nickname": "",
                },
                "price": "39.00",
                "units_per_month": 300,
                "market_price": "40.00",
                "starts_on": None,
                "ends_on": None,
                "closed_on": None,
                "months_left": 6,
                "status": "PROPOSED",
                "proposed_by_me": False,
                "break_fine": "0.00",
            }
        ],
        "partners": [supplier],
        "market_price": "40.00",
        "computer_price": "43.20",
        "min_price": "28.00",
        "max_price": "52.00",
    }


def forge_companies(page: Page, *, owner: bool = True) -> None:
    """
    Dado forjado: a sala, o painel, os meses, a prévia do plano, as ações, os contratos e a
    sigla vêm de respostas montadas no formato do DTO, para toda rodada mostrar o mesmo mês.
    """
    nickname = demo_settings()["host"]["nickname"]
    companies = [
        company | {"owner_nickname": nickname} if company["is_mine"] else company
        for company in ROOM_COMPANIES
    ]
    if not owner:
        companies = [company for company in companies if not company["is_mine"]]
    room = {
        "companies": companies,
        "sectors": COMPANY_SECTORS,
        "min_capital": "100000.00",
        "blocked_until": None,
    }
    preview = {
        "sold": 940,
        "stock_units": 160,
        "revenue": "90240.00",
        "profit": "8217.60",
        "cash_change": "-1182.40",
        "limit": "DEMAND",
    }

    def answer(body: Any) -> Callable[[Route], None]:
        return lambda route: route.fulfill(json=body)

    player_id = api_json(page, "/api/session/me")["player_id"]

    page.route(re.compile(r"/api/companies$"), answer(room))
    for company in companies:
        page.route(
            re.compile(rf"/api/companies/{company['company_id']}/shares$"),
            answer(company_shares(company, player_id=player_id)),
        )
    page.route(
        re.compile(rf"/api/companies/{COMPANY_ID}/contracts$"),
        answer(company_contracts()),
    )
    page.route(
        re.compile(rf"/api/companies/{COMPANY_ID}$"), answer(company_panel(nickname))
    )
    page.route(
        re.compile(rf"/api/companies/{COMPANY_ID}/months$"),
        answer({"months": COMPANY_MONTHS}),
    )
    page.route(
        re.compile(rf"/api/companies/{COMPANY_ID}/plan-preview\?"), answer(preview)
    )
    page.route(
        re.compile(r"/api/companies/ticker-check\?"),
        lambda route: route.fulfill(
            json={
                "ticker": parse_qs(urlparse(route.request.url).query)["ticker"][0],
                "status": "free",
            }
        ),
    )


def company_match(page: Page) -> None:
    """Leva o host a uma partida com a expansão Empresas ligada; a partida que já a tem é reaproveitada."""
    host_login(page)
    running = api_json(page, "/api/simulation/status").get("simulation")
    if running and not running["company_enabled"]:
        raise RuntimeError(
            "Há uma partida aberta sem a expansão Empresas: encerre antes."
        )
    if not running:
        page.goto("/lobby")
        page.get_by_role("button", name="Minha preparação").wait_for()
        rules = api_json(page, "/api/simulation/settings")["simulation"] | {
            "game_type": "CLASSIC",
            "company_enabled": True,
            "bank_enabled": False,
            "funds_enabled": False,
            "government_enabled": False,
            "life_enabled": False,
            "derivatives_enabled": False,
            "first_election": None,
            "start_date": "2021-04-01",
            "end_date": "2025-12-01",
            "starting_cash": "1000000",
        }
        api_send(page, "PUT", "/api/simulation/settings", rules)
        api_send(page, "POST", "/api/simulation/create", rules)
    # O último mês forjado é setembro: a partida anda até a virada dele
    if api_json(page, "/api/get-simulation-state")["current_date"] < COMPANY_TODAY:
        run_until(page, COMPANY_TODAY)


def company_page(page: Page, path: str, ready: str, *, owner: bool = True) -> None:
    """Uma tela das empresas, com as respostas forjadas."""
    company_match(page)
    forge_companies(page, owner=owner)
    page.goto(path)
    page.get_by_text(ready).first.wait_for()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def bank_capture(page: Page) -> None:
    """A aba de captação: os títulos do banco com a taxa e o volume mensal."""
    bank_panel(page, "capture", "Salvar captação")


def bank_result(page: Page) -> None:
    """A aba de resultado: o mês até agora e o lucro de cada mês."""
    bank_panel(page, "result", "Lucro do mês")


def bank_shares(page: Page) -> None:
    """A aba de acionistas: o preço da ação do banco e quem são os donos."""
    bank_panel(page, "holders", "Preço da ação")


def player_credit_offers(page: Page) -> None:
    """A tela de Crédito numa sala com bancos: a linha "Onde pegar" com a melhor oferta escolhida."""
    bank_match(page)
    page.goto("/credit")
    page.get_by_role("button", name="comparar").wait_for()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)


def player_credit_offers_open(page: Page) -> None:
    """A lista de ofertas aberta: o crédito comum e o de cada banco, com o motivo de quem recusa."""
    player_credit_offers(page)
    page.get_by_role("button", name="comparar").click()
    page.get_by_role("radiogroup").wait_for()


def debentures_offers(page: Page) -> None:
    """Renda fixa com debêntures na lista, sem nada na carteira: o aviso de que não há FGC. Dado forjado nas debêntures."""
    open_debentures(page, claims=False, holdings=False)


def debentures_holdings(page: Page) -> None:
    """Renda fixa em "Na carteira", com um título que caiu de A para CCC e um calote com oferta à vista no topo. Dado forjado nas debêntures."""
    open_debentures(page, claims=True, holdings=True)
    expect(page.get_by_text("Calote da Oi")).to_be_visible()
    page.get_by_role("switch").click()
    page.get_by_role("button", name=re.compile(r"^Ordenar por Vale hoje")).wait_for()


def debentures_buy(page: Page) -> None:
    """A compra da debênture da Vale com R$ 5.000 digitados e a prévia até o vencimento. Dado forjado."""
    debentures_offers(page)
    page.get_by_role("row", name=re.compile(r"^Vale")).click()
    # O campo lê centavos: 500000 é R$ 5.000,00. A prévia chega depois da espera da digitação
    with page.expect_response(re.compile(r"/api/debentures/[^/]+/projection")):
        page.get_by_label("Quanto investir").fill("500000")
    page.get_by_role("button", name=re.compile(r"^Investir R\$")).wait_for()


def debentures_sell(page: Page) -> None:
    """A venda do título que caiu de A para CCC, inteiro, com a perda pela nota. Dado forjado."""
    debentures_holdings(page)
    page.get_by_role("row", name=re.compile(r"^Gol")).click()
    page.get_by_role("button", name="Vender").click()
    page.get_by_role("button", name=re.compile(r"^Vender por")).wait_for()


def stock_grade(page: Page) -> None:
    """Detalhe da PETR4 com o cartão da nota de risco e o histórico mensal. Dado forjado na nota."""
    start_match(page)
    forge_debentures(page, claims=False, holdings=False)
    page.goto("/variable-income/PETR4")
    page.get_by_role("heading", name=re.compile("PETR4")).first.wait_for()
    card = page.get_by_text("Nota de risco da empresa")
    card.wait_for()
    page.wait_for_load_state("networkidle")
    dismiss_topic(page)
    card.scroll_into_view_if_needed()


def companies_list(page: Page) -> None:
    """A lista das empresas da sala: a do host primeiro, uma de cada setor e uma quebrada."""
    company_page(page, "/companies", "Empresas da sala")


def company_found(page: Page) -> None:
    """A fundação de uma empresa, com o varejo escolhido e a sigla conferida."""
    company_page(page, "/companies/new", "Fundar uma empresa", owner=False)
    page.get_by_label("Nome da empresa").fill("Lojas Ipê")
    page.get_by_label("Sigla da ação").fill("LIPE")
    page.get_by_role("radio", name=re.compile("^Varejo")).check()
    page.get_by_text("LIPE3 está livre").wait_for()


def company_actions(page: Page) -> None:
    """Suas ações do dono: o que decidir, a mudança marcada, o plano editado com a prévia e as fábricas."""
    company_page(page, f"/companies/{COMPANY_ID}?tab=actions", "Plano do mês seguinte")
    page.get_by_label("Preço por unidade").fill("94,00")
    page.get_by_text("Com este plano, no mês de hoje").wait_for()
    page.wait_for_load_state("networkidle")


def company_result(page: Page) -> None:
    """O resultado: a conta do último mês linha a linha e os meses fechados."""
    company_page(page, f"/companies/{COMPANY_ID}?tab=result", "Meses fechados")


def company_visitor(page: Page) -> None:
    """A empresa de outro jogador, sem as decisões do dono."""
    company_page(page, "/companies/4", "Empresa de Bruno")


def lobby_company_expansion(page: Page) -> None:
    """Aba Expansões com o cartão Empresas ligado e 2 bots fundando empresa, numa Clássica."""
    lobby_with_professions(
        page,
        rules={
            "game_type": "CLASSIC",
            "life_enabled": False,
            "salary_mode": "EQUAL",
            "government_enabled": False,
            "first_election": None,
            "company_enabled": True,
            "bot_companies": 2,
        },
    )
    page.get_by_role("button", name="Editar regras").click()
    dialog = page.get_by_role("dialog")
    dialog.get_by_role("tab", name=re.compile(r"^Expansões")).click()
    dialog.get_by_role("switch", name="Ligar Empresas").evaluate(
        "element => element.scrollIntoView({block: 'start'})"
    )
    page.wait_for_load_state("networkidle")


STATES: dict[str, Callable[[Page], None]] = {
    "lobby/expansao-vida": lobby_life_expansion,
    "lobby/regras-vida": lobby_life_rules,
    "vida/pagina": life_page,
    "vida/extrato-13": life_statement_thirteenth,
    "profissao/clt": profession_clt,
    "profissao/exportador": profession_exporter,
    "profissao/exportador-trava": profession_exporter_lock,
    "profissao/autonomo": profession_freelancer,
    "profissao/empreendedor": profession_entrepreneur,
    "profissao/aposentado": profession_retiree,
    "profissao/aposentado-resgate": profession_retiree_redeem,
    "profissao/auxilio": profession_welfare,
    "profissao/auxilio-curso": profession_welfare_course,
    "profissao/recem-formado": profession_new_graduate,
    "profissao/recem-formado-mestrado": profession_new_graduate_masters,
    "profissao/autonomo-parado": profession_freelancer_stalled,
    "profissao/servidor": profession_public_servant,
    "profissao/bancario": profession_banker,
    "profissao/corretor": profession_broker,
    "profissao/corretor-inicio": profession_broker_start,
    "profissao/locador": profession_landlord,
    "profissao/locador-sem-imoveis": profession_landlord_without_properties,
    "profissao/administrador": profession_administrator,
    "profissao/administrador-trocando": profession_administrator_switching,
    "renda-variavel/corretor": stocks_list_broker,
    "meta/clt": goal_clt,
    "credito/servidor-consignado": credit_public_servant_payroll,
    "carteira/clt": portfolio_clt,
    "carteira/empreendedor": portfolio_entrepreneur,
    "carteira/aposentado": portfolio_retiree,
    "carteira/auxilio": portfolio_welfare,
    "carteira/vazia": portfolio_empty,
    "carteira/locador": portfolio_landlord,
    "renda-variavel/detalhe": stock_detail,
    "renda-variavel/nota-de-risco": stock_grade,
    "renda-fixa/debentures": debentures_offers,
    "renda-fixa/debentures-carteira": debentures_holdings,
    "renda-fixa/debentures-compra": debentures_buy,
    "renda-fixa/debentures-venda": debentures_sell,
    "renda-variavel/grafico-cartao-padroes": stock_chart_card_patterns,
    "renda-variavel/grafico-cartao-padroes-aberto": stock_chart_card_patterns_open,
    "renda-variavel/grafico-tela-cheia": stock_chart_fullscreen,
    "renda-variavel/grafico-tela-cheia-recolhido": stock_chart_fullscreen_collapsed,
    "renda-variavel/grafico-tela-cheia-padroes": stock_chart_fullscreen_patterns,
    "renda-variavel/noticias-no-grafico": stock_chart_news,
    "extrato/extrato": statement,
    "extrato/extrato-filtrado": statement_filtered,
    "extrato/calendario-ano-aberto": statement_calendar_open,
    "renda-variavel/livro-com-ordem": stock_detail_with_order,
    "renda-variavel/boleta-stop": ticket_stop,
    "renda-variavel/ordem-stop-pendente": stop_order_pending,
    "renda-variavel/boleta-venda-com-posicao": ticket_sell_with_position,
    "renda-variavel/boleta-oco": ticket_oco,
    "renda-variavel/ordem-oco-pendente": oco_pending,
    "renda-variavel/boleta-compra-faixa-saida": purchase_strip,
    "renda-variavel/boleta-oco-vendido": ticket_oco_short,
    "renda-variavel/boleta-oco-vendido-chamada": ticket_oco_short_call,
    "renda-variavel/lista": stocks_list,
    "renda-variavel/lista-filtrada": stocks_list_filtered,
    "renda-variavel/boleta-venda-a-descoberto": ticket_short_sale,
    "renda-variavel/boleta-margem": ticket_margin,
    "renda-variavel/boleta-margem-stop-limitada": ticket_margin_stop_limit,
    "renda-variavel/acao-vendida-a-descoberto": short_position,
    "renda-variavel/grafico-linhas-comprado": chart_order_lines_bought,
    "renda-variavel/grafico-linhas-vendido": chart_order_lines_short,
    "renda-variavel/grafico-linhas-oculto": chart_order_lines_hidden,
    "carteira/operacoes-alavancadas": portfolio_leveraged,
    "carteira/emprestimo": portfolio_lending,
    "mapa/padrao": map_default,
    "mapa/estados-expandido": map_states_expanded,
    "mapa/primeira-pesquisa": map_first_poll,
    "mapa/regiao": map_by_region,
    "mapa/erro": map_error,
    "preparacao/profissao": preparation_profession,
    "preparacao/profissao-escolhida": preparation_profession_selected,
    "preparacao/profissao-dica": preparation_profession_tag_open,
    "preparacao/profissao-sem-governo": preparation_profession_no_government,
    "preparacao/profissao-sem-inflacao": preparation_profession_no_inflation,
    "preparacao/profissao-partida-salva": preparation_profession_saved_match,
    "preparacao/profissao-recusa": preparation_profession_refused,
    "renda-fixa/cdb-da-casa": fixed_income_house_cdb,
    "renda-fixa/sem-cdb-da-casa": fixed_income_without_house_cdb,
    "renda-variavel/livro-ordem-parcial": book_partial_order,
    "renda-variavel/livro-automatico": book_automatic,
    "renda-variavel/livro-clique-preenche": book_click_fills,
    "renda-variavel/livro-clique-propria": book_own_row,
    "renda-variavel/livro-mostrar-todas": book_show_all,
    "renda-variavel/livro-dica": book_hint,
    "renda-variavel/livro-carregando": book_loading,
    "renda-variavel/livro-historico": book_history,
    "renda-variavel/livro-erro": book_error,
    "renda-variavel/livro-vazio": book_empty,
    "renda-variavel/livro-texto-longo": book_long_text,
    "topbar/padrao": topbar_default,
    "topbar/padrao-1366": topbar_1366,
    "topbar/pausado": topbar_paused,
    "topbar/dica-tracinho": topbar_pip_hint,
    "topbar/menu-aberto": topbar_menu_open,
    "topbar/operando-gestora": topbar_operating_fund,
    "topbar/governa-dica": topbar_governing_hint,
    "topbar/governa-menu": topbar_governing_menu,
    "topbar/cheque-especial": topbar_overdraft,
    "topbar/nome-longo-1366": topbar_long_fund_name,
    "topbar/classica": topbar_classic,
    "topbar/carregando": topbar_loading,
    "gestoras/sem-gestora": funds_none,
    "gestoras/fundada-vazia": funds_founded,
    "gestoras/fechada": funds_closed,
    "gestoras/oferta-aberta": funds_offer_open,
    "gestoras/oferta-encerrada": funds_offer_closed,
    "gestoras/carregando": funds_loading,
    "gestoras/erro": funds_error,
    "gestoras/texto-longo": funds_long_text,
    "gestoras/cotista": funds_viewer,
    "gestoras/lista-blocos": room_blocks,
    "gestoras/lista-presidente": room_president,
    "gestoras/lista-duas-geridas": room_two_held,
    "gestoras/fundar": found_fund_open,
    "gestoras/fundar-preenchida": found_fund_filled,
    "gestoras/fundar-sigla-recusada": found_fund_ticker_taken,
    "gestoras/dialogo-oferta": dialog_offer,
    "gestoras/dialogo-oferta-grande": dialog_offer_too_big,
    "gestoras/dialogo-levar": dialog_contribute,
    "gestoras/dialogo-taxas": dialog_fees,
    "gestoras/dialogo-tipo": dialog_risk_type,
    "gestoras/conta-da-gestora": fund_account_stock,
    "gestoras/gestor-vendendo": fund_selling,
    "gestoras/gestor-governa": fund_governing,
    "gestoras/painel-congelado": fund_frozen_panel,
    "gestoras/dica-agio": fund_premium_hint,
    "gestoras/aba-acoes": tab_actions,
    "gestoras/aba-acoes-fechada": tab_actions_closed,
    "gestoras/aba-acoes-cotista": tab_actions_holder,
    "gestoras/aba-resultado": tab_result,
    "gestoras/aba-resultado-fechada": tab_result_closed,
    "gestoras/aba-carteira": tab_portfolio,
    "gestoras/aba-carteira-congelada": tab_portfolio_frozen,
    "gestoras/aba-cotas": tab_quotas,
    "gestora/cotas-emissao": tab_quotas_issuance,
    "gestora/preferencia-dialogo": preference_dialog,
    "gestora/emissao-estimativa": issuance_estimate_dialog,
    "gestora/emissao-sem-captacao": issuance_no_estimate,
    "gestora/compra": fund_purchase_answers,
    "gestora/resultado": fund_result_history,
    "gestora/carteira": fund_portfolio_month,
    "gestoras/aba-config": tab_settings,
    "gestoras/publico-emissoes": audiences_free,
    "gestoras/publico-emissoes-fechada": audiences_closed,
    "gestoras/publico-emissoes-geral": audiences_reach,
    "gestoras/publico-emissoes-cotista": audiences_viewer,
    "gestoras/publico-emissoes-dialogo": audiences_issuance,
    "gestoras/config-automatico": settings_automatic,
    "gestora/configuracoes-resumo-automatico": settings_automatic_summary,
    "estrategias/conta-gestora": strategies_fund_account,
    "estrategias/rebalanceamento-alvos": strategies_target_form,
    "estrategias/painel-alocacao": strategies_target_allocation,
    "gestoras/carteira-automatico": fund_automatic_presidency,
    "gestoras/aba-assembleia": tab_assembly,
    "gestoras/aba-assembleia-taxa": tab_assembly_fee,
    "gestora/assembleia-taxa-bots": assembly_fee_bots,
    "gestoras/aba-assembleia-vazia": tab_assembly_empty,
    "gestoras/aba-assembleia-fusao": tab_assembly_merge,
    "gestoras/aba-acoes-fusao": tab_actions_merge,
    "gestoras/co-gestores": comanagers_card,
    "gestoras/co-gestores-cheio": comanagers_full,
    "gestoras/dialogo-convidar-co-gestor": comanager_invite_dialog,
    "gestoras/dialogo-parte-co-gestor": comanager_share_dialog,
    "gestoras/dialogo-remover-co-gestor": comanager_remove_dialog,
    "gestoras/co-gestor-opera": comanager_view,
    "gestoras/convite-co-gestor": comanager_invite_received,
    "lobby-negocios/padrao": lobby_ventures_default,
    "lobby-negocios/novo": lobby_ventures_new,
    "lobby-negocios/aquisicao-hostil": lobby_ventures_takeover,
    "lobby-negocios/nomes-longos": lobby_ventures_long_text,
    "lobby-negocios/fundar-vazia": lobby_fund_blank,
    "lobby-negocios/fundar-preenchida": lobby_fund_filled,
    "lobby-negocios/sigla-recusada": lobby_fund_ticker_taken,
    "lobby-negocios/texto-longo": lobby_fund_long_text,
    "lobby-negocios/expansao-desligada": lobby_fund_disabled,
    "lobby-negocios/carregando": lobby_fund_loading,
    "lobby-negocios/erro-ao-salvar": lobby_fund_save_failed,
    "lobby/novidades-faixa": lobby_news_banner,
    "lobby/novidades-aberto": lobby_news_dialog,
    "lobby/novidades-versao-antiga": lobby_news_older_release,
    "lobby/fora-da-partida": lobby_outside_match,
    "lobby/fora-da-partida-convidado": lobby_outside_match_guest,
    "lobby/cogestao-quem-funda": lobby_comanagers_founder,
    "lobby/cogestao-convidado": lobby_comanagers_guest,
    "lobby/cogestao-vazio": lobby_comanagers_alone,
    "regras/expansoes": lobby_expansions,
    "lobby/intensidade-exagerada": lobby_intensity_exaggerated,
    "economia/aviso-intensidade": economy_intensity_warning,
    "lobby/tipo-expansoes-desligadas": lobby_game_type_expansions_off,
    "lobby/tipo-aquisicao-hostil": lobby_game_type_takeover,
    "lobby/equipes-aquisicao-hostil": lobby_takeover_teams,
    "lobby/equipes-aquisicao-conflito": lobby_takeover_teams_conflict,
    "lobby/expansao-livre": lobby_expansion_free,
    "lobby/bot-em-lote-alavancado": lobby_bot_batch_leverage,
    "lobby/bot-individual-alavancado": lobby_bot_single_leverage,
    "renda-variavel/cota-gestora": stock_fund_quota,
    "gestoras/sem-gestora-lista": funds_room_list,
    "renda-variavel/estatal": stock_state_owned,
    "estatal/detalhe": stock_state_company_detail,
    "estatal/detalhe-presidente": stock_state_company_president,
    "estatal/ano-fechado": stock_state_company_closed_year,
    "estatal/fundar-sorteada": found_state_company_drawn,
    "estatal/fundar-esgotada": found_state_company_exhausted,
    "ofertas/pagina": offers_page,
    "ofertas/vazia": offers_empty,
    "ofertas/janela": offers_window,
    "conta/pessoal-boleta": account_ticket_personal,
    "conta/gestora-boleta": account_ticket_fund,
    "conta/soberano-boleta": account_ticket_sovereign,
    "backtest/muitos-futuros-formulario": backtest_futures_form,
    "backtest/muitos-futuros-consolidado": backtest_futures_summary,
    "conta/soberano-cota": account_ticket_sovereign_quota,
    "boleta/fundo-sem-caixa": account_ticket_sovereign_empty,
    "central-dados/importar-lote": import_assets_batch,
    "bots/configuracao-aberta": bot_preset_picker,
    "bots/lote-pela-nota": bot_batch_score_draw,
    "bots/sala-com-bots": lobby_with_bots,
    **{
        f"como-jogar/{slug}": how_to_play(title)
        for slug, title in HOW_TO_PLAY_TOPICS.items()
    },
    "conquista/aviso": achievement_toast,
    "conquista/destaque": achievement_highlight,
    "conquistas/padrao": achievements_default,
    "election_first_round_runoff": election_first_round_runoff,
    "election_runoff_turnaround": election_runoff_turnaround,
    "government_impeachment": government_impeachment,
    "congresso/presidente": congress_president,
    "congresso/lider": congress_leader,
    "congresso/votacao": congress_vote,
    "congresso/sem-fila": congress_empty,
    "derivativos/opcoes-protecao": options_protect,
    "derivativos/opcoes-venda-coberta": options_covered_sale,
    "derivativos/opcoes-venda-descoberta": options_naked_confirm,
    "derivativos/opcoes-com-posicoes": options_positions,
    "derivativos/futuros-sem-posicao": futures_empty,
    "derivativos/futuros-com-posicao": futures_position,
    "derivativos/futuros-sem-caixa": futures_short_of_cash,
    "derivativos/carteira": portfolio_derivatives,
    "banco-visao": bank_overview,
    "banco-credito": bank_credit,
    "banco-lista": bank_list,
    "banco-captacao": bank_capture,
    "banco-resultado": bank_result,
    "banco-acoes": bank_shares,
    "credito-ofertas-bancos": player_credit_offers,
    "credito-ofertas-abertas": player_credit_offers_open,
    "lobby/expansao-empresas": lobby_company_expansion,
    "empresas/lista": companies_list,
    "empresas/fundar": company_found,
    "empresas/suas-acoes": company_actions,
    "empresas/resultado": company_result,
    "empresas/visitante": company_visitor,
}
