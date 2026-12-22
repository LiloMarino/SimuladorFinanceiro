"""
O roteiro da demonstração: uma partida do lobby ao resultado, cena por cena, e depois o
que se joga fora dela.

Cada cena vira um MP4 e um GIF com o nome dela; as screenshots saem nos momentos em
que a tela mostra algo que as páginas de "Como usar" querem ilustrar. Entre as cenas, o
roteiro abre as telas que só pedem screenshot e prepara pela API as partidas seguintes.
"""

import re
from urllib.parse import urljoin

from playwright.sync_api import APIRequestContext, Locator, Page

from scripts.demo.director import Director
from scripts.demo.server import demo_settings

# Na ordem em que o roteiro grava
SCENES = (
    "lobby",
    "stocks",
    "fixed-income",
    "time",
    "strategies",
    "statistics",
    "closing",
    "government",
    "backtest",
)

# Os presets que o lobby oferece, como diferença das regras do config.toml. O último
# gravado fica aplicado, e a cena escolhe o primeiro, o que joga as regras do config
PRESETS = {
    "Três anos com R$ 10 mil": {},
    "Cinco anos com aportes": {
        "start_date": "2021-01-04",
        "monthly_contribution": "500",
    },
}

# A expansão pede cinco anos de partida, e a eleição cai dentro das cotações
GOVERNMENT_RULES = {
    "government_enabled": True,
    "start_date": "2021-01-05",
    "end_date": "2026-01-05",
    "first_election": "2022-10-02",
}


def sidebar(page: Page, name: str | re.Pattern[str]):
    return page.get_by_role("link", name=name, exact=True)


def navigation(page: Page, name: str | re.Pattern[str]):
    """Os atalhos do app aparecem como botão ou como link, conforme o componente."""
    return page.get_by_role("link", name=name).or_(
        page.get_by_role("button", name=name)
    )


def speed(page: Page, factor: int):
    """O botão do topo que retoma a partida na velocidade pedida."""
    return page.get_by_role("button", name=f"Velocidade {factor}×")  # noqa: RUF001


def pause(director: Director, page: Page) -> None:
    director.click(page.get_by_role("button", name="Pausar simulação"))


def reveal(director: Director, target: Locator) -> None:
    """Rola a página até o cartão, num movimento que o vídeo acompanha."""
    target.evaluate(
        "el => el.scrollIntoView({ behavior: 'smooth', block: 'center' })",
    )
    director.wait(1.0)


def wait_news(page: Page) -> None:
    """A abertura da campanha abre no meio da tela, por cima dos alvos, e fecha sozinha."""
    page.get_by_role("dialog", name="Edição extra do jornal").wait_for(state="hidden")


def wait_toasts(page: Page) -> None:
    """Os avisos flutuantes saem sozinhos; a tela fica limpa quando o último some."""
    page.locator("[data-sonner-toast]").first.wait_for(state="detached")


def keep_news_in_history(page: Page) -> None:
    """
    Deixa as manchetes só no histórico do jornal, pelo ajuste que a tela Configurações
    grava; a página recarrega para ler a preferência.
    """
    url = urljoin(page.url, "/api/settings")
    settings = page.request.get(url).json()
    news = settings["notifications"]["news"]
    settings["notifications"]["news"] = dict.fromkeys(news, "HISTORY_ONLY")
    send(page.request, page, "PUT", "/api/settings", settings)
    page.reload()
    page.get_by_role("heading", name="Carteira").wait_for()


def card(page: Page, title: str):
    return page.locator('[data-slot="card"]').filter(has_text=title).first


def send(
    api: APIRequestContext,
    page: Page,
    method: str,
    path: str,
    data: dict | None = None,
) -> None:
    response = api.fetch(urljoin(page.url, path), method=method, data=data)
    if not response.ok:
        raise RuntimeError(f"{method} {path}: HTTP {response.status} {response.text()}")


def room_rules(api: APIRequestContext, page: Page) -> dict:
    return api.get(urljoin(page.url, "/api/simulation/settings")).json()["simulation"]


def save_presets(page: Page) -> None:
    """
    Grava os presets antes do primeiro login, numa sessão à parte: o host se registra,
    grava e apaga a conta, e a cena do lobby entra como quem chega pela primeira vez.
    """
    browser = page.context.browser
    assert browser is not None
    context = browser.new_context()
    api = context.request
    send(api, page, "POST", "/api/session/init")
    nickname = demo_settings()["host"]["nickname"]
    send(api, page, "POST", "/api/user/register", {"nickname": nickname})
    base = room_rules(api, page)
    for name, changes in PRESETS.items():
        rules = base | changes
        send(api, page, "PUT", "/api/simulation/settings", rules)
        send(api, page, "POST", "/api/presets", {"name": name, "rules": rules})
    send(api, page, "DELETE", "/api/user")
    context.close()


def stop_match(page: Page, changes: dict) -> dict:
    """Encerra a partida aberta e grava as regras da sala com as mudanças."""
    status = page.request.get(urljoin(page.url, "/api/simulation/status")).json()
    if status["active"]:
        send(page.request, page, "POST", "/api/simulation/stop")
    rules = room_rules(page.request, page) | changes
    send(page.request, page, "PUT", "/api/simulation/settings", rules)
    return rules


def start_government_match(page: Page) -> None:
    """
    Uma partida própria, avançada fora de cena pela campanha até pouco antes do prazo
    de filiação, 3 de abril: a cena funda o partido e tem menos meses para correr.
    """
    rules = stop_match(page, GOVERNMENT_RULES | {"game_type": "CLASSIC"})
    send(page.request, page, "POST", "/api/simulation/create", rules)
    page.goto(urljoin(page.url, "/election"))
    speed(page, 100).click()
    # A abertura da campanha pausa a partida sozinha
    page.get_by_text("Campanha aberta").first.wait_for(timeout=120_000)
    page.get_by_text(re.compile("Pausado")).first.wait_for()
    wait_news(page)
    speed(page, 100).click()
    page.get_by_text(re.compile("fev 2022")).first.wait_for(timeout=60_000)
    page.get_by_role("button", name="Pausar simulação").click()


def run(director: Director, page: Page) -> None:
    save_presets(page)

    with director.scene("lobby"):
        director.fill(
            page.get_by_label("Seu nickname"), demo_settings()["host"]["nickname"]
        )
        director.click(page.get_by_role("button", name="Entrar"))
        page.wait_for_url("**/lobby")
        director.wait(1.5)
        first, last = PRESETS
        director.click(page.get_by_role("button", name="Editar regras"))
        director.wait(1.5)
        director.click(page.get_by_role("button", name=last))
        director.click(page.get_by_role("menuitem", name=first))
        # A linha do tempo passa a mostrar o período do preset
        director.wait(3.0)
        # O aviso do preset cobre o rodapé da gaveta; o X do topo fica livre
        director.click(page.get_by_role("button", name="Close", exact=True))
        director.wait(1.5)
        director.shot("lobby")
        director.click(page.get_by_role("button", name="Iniciar nova simulação"))
        page.get_by_role("heading", name="Carteira").wait_for()
        director.wait(1.0)

    keep_news_in_history(page)

    with director.scene("stocks"):
        director.click(sidebar(page, "Renda variável"))
        page.get_by_role("row", name=re.compile(r"^PETR4")).wait_for()
        director.wait(1.0)
        director.shot("stocks")
        director.click(page.get_by_role("row", name=re.compile(r"^PETR4")))
        by = page.get_by_role("group", name="Medir a ordem por")
        by.wait_for()
        director.wait(1.0)
        director.click(by.get_by_role("button", name="Valor"))
        # O campo de dinheiro lê os dígitos como centavos
        director.fill(page.get_by_label("Valor", exact=True), "300000")
        director.wait(0.8)
        director.shot("stock-order")
        director.click(page.get_by_role("button", name=re.compile(r"^Comprar .*PETR4")))
        director.wait(1.5)
        director.click(page.get_by_role("button", name="Indicadores"))
        director.click(page.get_by_role("switch", name=re.compile("Médias móveis")))
        director.wait(0.6)
        page.keyboard.press("Escape")
        director.wait(2.5)

    with director.scene("fixed-income"):
        director.click(sidebar(page, "Renda fixa"))
        page.get_by_role("row", name=re.compile(r"^CDB")).first.wait_for()
        director.wait(1.5)
        director.shot("fixed-income")
        director.click(sidebar(page, "Tesouro"))
        title = page.get_by_role("row", name=re.compile(r"^Tesouro Selic"))
        title.wait_for()
        director.wait(1.0)
        director.click(title.get_by_role("button", name="Investir"))
        page.get_by_label("Quanto investir").wait_for()
        director.wait(1.0)
        director.fill(page.get_by_label("Quanto investir"), "300000")
        director.wait(1.5)
        director.click(page.get_by_role("button", name=re.compile(r"^Investir R\$")))
        director.wait(1.5)
        reveal(director, card(page, "Seus títulos do Tesouro"))
        director.wait(2.0)

    with director.scene("time"):
        director.click(sidebar(page, "Carteira"))
        reveal(director, card(page, "Evolução do patrimônio"))
        director.click(speed(page, 100))
        # A velocidade já retoma a partida. A data marca a pausa, e as cenas seguintes
        # partem do mesmo mês em qualquer gravação
        page.get_by_text(re.compile("nov 2023")).first.wait_for(timeout=60_000)
        pause(director, page)
        director.wait(1.5)
    wait_toasts(page)
    director.shot("portfolio")

    with director.scene("strategies"):
        director.click(sidebar(page, re.compile("^Estratégias")))
        momentum = page.get_by_role("button", name=re.compile("Momentum"))
        momentum.wait_for()
        director.wait(1.0)
        director.click(momentum)
        director.wait(1.5)
        director.click(page.get_by_role("button", name="Ligar esta estratégia"))
        director.wait(1.0)
        director.click(
            page.get_by_role("alertdialog")
            .or_(page.get_by_role("dialog"))
            .get_by_role("button", name="Ligar", exact=True)
        )
        director.wait(1.0)
        director.click(speed(page, 10))
        # A estratégia revê a carteira na virada do mês
        page.get_by_role("row", name=re.compile("Executada")).first.wait_for(
            timeout=60_000
        )
        director.wait(1.0)
        pause(director, page)
        reveal(director, card(page, "O que a estratégia fez"))
        director.wait(2.0)
    wait_toasts(page)

    with director.scene("statistics"):
        director.click(sidebar(page, "Estatísticas"))
        page.get_by_role("tab", name="Geral").wait_for()
        director.wait(1.5)
        director.shot("statistics")
        director.click(page.get_by_role("tab", name="Rentabilidade"))
        director.wait(2.0)
        director.click(page.get_by_role("tab", name="Risco"))
        director.wait(2.0)

    with director.scene("closing"):
        director.click(sidebar(page, "Configurações"))
        director.click(page.get_by_role("button", name="Encerrar partida"))
        director.click(
            page.get_by_role("alertdialog").get_by_role(
                "button", name="Encerrar partida"
            )
        )
        page.wait_for_url("**/match-result/**")
        director.wait(2.5)
        director.shot("match-result")

    lobby_tours(director, page)
    government(director, page)
    backtest(director, page)


def lobby_tours(director: Director, page: Page) -> None:
    """Do resultado de volta ao lobby: as ferramentas de fora da partida e a corrida à meta."""
    director.click(navigation(page, "Voltar ao lobby"))
    page.wait_for_url("**/lobby")
    director.wait(1.0)
    director.shot("invite", page.locator("header").filter(has_text="Convide pelo link"))

    director.click(page.get_by_role("button", name=re.compile(r"^Central de dados")))
    page.wait_for_url("**/import-assets")
    director.wait(2.0)
    # A rota nova herda a rolagem do lobby; a imagem começa no topo, com as abas
    page.evaluate("window.scrollTo(0, 0)")
    director.shot("import-assets")
    page.go_back()

    director.click(
        page.get_by_role("button", name=re.compile(r"^Correlação entre ativos"))
    )
    page.wait_for_url("**/correlation")
    director.wait(1.0)
    director.click(page.get_by_role("button", name="Um de cada setor").first)
    director.wait(3.0)
    director.shot("correlation")
    page.go_back()

    director.click(navigation(page, re.compile(r"^Conquistas")))
    page.wait_for_url("**/achievements")
    director.wait(2.0)
    director.shot("achievements")
    page.go_back()

    # A corrida à meta é uma segunda partida: a página de meta não existe na Clássica
    director.click(page.get_by_role("button", name="Editar regras"))
    director.click(page.get_by_role("radio", name=re.compile(r"^Corrida à meta")))
    director.wait(2.5)
    director.click(page.get_by_role("button", name="Fechar", exact=True).last)
    director.click(page.get_by_role("button", name="Iniciar nova simulação"))
    page.get_by_role("heading", name="Carteira").wait_for()
    director.click(sidebar(page, "Meta"))
    director.click(speed(page, 100))
    # A pausa cai no meio do ano, longe dos avisos da virada
    page.get_by_text(re.compile("jun 2023")).first.wait_for(timeout=60_000)
    pause(director, page)
    director.wait(1.0)
    director.shot("goal")

    # O diálogo de aplicação, com a carteira cheia da partida recém-criada
    director.click(sidebar(page, "Renda fixa"))
    bond = page.get_by_role("row", name=re.compile(r"^CDB")).first
    director.click(bond.get_by_role("button", name="Investir"))
    director.fill(page.get_by_label("Quanto investir"), "300000")
    director.wait(1.0)
    director.shot("fixed-income-bond")


def government(director: Director, page: Page) -> None:
    """Do partido fundado ao resultado do primeiro turno."""
    start_government_match(page)

    with director.scene("government"):
        director.wait(0.5)
        director.click(page.get_by_role("button", name="Fundar partido"))
        dialog = page.get_by_role("dialog")
        director.fill(dialog.get_by_label("Nome"), "Partido da Poupança")
        director.fill(dialog.get_by_label("Sigla"), "POUPA")
        for flag in ("Mercado livre", "Estabilidade", "Proteção ao poupador"):
            director.click(dialog.get_by_text(flag, exact=True).first)
        director.click(dialog.get_by_role("button", name=re.compile(r"^\+R\$\s2\smil")))
        director.click(dialog.get_by_role("button", name="Fundar o POUPA"))
        director.wait(1.0)
        # A verba do partido se junta no dia 1º de cada mês
        director.click(speed(page, 100))
        page.get_by_text(re.compile("mar 2022")).first.wait_for(timeout=60_000)
        pause(director, page)
        # As pendências do partido entram acima das abas e as empurram para baixo
        page.get_by_text("Para decidir agora").wait_for()
        director.wait(0.5)
        director.click(page.get_by_role("tab", name=re.compile("Campanha do POUPA")))
        director.wait(0.5)
        director.click(page.get_by_role("button", name=re.compile("^Rolar o dado")))
        director.wait(0.5)
        director.click(
            page.get_by_role("dialog").get_by_role("button", name=re.compile("^Rolar"))
        )
        director.wait(2.5)
        director.click(
            page.get_by_role("dialog").get_by_role("button", name="Fechar", exact=True)
        )
        director.click(page.get_by_role("tab", name=re.compile("Corrida")))
        director.wait(1.0)
        director.click(speed(page, 100))
        page.get_by_role("heading", name="Resultado do 1º turno").wait_for(
            timeout=60_000
        )
        director.wait(3.0)


def backtest(director: Director, page: Page) -> None:
    """Três estratégias no mesmo mercado, do formulário ao relatório."""
    config = demo_settings()["simulation"]
    stop_match(
        page,
        {
            "government_enabled": False,
            "first_election": None,
            "start_date": config["start_date"],
            "end_date": config["end_date"],
        },
    )
    page.goto(urljoin(page.url, "/lobby"))

    with director.scene("backtest"):
        director.wait(1.0)
        director.click(navigation(page, re.compile("Testar estratégias")))
        page.wait_for_url("**/backtest/new")
        director.wait(1.5)
        add = page.get_by_role("button", name="Adicionar estratégia")
        # A primeira já nasce como Comprar e segurar
        director.click(add)
        director.wait(1.0)
        for strategy in ("Momentum", "Cruzamento"):
            director.click(add)
            director.click(page.get_by_label("Estratégia", exact=True))
            director.click(page.get_by_role("option", name=re.compile(f"^{strategy}")))
            director.wait(0.8)
        # A corrida abre noutra página, e o plano aberto a mostra inteira
        director.click(page.get_by_role("button", name="Rodar backtest"), zoom=False)
        page.wait_for_url("**/match-result/**", timeout=180_000)
        page.get_by_text("Concluído").first.wait_for()
        director.wait(4.0)
