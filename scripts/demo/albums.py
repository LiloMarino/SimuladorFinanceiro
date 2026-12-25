"""
Os álbuns da demonstração: telas da documentação tiradas da mesma partida, sem vídeo.

Cada álbum é um bloco do roteiro, com a sua partida. Sem vídeo, os cliques vão direto
pelo Playwright e o tempo corre na velocidade máxima até a tela mostrar o que se pede.
"""

import re
import time
from contextlib import suppress
from urllib.parse import urljoin

from playwright.sync_api import Locator, Page
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from scripts.demo.director import Director
from scripts.demo.server import demo_settings
from scripts.demo.steps import (
    GOVERNMENT_RULES,
    back_to_lobby,
    card,
    change_rules,
    debug,
    guided_order,
    open_portfolio,
    reload_quietly,
    second_player,
    send,
    sidebar,
    speed,
    start_government_match,
    start_match,
    wait_news,
    wait_toasts,
)

# Uma estratégia por bot: o ranking, o risco e a nota mostram perfis diferentes
BOTS = {
    "Vovô Investidor": "buy_and_hold",
    "Febril": "market_thermometer",
    "Elástico": "bollinger",
    "Sobrevendido": "rsi",
    "Cruzado": "moving_average_cross",
}

# Quanto a anfitriã aplica em cada ativo no começo da partida
STOCKS = {
    "PETR4": 12000,
    "VALE3": 10000,
    "ITUB4": 12000,
    "WEGE3": 10000,
    "BBAS3": 10000,
    "BOVA11": 9000,
}
# O começo do nome basta: a oferta de cada emissor muda de partida para partida
BONDS = {"CDB Nubank": 6000, "LCA": 4000}
TITLES = {"Tesouro Prefixado 2030": 5000, "Tesouro IPCA+ 2028": 5000}

# A carteira da presidente: a retrospectiva do ano mostra o que o mercado fez com ela
GOVERNMENT_STOCKS = {"PETR4": 8000, "VALE3": 6000, "ITUB4": 6000}
# A Selic nas mãos do governo, para o cartão do Copom ter o que decidir
GOVERNMENT_ALBUM_RULES = {"starting_cash": 30000, "selic_control": "GOVERNMENT"}

PORTFOLIO_RULES = {"starting_cash": 100000, "monthly_contribution": 1000}

# O Servidor tem salário estável e consignado; o salário da sala deixa sobra no mês
PROFESSION_RULES = {
    "game_type": "FINANCIAL_INDEPENDENCE",
    "life_enabled": True,
    "salary_mode": "PROFESSIONS",
    "monthly_salary": "8000",
    "starting_cash": 100000,
}
PROFESSION_STOCKS = {"PETR4": 15000, "ITUB4": 10000, "BOVA11": 8000}


def visit(director: Director, page: Page, path: str) -> None:
    """Abre a rota do começo: a troca de rota dentro do app herda a rolagem."""
    page.goto(urljoin(page.url, path))
    director.wait(2.0)


def add_bots(page: Page) -> None:
    """Os bots entram na sala antes da partida começar."""
    bots = [
        {"nickname": nickname, "strategy_key": key, "params": {}}
        for nickname, key in BOTS.items()
    ]
    send(page.request, page, "POST", "/api/simulation/bots/batch", {"bots": bots})


def buy_holdings(page: Page) -> None:
    """A carteira da anfitriã, com ações, ETF, renda fixa e Tesouro."""
    api = page.request
    for ticker, amount in STOCKS.items():
        order = {"type": "market", "action": "buy", "amount": amount}
        send(api, page, "POST", f"/api/variable-income/{ticker}/orders", order)
    offers = api.get(urljoin(page.url, "/api/fixed-income")).json()
    bonds = {
        next(o["asset_uuid"] for o in offers if o["name"].startswith(name)): value
        for name, value in BONDS.items()
    }
    titles = api.get(urljoin(page.url, "/api/treasury")).json()["titles"]
    bonds |= {t["asset_uuid"]: TITLES[t["name"]] for t in titles if t["name"] in TITLES}
    for uuid, value in bonds.items():
        send(api, page, "POST", f"/api/fixed-income/{uuid}/buy", {"quantity": value})


def play_until(director: Director, page: Page, date: str) -> None:
    """
    Corre a partida na velocidade máxima até o relógio do topo mostrar `date`. A 100x um
    mês passa num piscar, e a expressão aceita uma faixa deles. Os diálogos da eleição
    pausam a partida: fechados, ela segue. Eles abrem um instante depois da pausa, e o
    clique que os encontra na frente é tentado de novo na volta seguinte.
    """
    clock = page.get_by_text(re.compile(rf"^(Pausado · )?\d{{2}} {date}"))
    pause_button = page.get_by_role("button", name="Pausar simulação")
    dialog = page.get_by_role("dialog")
    deadline = time.monotonic() + 400
    while not clock.count():
        assert time.monotonic() < deadline, f"a partida não chegou a {date}"
        if dialog.count():
            page.keyboard.press("Escape")
        elif not pause_button.count():
            with suppress(PlaywrightTimeoutError):
                speed(page, 100).click(timeout=2_000)
        director.wait(0.3)
    if pause_button.count():
        pause_button.click()
    director.wait(1.0)
    while dialog.count():
        page.keyboard.press("Escape")
        director.wait(0.5)
    wait_toasts(page)


def tall_shot(
    director: Director, page: Page, name: str, target: Locator | None = None
) -> None:
    """
    Na partida quem rola é o miolo ao lado do menu: a janela cresce até ele caber
    inteiro, e a tela ou o `target` saem sem corte.
    """
    size = page.viewport_size
    assert size
    extra = page.locator("[data-slot=sidebar-inset]").evaluate(
        "el => el.scrollHeight - el.clientHeight"
    )
    page.set_viewport_size(
        {"width": size["width"], "height": size["height"] + max(extra, 0)}
    )
    director.wait(1.0)
    director.shot(name, target)
    page.set_viewport_size(size)


def lobby_screens(director: Director, page: Page) -> None:
    """O lobby e o que se faz sem partida: regras, bots, ferramentas e backtest."""
    visit(director, page, "/lobby")
    with director.album("lobby-screens"):
        dialog = page.get_by_role("dialog")
        page.get_by_role("button", name="Editar regras").click()
        dialog.get_by_role("button", name=re.compile(r"^(Três|Cinco) anos com")).click()
        page.get_by_role("menuitem", name=re.compile("Três anos")).click()
        # O aviso do preset chega pelo servidor, depois do clique
        page.locator("[data-sonner-toast]").first.wait_for()
        wait_toasts(page)
        director.shot("match-rules", dialog)
        dialog.get_by_text("Tipo de partida", exact=True).evaluate(
            "el => el.closest('fieldset').scrollIntoView({block: 'start'})"
        )
        director.wait(0.5)
        director.shot("match-types", dialog)
        page.keyboard.press("Escape")
        dialog.wait_for(state="hidden")

        director.shot(
            "invite", page.locator("header").filter(has_text="Convide pelo link")
        )

        page.get_by_role("button", name="Adicionar bot").first.click()
        dialog.get_by_role("tab", name="Em lote").click()
        dialog.get_by_role("radio", name=re.compile("^Sortear para cada bot")).click()
        dialog.get_by_label("Quantidade").fill("5")
        director.wait(1.0)
        director.shot("bots-batch", dialog)
        # A sala com os bots dentro aparece atrás das telas seguintes
        dialog.get_by_role("button", name="Adicionar 5").click()
        dialog.wait_for(state="hidden")

        visit(director, page, "/lobby")
        wait_toasts(page)
        tools = page.locator("section").filter(has_text="Fora da partida")
        director.shot("tutorials-lobby", tools.last)

        page.get_by_role("button", name=re.compile(r"^Como jogar")).click()
        # A animação do tópico termina no quadro que conta a ideia inteira
        dialog.get_by_text("0:18 / 0:18").wait_for(timeout=30_000)
        director.shot("how-to-play", dialog)
        page.keyboard.press("Escape")

        visit(director, page, "/correlation")
        page.get_by_role("button", name="Um de cada setor").first.click()
        cells = page.get_by_role("button", name=re.compile(" × "))  # noqa: RUF001
        cells.first.wait_for()
        director.wait(1.0)
        director.shot("correlation")
        cells.nth(1).click()
        director.wait(1.0)
        director.shot("correlation-pinned")

        visit(director, page, "/import-assets")
        director.shot("import-assets")
        visit(director, page, "/achievements")
        director.shot("achievements")

        backtest_screens(director, page)

        # O desafio por último: a pergunta corre no relógio e segue aberta
        visit(director, page, "/lobby")
        page.get_by_role("button", name="Começar").click()
        page.get_by_role("button", name="Sobe").wait_for()
        director.shot("candle-challenge", page.get_by_role("dialog"))


def backtest_screens(director: Director, page: Page) -> None:
    """Os dois modos do backtest, com as mesmas estratégias: o formulário as guarda."""
    visit(director, page, "/backtest/new")
    add = page.get_by_role("button", name="Adicionar estratégia")
    add.click()
    for label in ("Cruzamento de médias", "Momentum de 12 meses", "IFR (RSI)"):
        add.click()
        choice = page.get_by_role("combobox").filter(has_text="Comprar e segurar")
        choice.last.click()
        page.get_by_role("option", name=label).click()
    page.get_by_role("button", name="Rodar backtest").click()
    page.wait_for_url(re.compile("/match-result/"), timeout=120_000)
    director.wait(3.0)
    wait_toasts(page)
    director.shot("backtest-period", page.locator("body"))

    visit(director, page, "/backtest/new?modo=futuros")
    page.get_by_role("button", name="20", exact=True).click()
    page.get_by_role("button", name="Rodar muitos futuros").click()
    page.wait_for_url(re.compile(r"/backtest/futures\?"), timeout=300_000)
    page.get_by_text("100% CDI (régua)").wait_for()
    director.wait(1.0)
    wait_toasts(page)
    director.shot("backtest-futures")


def match_screens(director: Director, page: Page) -> None:
    """A partida principal: cerca de um ano e meio manual, o resto no automático."""
    add_bots(page)
    start_match(page, PORTFOLIO_RULES)
    open_portfolio(director, page)
    buy_holdings(page)
    loan = {"amount": 8000, "term_months": 36}
    send(page.request, page, "POST", "/api/credit/loans", loan)
    play_until(director, page, "(mai|jun|jul) 2024")
    with director.album("match-screens"):
        for path, name in (
            ("/portfolio", "portfolio"),
            ("/statement", "statement"),
            ("/economy", "economy"),
            ("/journal", "newspaper"),
            ("/credit", "credit"),
        ):
            visit(director, page, path)
            director.shot(name)
        rating = page.locator("[data-slot=card]").filter(has_text="Pagamentos em dia")
        tall_shot(director, page, "credit-rating", rating.last)
        asset_screens(director, page)
        fixed_income_screens(director, page)

        visit(director, page, "/settings")
        tall_shot(director, page, "settings")

        visit(director, page, "/statistics")
        score = card(page, "Sua nota:")
        tall_shot(director, page, "match-score", score)
        page.get_by_role("tab", name="Risco").click()
        director.wait(1.5)
        tall_shot(director, page, "drawdown", card(page, "Distância do pico"))

        # O automático trava as boletas: ele vem depois das telas de ordem
        strategy_screens(director, page)

        speed(page, 100).click()
        page.wait_for_url(re.compile("/match-result/"), timeout=400_000)
        # A conquista de chegar ao fim avisa por cima do pódio
        page.locator("[data-sonner-toast]").first.wait_for()
        wait_toasts(page)
        director.wait(1.0)
        director.shot("match-result")
        # O log das ordens dos bots abre com o fim da partida
        bot_log_screen(director, page)


def bot_log_screen(director: Director, page: Page) -> None:
    """O relatório do fim da partida abre o cartão do bot, e o cartão abre o log."""
    page.get_by_role("row", name=re.compile("Cruzado")).get_by_text(
        "Cruzado", exact=True
    ).click()
    page.get_by_role("button", name="Ver o log das ordens").click()
    log = page.get_by_role("dialog", name="O que Cruzado fez")
    log.get_by_role("row").nth(1).wait_for()
    director.wait(1.0)
    director.shot("bot-log", log)


def found_fund(
    page: Page, name: str, ticker: str, cash: int, stocks: dict[str, int]
) -> int:
    """Funda a gestora, aporta, abre a oferta e aplica o caixa dela em ações."""
    api = page.request
    fees = {"management_fee": "0.02", "performance_fee": "0.2"}
    response = api.post(
        urljoin(page.url, "/api/funds"),
        data={"name": name, "ticker": ticker, **fees},
    )
    assert response.ok, response.text()
    fund_id = response.json()["id"]
    send(api, page, "POST", f"/api/funds/{fund_id}/contributions", {"cash": cash})
    send(api, page, "POST", f"/api/funds/{fund_id}/offer", {"quotas": "1000"})
    for stock, amount in stocks.items():
        order = {"type": "market", "action": "buy", "amount": amount}
        path = f"/api/variable-income/{stock}/orders"
        send(api, page, "POST", path, order, account=fund_id)
    return fund_id


def funds_screens(director: Director, page: Page) -> None:
    """Duas pessoas, cada uma com a sua gestora e cotista da gestora da outra."""
    add_bots(page)
    guest = second_player(page, "Beto")
    start_match(page, {"funds_enabled": True, "starting_cash": 600000})
    stocks = {"PETR4": 70000, "VALE3": 60000, "ITUB4": 50000, "BBAS3": 30000}
    own = found_fund(page, "Aurora Gestão", "AURO11", 250000, stocks)
    stocks = {"ITUB4": 60000, "WEGE3": 50000}
    found_fund(guest, "Horizonte Capital", "HORI11", 150000, stocks)
    for player, ticker in ((page, "HORI11"), (guest, "AURO11")):
        order = {"type": "market", "action": "buy", "amount": 30000}
        path = f"/api/variable-income/{ticker}/orders"
        send(player.request, player, "POST", path, order)
    open_portfolio(director, page)
    play_until(director, page, "(mar|abr|mai) 2024")
    with director.album("funds-screens"):
        visit(director, page, "/funds")
        director.shot("funds-room")
        visit(director, page, f"/funds/{own}?tab=result")
        tall_shot(director, page, "fund-details")
    guest.context.close()


def asset_screens(director: Director, page: Page) -> None:
    """O resumo, o livro de ofertas e a saída programada de um ativo da carteira."""
    visit(director, page, "/variable-income/PETR4")
    tall_shot(director, page, "technical-summary", card(page, "Resumo técnico"))
    tall_shot(director, page, "order-book", card(page, "Livro de ofertas"))
    order = card(page, "Nova ordem")
    page.get_by_label("Comprar ou vender").get_by_text("Vender", exact=True).click()
    kind = page.get_by_label("Tipo de ordem")
    kind.get_by_text("Alvo e proteção", exact=True).click()
    quote = page.get_by_text(re.compile(r"^Hoje R\$")).inner_text()
    found = re.search(r"([\d.]+,\d+)", quote)
    assert found, f"o preço de hoje não veio na escada: {quote!r}"
    today = float(found.group(1).replace(".", "").replace(",", "."))
    for field, factor in (("#order-target", 1.10), ("#order-protection", 0.93)):
        page.locator(field).fill(f"{today * factor:.2f}".replace(".", ","))
    director.wait(1.0)
    tall_shot(director, page, "target-stop", order)


def fixed_income_screens(director: Director, page: Page) -> None:
    """O Tesouro e um título privado com vencimento, com o valor já digitado."""
    visit(director, page, "/treasury")
    director.shot("treasury")
    title = page.get_by_role("row", name=re.compile("Tesouro Prefixado 2030"))
    title.get_by_role("button", name="Investir").click()
    dialog = page.get_by_role("dialog")
    dialog.get_by_label("Quanto investir").fill("500000")
    director.wait(1.0)
    director.shot("treasury-buy-dialog", dialog)

    visit(director, page, "/fixed-income")
    bond = page.get_by_role("row", name=re.compile(r"^CDB (?!Nubank)")).first
    bond.get_by_role("button", name="Investir").click()
    page.get_by_label("Quanto investir").fill("300000")
    director.wait(1.0)
    director.shot("fixed-income-bond")


def strategy_screens(director: Director, page: Page) -> None:
    """Do diálogo que liga o automático às ordens que a estratégia deixou."""
    visit(director, page, "/strategies")
    page.get_by_role("button", name=re.compile("^Momentum de 12 meses")).click()
    page.get_by_role("button", name="Ligar esta estratégia").click()
    dialog = page.get_by_role("alertdialog").or_(page.get_by_role("dialog"))
    director.wait(1.0)
    director.shot("strategies-confirm", dialog)
    dialog.get_by_role("button", name="Ligar").click()
    dialog.wait_for(state="hidden")
    play_until(director, page, "(out|nov|dez) 2024")
    visit(director, page, "/strategies")
    director.shot("strategies-auto")
    parameters = page.get_by_text("Parâmetros", exact=True).locator(
        "xpath=ancestor::div[@data-slot='card'][1]"
    )
    tall_shot(director, page, "strategy-parameters", parameters)
    tall_shot(director, page, "strategy-report", card(page, "O que a estratégia fez"))


def goal_screens(director: Director, page: Page) -> None:
    """A corrida à meta: a página da meta não existe na Clássica."""
    add_bots(page)
    start_match(
        page,
        {"game_type": "GOAL_RACE", "starting_cash": 100000, "goal_net_worth": 180000},
    )
    open_portfolio(director, page)
    buy_holdings(page)
    play_until(director, page, "(jun|jul|ago|set|out) 2023")
    with director.album("goal-screens"):
        visit(director, page, "/goal")
        director.shot("goal")


def government_screens(director: Director, page: Page) -> None:
    """Um mandato inteiro por dentro: a filiação, a campanha, a posse e o governo."""
    change_rules(page, GOVERNMENT_RULES | GOVERNMENT_ALBUM_RULES)
    visit(director, page, "/lobby")
    with director.album("government-screens"):
        preparation_screens(director, page)
        start_government_match(director, page, GOVERNMENT_ALBUM_RULES)
        for ticker, amount in GOVERNMENT_STOCKS.items():
            order = {"type": "market", "action": "buy", "amount": amount}
            path = f"/api/variable-income/{ticker}/orders"
            send(page.request, page, "POST", path, order)
        campaign_screens(director, page)
        mandate_screens(director, page)


def fill_party(dialog: Locator) -> None:
    dialog.get_by_label("Nome", exact=True).fill("Partido da Poupança")
    dialog.get_by_label("Sigla").fill("POUPA")
    for flag in ("Mercado livre", "Estabilidade", "Proteção ao poupador"):
        dialog.get_by_text(flag, exact=True).first.click()


def preparation_screens(director: Director, page: Page) -> None:
    """As regras com a expansão ligada e o partido preparado antes da partida."""
    dialog = page.get_by_role("dialog")
    page.get_by_role("button", name="Editar regras").click()
    dialog.get_by_role("tab", name=re.compile("^Expansões")).click()
    director.wait(1.0)
    director.shot("lobby-expansions", dialog)
    page.keyboard.press("Escape")
    dialog.wait_for(state="hidden")

    page.get_by_role("button", name="Minha preparação").click()
    dialog.get_by_text("Fundar o meu partido", exact=True).first.click()
    fill_party(dialog)
    # A escolha das bandeiras rola o diálogo: a tela sai do começo
    dialog.evaluate("el => el.querySelectorAll('*').forEach(x => { x.scrollTop = 0 })")
    director.wait(1.0)
    director.shot("preparation-party", dialog)
    # A partida começa sem partido: ele é fundado nela
    dialog.get_by_text("Sem partido").first.click()
    page.keyboard.press("Escape")
    dialog.wait_for(state="hidden")


def campaign_screens(director: Director, page: Page) -> None:
    """Da fundação do partido ao mapa da campanha."""
    dialog = page.get_by_role("dialog")
    page.get_by_role("button", name="Fundar partido").click()
    fill_party(dialog)
    dialog.get_by_role("button", name="Fundar o POUPA").click()
    dialog.wait_for(state="hidden")

    play_until(director, page, "abr 2022")
    wait_news(page)
    calendar = card(page, "Faltam para o 1º turno")
    tall_shot(director, page, "election-calendar", calendar)

    page.get_by_role("button", name="Escolher promessas").click()
    add = dialog.get_by_role("button", name=re.compile("^Adicionar promessa"))
    add.click()
    target = page.locator("#promise-target")
    target.fill("10")
    target.blur()
    add.click()
    dialog.get_by_text("Isentar um setor").last.click()
    director.wait(1.0)
    director.shot("party-promises", dialog)
    dialog.get_by_role("button", name="Anunciar promessas").click()
    dialog.wait_for(state="hidden")
    wait_toasts(page)

    play_until(director, page, "ago 2022")
    wait_news(page)
    visit(director, page, "/map")
    page.get_by_role("button", name=re.compile("^Desempenho")).click()
    director.wait(1.5)
    director.shot("map-lenses")


def mandate_screens(director: Director, page: Page) -> None:
    """A posse, uma medida a caminho do Congresso e o que o mandato mostra."""
    # A presidência muda de mãos só depois da posse do eleito
    play_until(director, page, "jan 2023")
    debug(page, f"give_presidency {demo_settings()['host']['nickname']}")
    reload_quietly(director, page)
    play_until(director, page, "mar 2023")

    visit(director, page, "/government")
    page.get_by_role("button", name="Propor").first.click()
    dialog = page.get_by_role("dialog")
    dialog.get_by_label("Imposto", exact=True).click()
    page.get_by_role("option", name="IR das empresas").click()
    dialog.get_by_role("slider", name="Nova alíquota").focus()
    for _ in range(5):
        page.keyboard.press("ArrowLeft")
    dialog.get_by_role("button", name="Enviar ao Congresso").click()
    dialog.wait_for(state="hidden")
    wait_toasts(page)

    page.get_by_role("tab", name="Congresso").click()
    director.wait(1.5)
    tall_shot(director, page, "government-congress")
    page.get_by_role("tab", name="Contas").click()
    director.wait(1.5)
    tall_shot(director, page, "government-accounts")
    tall_shot(director, page, "selic-copom", card(page, "Selic no Copom"))

    visit(director, page, "/treasury")
    tall_shot(director, page, "treasury-risk", card(page, "Termômetro do risco"))

    visit(director, page, "/statistics")
    page.get_by_role("tab", name="Retrospectivas").click()
    page.get_by_text("Retrospectiva de 2022").click()
    director.wait(1.5)
    tall_shot(director, page, "retrospectives")


def profession_screens(director: Director, page: Page) -> None:
    """Viver de renda com profissão: a escolha, o mês, o consignado e a reserva."""
    rules = change_rules(page, PROFESSION_RULES)
    path = "/api/simulation/players/me/profession"
    send(page.request, page, "PUT", path, {"profession": "PUBLIC_SERVANT"})
    visit(director, page, "/lobby")
    with director.album("profession-screens"):
        dialog = page.get_by_role("dialog")
        page.get_by_role("button", name=re.compile("Minha preparação")).click()
        dialog.get_by_role("tab", name="Profissão").wait_for()
        director.wait(1.0)
        director.shot("preparation-profession")
        page.keyboard.press("Escape")
        dialog.wait_for(state="hidden")

        send(page.request, page, "POST", "/api/simulation/create", rules)
        open_portfolio(director, page)
        for ticker, amount in PROFESSION_STOCKS.items():
            order = {"type": "market", "action": "buy", "amount": amount}
            path = f"/api/variable-income/{ticker}/orders"
            send(page.request, page, "POST", path, order)
        titles = page.request.get(urljoin(page.url, "/api/treasury")).json()["titles"]
        selic = next(t for t in titles if t["name"].startswith("Tesouro Selic"))
        path = f"/api/fixed-income/{selic['asset_uuid']}/buy"
        send(page.request, page, "POST", path, {"quantity": 30000})
        loan = {"amount": 20000, "term_months": 48}
        send(page.request, page, "POST", "/api/credit/payroll", loan)
        play_until(director, page, "(jun|jul|ago|set) 2024")

        visit(director, page, "/profession")
        wait_toasts(page)
        director.shot("profession")
        visit(director, page, "/credit")
        page.get_by_text("da sua profissão").first.click()
        loans = page.locator("[data-slot=card]").filter(has_text="Novo empréstimo")
        tall_shot(director, page, "credit-payroll", loans.last)
        visit(director, page, "/goal")
        reserve = page.locator("[data-slot=card]").filter(
            has_text="Reserva de emergência"
        )
        tall_shot(director, page, "emergency-reserve", reserve.last)


def guided_screens(director: Director, page: Page) -> None:
    """
    A partida guiada com três objetivos cumpridos. O roteiro dela corre no navegador e só
    pela tela: a API do servidor segue sem partida.
    """
    back_to_lobby(director, page)
    with director.album("guided-screens"):
        page.get_by_role("button", name=re.compile("^Tutoriais")).click()
        page.get_by_role("button", name="Jogar").first.click()
        aside = page.get_by_role("complementary", name="Objetivos da partida guiada")
        ticker, quantity = guided_order(aside)
        sidebar(page, "Renda variável").click()
        page.get_by_role("row", name=re.compile(f"^{ticker}")).click()
        page.locator("#order-size").fill(quantity)
        page.get_by_role(
            "button", name=re.compile(f"^Comprar {quantity} {ticker}")
        ).click()
        aside.get_by_text("A partida pausou aqui").wait_for()

        sidebar(page, "Renda fixa").click()
        page.get_by_role("button", name="Entendi").click()
        bond = page.get_by_role("row", name=re.compile("CDB Nubank Liquidez"))
        bond.get_by_role("button", name="Investir").click()
        page.get_by_role("button", name=re.compile(r"\+R\$ 5 mil")).click()
        page.get_by_role("button", name=re.compile(r"^Investir R\$")).click()
        aside.get_by_text("aplicados").or_(
            aside.get_by_text("Aplicou")
        ).first.wait_for()

        sidebar(page, "Carteira").click()
        # O relógio da partida guiada não mostra a data: o objetivo cumprido a pausa
        speed(page, 100).click()
        aside.get_by_text("Virou o mês").wait_for(timeout=60_000)
        director.wait(2.0)
        wait_toasts(page)
        director.shot("guided-goals")


def multiplayer_screens(director: Director, page: Page) -> None:
    """A sala vista por quem chega: antes da partida e com ela em andamento."""
    add_bots(page)
    visit(director, page, "/lobby")
    guest = second_player(page, "Davi")
    with director.album("multiplayer-screens"):
        guest.get_by_role("button", name=re.compile(r"^Como jogar")).wait_for()
        director.wait(2.0)
        director.shot("lobby-guest", guest.locator("body"))

        start_match(page, {"starting_cash": 100000})
        open_portfolio(director, page)
        buy_holdings(page)
        play_until(director, page, "(mar|abr|mai) 2024")
        newcomer = second_player(page, "Carla")
        newcomer.wait_for_url(re.compile("/join$"))
        newcomer.wait_for_load_state("networkidle")
        director.wait(2.0)
        director.shot("join-in-progress", newcomer.locator("body"))
        newcomer.context.close()
        guest.context.close()
