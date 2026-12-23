"""
O roteiro da demonstração: uma partida do lobby ao resultado, cena por cena, e depois o
que se joga fora dela.

As cenas se agrupam em blocos (`BLOCKS`). Cada bloco começa com a sala nas regras do
config e sem partida aberta, e por isso roda sozinho; dentro dele, uma cena continua a
partida da anterior.

Cada cena vira um MP4 e um GIF com o nome dela; as screenshots saem nos momentos em
que a tela mostra algo que as páginas de "Como usar" querem ilustrar. Entre as cenas, o
roteiro abre as telas que só pedem screenshot e prepara pela API as partidas seguintes.
"""

import re
from collections.abc import Callable
from dataclasses import dataclass
from urllib.parse import urljoin

from playwright.sync_api import APIRequestContext, Locator, Page, expect

from scripts.demo.director import Director
from scripts.demo.server import demo_settings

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


def to_top(page: Page) -> None:
    """Na partida quem rola é o miolo ao lado do menu, e ele mantém a posição entre telas."""
    page.evaluate(
        "for (const el of [window, document.querySelector('[data-slot=sidebar-inset]')])"
        " el?.scrollTo(0, 0)"
    )


def preload(director: Director, *targets: Locator) -> None:
    """
    Passa pelas telas fora de cena: o navegador guarda o que cada uma buscou, e no
    vídeo elas abrem já preenchidas. A rolagem volta ao topo, onde a cena começa.
    """
    for target in targets:
        director.click(target)
        director.wait(1.0)
    to_top(director.page)


def wait_news(page: Page) -> None:
    """A abertura da campanha abre no meio da tela, por cima dos alvos, e fecha sozinha."""
    page.get_by_role("dialog", name="Edição extra do jornal").wait_for(state="hidden")


def wait_toasts(page: Page) -> None:
    """Os avisos flutuantes saem sozinhos; a tela fica limpa quando o último some."""
    page.locator("[data-sonner-toast]").first.wait_for(state="detached")


def quiet_notifications(page: Page) -> None:
    """
    Deixa as manchetes só no histórico do jornal e desliga o aviso da retrospectiva do
    ano, pelos ajustes que a tela Configurações grava.
    """
    url = urljoin(page.url, "/api/settings")
    settings = page.request.get(url).json()
    news = settings["notifications"]["news"]
    settings["notifications"]["news"] = dict.fromkeys(news, "HISTORY_ONLY")
    settings["notifications"]["toasts"]["YEAR_REVIEW"] = False
    send(page.request, page, "PUT", "/api/settings", settings)


def debug(page: Page, *lines: str) -> None:
    """Prepara o estado da partida pelos comandos do console de debug."""
    for line in lines:
        send(page.request, page, "POST", "/api/debug/command", {"line": line})


def reload_quietly(director: Director, page: Page) -> None:
    """
    A página recarregada lê as preferências e começa sem os avisos do que foi preparado.
    """
    director.wait(1.0)
    page.reload()


def unlock(page: Page, *codes: str) -> None:
    """As conquistas desbloqueadas fora de cena deixam o vídeo sem o aviso delas."""
    nickname = demo_settings()["host"]["nickname"]
    debug(page, *(f"unlock_achievement {nickname} {code}" for code in codes))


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


def save_presets(page: Page) -> dict:
    """
    Grava os presets antes do primeiro login, numa sessão à parte: o host se registra,
    grava e apaga a conta, e a cena do lobby entra como quem chega pela primeira vez.
    Devolve as regras do config, de onde cada bloco parte.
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
    return base


def sign_in(page: Page) -> None:
    """Entra na sala pela API, quando a cena do lobby fica fora da gravação."""
    nickname = demo_settings()["host"]["nickname"]
    send(page.request, page, "POST", "/api/user/register", {"nickname": nickname})
    page.goto(urljoin(page.url, "/lobby"))
    page.get_by_role("button", name="Iniciar nova simulação").wait_for()
    start_match(page)


def prepare_account(page: Page) -> None:
    """
    A conquista pertence à partida em que sai, e a tela de fim lista as da partida: as
    básicas saem na partida que abre a gravação, e as cenas jogam as seguintes, onde
    fica para a cena do tempo a de render mais que o Ibovespa.
    """
    quiet_notifications(page)
    unlock(page, "first_buy", "first_fixed_income", "empty_cash", "ace_score")


def reset_room(page: Page, base: dict) -> None:
    """
    Deixa a sala como cada bloco a espera: sem partida, sem bots e nas regras `base`. O
    nome fica o que a sala sugere, porque cada partida tem o seu.
    """
    api = page.request
    if api.get(urljoin(page.url, "/api/simulation/status")).json()["active"]:
        send(api, page, "POST", "/api/simulation/stop")
    for player in api.get(urljoin(page.url, "/api/simulation/players")).json():
        if player["bot"]:
            path = f"/api/simulation/bots/{player['nickname']}"
            send(api, page, "DELETE", path)
    change_rules(page, {key: base[key] for key in base if key != "name"})


def change_rules(page: Page, changes: dict) -> dict:
    """Grava as regras da sala com as mudanças."""
    rules = room_rules(page.request, page) | changes
    send(page.request, page, "PUT", "/api/simulation/settings", rules)
    return rules


def start_match(page: Page, changes: dict | None = None) -> None:
    """Inicia uma partida com as regras da sala e as mudanças."""
    rules = change_rules(page, changes or {})
    send(page.request, page, "POST", "/api/simulation/create", rules)


def open_portfolio(director: Director, page: Page) -> None:
    """A carteira da partida recém-criada, recarregada e sem avisos."""
    director.wait(1.0)
    page.goto(urljoin(page.url, "/portfolio"))
    page.get_by_role("heading", name="Carteira").wait_for()


def start_government_match(director: Director, page: Page) -> None:
    """
    Uma partida própria, avançada fora de cena pela campanha até pouco antes do prazo
    de filiação, 3 de abril: a cena funda o partido e tem menos meses para correr.
    """
    start_match(page, GOVERNMENT_RULES)
    page.goto(urljoin(page.url, "/election"))
    speed(page, 100).click()
    # A abertura da campanha pausa a partida sozinha
    page.get_by_text("Campanha aberta").first.wait_for(timeout=120_000)
    page.get_by_text(re.compile("Pausado")).first.wait_for()
    wait_news(page)
    speed(page, 100).click()
    page.get_by_text(re.compile("fev 2022")).first.wait_for(timeout=60_000)
    page.get_by_role("button", name="Pausar simulação").click()
    # Caixa para a contribuição mensal do partido até o primeiro turno
    debug(page, f"set_cash {demo_settings()['host']['nickname']} 30000")
    unlock(page, "own_party", "doubled_capital")
    reload_quietly(director, page)
    page.get_by_role("button", name="Fundar partido").wait_for()


def lobby(director: Director, page: Page) -> None:
    """O primeiro login, a escolha de um preset e o início da partida."""
    with director.scene("lobby"):
        director.fill(
            page.get_by_label("Seu nickname"),
            demo_settings()["host"]["nickname"],
            zoom=True,
        )
        # A câmera volta à tela inteira antes de a página trocar
        director.wait(1.3)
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


def match(director: Director, page: Page) -> None:
    """Da primeira compra ao resultado, e as telas de fora da partida."""
    start_match(page)
    open_portfolio(director, page)
    preload(
        director,
        sidebar(page, "Renda variável"),
        page.get_by_role("row", name=re.compile(r"^PETR4")),
        sidebar(page, "Carteira"),
    )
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
        order = card(page, "Nova ordem")
        # O campo de dinheiro lê os dígitos como centavos
        director.fill(
            page.get_by_label("Valor", exact=True), "300000", zoom=True, frame=order
        )
        director.wait(0.8)
        director.shot("stock-order")
        director.click(
            page.get_by_role("button", name=re.compile(r"^Comprar .*PETR4")),
            zoom=True,
            frame=order,
        )
        director.wait(2.0)
        director.click(page.get_by_role("button", name="Indicadores"))
        director.click(page.get_by_role("switch", name=re.compile("Médias móveis")))
        director.wait(0.6)
        page.keyboard.press("Escape")

    preload(director, sidebar(page, "Renda fixa"), sidebar(page, "Carteira"))
    with director.scene("fixed-income"):
        director.click(sidebar(page, "Renda fixa"))
        bond = page.get_by_role("row", name=re.compile(r"^CDB")).first
        bond.wait_for()
        director.wait(1.5)
        director.shot("fixed-income")
        director.click(bond.get_by_role("button", name="Investir"))
        amount = page.get_by_label("Quanto investir")
        amount.wait_for()
        director.wait(1.0)
        ticket = card(page, "Quanto investir")
        director.fill(amount, "300000", zoom=True, frame=ticket)
        director.wait(1.5)
        director.click(
            ticket.get_by_role("button", name=re.compile(r"^Investir R\$")),
            zoom=True,
            frame=ticket,
        )
        page.get_by_text(re.compile("aplicados$")).first.wait_for()
        director.wait(2.0)

    to_top(page)
    with director.scene("time"):
        director.click(sidebar(page, "Carteira"))
        chart = card(page, "Evolução do patrimônio")
        director.reveal(chart)
        director.click(speed(page, 100), zoom=True, frame=chart)
        # A velocidade já retoma a partida. A conquista de render mais que o Ibovespa
        # sai ao completar um ano e marca a pausa, e as cenas seguintes partem do mesmo
        # mês em qualquer gravação
        page.locator("[data-sonner-toast]").filter(has_text="Macaco do dardo").wait_for(
            timeout=60_000
        )
        pause(director, page)
    wait_toasts(page)
    director.shot("portfolio")

    preload(
        director,
        sidebar(page, re.compile("^Estratégias")),
        sidebar(page, "Carteira"),
    )
    with director.scene("strategies"):
        director.click(sidebar(page, re.compile("^Estratégias")))
        momentum = page.get_by_role("button", name=re.compile("Momentum"))
        momentum.wait_for()
        director.wait(1.0)
        director.click(momentum)
        director.wait(1.5)
        # Com mais vagas que ações em alta, a parte que sobra fica em caixa e cobre a
        # alta do preço entre a ordem e a execução
        director.fill(page.get_by_label("Quantas ações", exact=True), "5", zoom=True)
        director.wait(0.8)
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
        director.reveal(card(page, "O que a estratégia fez"))
        wait_toasts(page)

    preload(
        director,
        sidebar(page, "Estatísticas"),
        page.get_by_role("tab", name="Rentabilidade"),
        page.get_by_role("tab", name="Risco"),
        page.get_by_role("tab", name="Geral"),
        sidebar(page, "Carteira"),
    )
    with director.scene("statistics"):
        director.click(sidebar(page, "Estatísticas"))
        page.get_by_role("tab", name="Geral").wait_for()
        director.wait(1.5)
        director.shot("statistics")
        director.click(page.get_by_role("tab", name="Rentabilidade"))
        director.wait(2.0)
        director.click(page.get_by_role("tab", name="Risco"))

    to_top(page)
    with director.scene("closing"):
        director.click(sidebar(page, "Configurações"))
        director.click(page.get_by_role("button", name="Encerrar partida"))
        director.click(
            page.get_by_role("alertdialog").get_by_role(
                "button", name="Encerrar partida"
            )
        )
        page.wait_for_url("**/match-result/**")
        page.get_by_text("Conquistas nesta partida").wait_for()
    director.wait(1.0)
    director.shot("match-result")

    lobby_tours(director, page)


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
    # A pausa cai no meio do ano, longe dos avisos da virada. A 100x o topo passa por um
    # mês num piscar, e a espera aceita uma faixa deles
    page.get_by_text(re.compile("(jun|jul|ago|set|out) 2023")).first.wait_for(
        timeout=60_000
    )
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


def campaign(director: Director, page: Page) -> None:
    """Uma partida com governo: a eleição, o mapa dela e a presidência."""
    government(director, page)
    election_map(director, page)
    president(director, page)


def government(director: Director, page: Page) -> None:
    """Do partido fundado ao resultado do primeiro turno."""
    start_government_match(director, page)

    with director.scene("government"):
        director.wait(0.5)
        director.click(page.get_by_role("button", name="Fundar partido"))
        dialog = page.get_by_role("dialog")
        director.fill(
            dialog.get_by_label("Nome"),
            "Partido da Poupança",
            zoom=True,
            frame=dialog,
        )
        director.fill(dialog.get_by_label("Sigla"), "POUPA", zoom=True, frame=dialog)
        for flag in ("Mercado livre", "Estabilidade", "Proteção ao poupador"):
            director.click(dialog.get_by_text(flag, exact=True).first)
        director.click(
            dialog.get_by_role("button", name=re.compile(r"^\+R\$\s2\smil")),
            zoom=True,
            frame=dialog,
        )
        director.click(
            dialog.get_by_role("button", name="Fundar o POUPA"),
            zoom=True,
            frame=dialog,
        )
        director.wait(2.0)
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
        roll = page.get_by_role("dialog")
        director.click(
            roll.get_by_role("button", name=re.compile("^Rolar")),
            zoom=True,
            frame=roll,
        )
        director.wait(2.5)
        director.click(roll.get_by_role("button", name="Fechar", exact=True))
        director.click(page.get_by_role("tab", name=re.compile("Corrida")))
        director.wait(1.0)
        director.click(speed(page, 100))
        page.get_by_role("heading", name="Resultado do 1º turno").wait_for(
            timeout=60_000
        )


def backtest(director: Director, page: Page) -> None:
    """Três estratégias no mesmo mercado, do formulário ao relatório."""
    page.goto(urljoin(page.url, "/lobby"))
    preload(director, navigation(page, re.compile("Testar estratégias")))
    page.go_back()
    page.wait_for_url("**/lobby")

    with director.scene("backtest"):
        director.wait(0.5)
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
        director.click(page.get_by_role("button", name="Rodar backtest"))
        page.wait_for_url("**/match-result/**", timeout=180_000)
        page.get_by_text("Concluído").first.wait_for()
        # O gráfico do relatório se desenha depois de a página abrir
        director.wait(1.0)


def government_entry(page: Page) -> Locator:
    """A entrada do menu: o aviso de eleição do topo também é um link "Governo"."""
    return sidebar(page, re.compile("^Governo")).first


def election_map(director: Director, page: Page) -> None:
    """Na campanha que o governo deixou, três lentes do mapa."""
    page.keyboard.press("Escape")
    election = sidebar(page, re.compile("^Eleição")).first
    preload(director, sidebar(page, "Mapa"), election)
    with director.scene("map"):
        director.click(sidebar(page, "Mapa"))
        page.get_by_role("button", name=re.compile("^Desempenho")).wait_for()
        director.wait(2.0)
        for lens in ("Desempenho", "Variação", "Onde vive cada grupo"):
            director.click(page.get_by_role("button", name=re.compile(f"^{lens}")))
            director.wait(2.5)


def president(director: Director, page: Page) -> None:
    """O presidente propõe uma medida, lê a prévia e acompanha o voto no Congresso."""
    debug(page, f"give_presidency {demo_settings()['host']['nickname']}")
    reload_quietly(director, page)
    preload(director, government_entry(page), sidebar(page, "Carteira"))
    with director.scene("president"):
        director.click(government_entry(page))
        director.wait(1.0)
        director.click(page.get_by_role("button", name="Propor").first)
        dialog = page.get_by_role("dialog")
        rate = dialog.get_by_role("slider", name="Nova alíquota")
        director.wait(1.0)
        # Cortar o IR das empresas agrada a duas das três bancadas do computador
        director.click(dialog.get_by_label("Imposto", exact=True))
        director.wait(1.0)
        director.click(page.get_by_role("option", name="IR das empresas"))
        director.wait(1.0)
        director.click(rate)
        for _ in range(5):
            page.keyboard.press("ArrowLeft")
            director.wait(0.15)
        send_button = dialog.get_by_role("button", name="Enviar ao Congresso")
        expect(send_button).to_be_enabled()
        director.wait(1.0)
        director.reveal(dialog.get_by_text(re.compile("^Passa com 51 votos")))
        director.wait(2.5)
        director.click(send_button, zoom=True, frame=dialog)
        dialog.wait_for(state="hidden")
        director.wait(1.5)
        director.click(page.get_by_role("tab", name="Congresso"))
        director.wait(1.5)
        director.click(page.get_by_role("button", name="Ver a votação").first)
        director.wait(4.0)


def back_to_lobby(director: Director, page: Page) -> None:
    page.goto(urljoin(page.url, "/lobby"))
    page.get_by_role("button", name="Iniciar nova simulação").wait_for()
    director.wait(1.0)


def bots(director: Director, page: Page) -> None:
    """Quatro bots de uma vez na sala."""
    back_to_lobby(director, page)
    with director.scene("bots"):
        director.click(page.get_by_role("button", name="Adicionar bot").first)
        dialog = page.get_by_role("dialog")
        director.wait(1.0)
        director.click(dialog.get_by_role("tab", name="Em lote"))
        director.click(dialog.get_by_text("Sortear para cada bot", exact=True))
        director.fill(dialog.get_by_label("Quantidade"), "4", zoom=True, frame=dialog)
        director.wait(0.8)
        director.click(dialog.get_by_role("button", name="Adicionar 4 bots"))
        dialog.wait_for(state="hidden")
        wait_toasts(page)
        director.wait(1.5)


def future_data(director: Director, page: Page) -> None:
    """A prévia do futuro inventado responde ao controle; nada é gravado."""
    back_to_lobby(director, page)
    tool = page.get_by_role("button", name=re.compile(r"^Central de dados"))
    director.click(tool)
    page.get_by_role("button", name=re.compile("^Gerar (dados|outro) ")).wait_for()
    director.wait(1.0)
    page.go_back()
    page.wait_for_url("**/lobby")
    with director.scene("future-data"):
        director.click(tool)
        page.wait_for_url("**/import-assets")
        director.click(
            page.get_by_role("button", name=re.compile("^Gerar (dados|outro) "))
        )
        dialog = page.get_by_role("dialog", name="Gerar dados futuros")
        slider = dialog.get_by_role("slider", name="Temperatura")
        slider.wait_for()
        director.wait(2.5)
        # O clique cai no meio da régua, em 1,5; daí as setas levam ao "2 ≈ 2008"
        director.click(slider)
        for _ in range(5):
            page.keyboard.press("ArrowRight")
            director.wait(0.15)
        director.wait(3.5)
    page.keyboard.press("Escape")


def correlation(director: Director, page: Page) -> None:
    """Um papel de cada setor, um par fixado e o painel lateral dele."""
    back_to_lobby(director, page)
    with director.scene("correlation"):
        director.click(
            page.get_by_role("button", name=re.compile(r"^Correlação entre ativos"))
        )
        page.wait_for_url("**/correlation")
        director.wait(1.0)
        director.click(page.get_by_role("button", name="Um de cada setor").first)
        cells = page.get_by_role("button", name=re.compile(" \u00d7 "))
        cells.first.wait_for()
        director.wait(2.0)
        director.click(page.get_by_role("button", name="PETR4 \u00d7 BBAS3"))
        director.wait(3.5)


def treasury(director: Director, page: Page) -> None:
    """Título do Tesouro: a taxa travada e quanto volta no vencimento."""
    start_match(page)
    open_portfolio(director, page)
    preload(director, sidebar(page, "Tesouro"), sidebar(page, "Carteira"))
    with director.scene("treasury"):
        director.click(sidebar(page, "Tesouro"))
        title = page.get_by_role("row", name=re.compile(r"^Tesouro Prefixado")).first
        title.wait_for()
        director.wait(1.0)
        director.click(title.get_by_role("button", name="Investir"))
        amount = page.get_by_label("Quanto investir")
        amount.wait_for()
        dialog = page.get_by_role("dialog")
        director.wait(0.8)
        director.fill(amount, "300000", zoom=True, frame=dialog)
        director.wait(2.5)
        director.click(
            dialog.get_by_role("button", name=re.compile(r"^Investir R\$")),
            zoom=True,
            frame=dialog,
        )
        dialog.wait_for(state="hidden")
        director.wait(1.0)
        director.reveal(card(page, "Seus títulos do Tesouro"))
        wait_toasts(page)
        director.wait(1.0)


def credit(director: Director, page: Page) -> None:
    """Do simulador do empréstimo ao contrato assinado."""
    start_match(page)
    open_portfolio(director, page)
    preload(director, sidebar(page, "Crédito"), sidebar(page, "Carteira"))
    with director.scene("credit"):
        director.click(sidebar(page, "Crédito"))
        offer = card(page, "Novo empréstimo")
        offer.wait_for()
        director.fill(page.locator("#loan-amount"), "500000", zoom=True, frame=offer)
        director.wait(2.0)
        director.click(page.get_by_role("button", name="Revisar e assinar"))
        dialog = page.get_by_role("dialog")
        dialog.wait_for()
        director.wait(2.0)
        director.click(
            dialog.get_by_role("button", name="Assinar contrato"),
            zoom=True,
            frame=dialog,
        )
        dialog.wait_for(state="hidden")
        wait_toasts(page)
        director.wait(2.0)


def target_stop(director: Director, page: Page) -> None:
    """Saída programada de PETR4: o ganho no alvo e a perda na proteção."""
    start_match(page)
    open_portfolio(director, page)
    director.click(sidebar(page, "Renda variável"))
    director.click(page.get_by_role("row", name=re.compile(r"^PETR4")))
    page.locator("#order-size").fill("100")
    director.click(page.get_by_role("button", name=re.compile(r"^Comprar 100 PETR4")))
    expect(page.locator("#order-size")).to_have_value("")
    wait_toasts(page)
    to_top(page)
    with director.scene("target-stop"):
        side = page.get_by_label("Comprar ou vender")
        director.click(side.get_by_text("Vender", exact=True))
        kind = page.get_by_label("Tipo de ordem")
        director.click(kind.get_by_text("Alvo e proteção", exact=True))
        quote = page.get_by_text(re.compile(r"^Hoje R\$")).inner_text()
        match = re.search(r"([\d.]+,\d+)", quote)
        assert match, f"o preço de hoje não veio na escada: {quote!r}"
        today = float(match.group(1).replace(".", "").replace(",", "."))
        order = card(page, "Nova ordem")
        for field, factor in (("#order-target", 1.10), ("#order-protection", 0.93)):
            price = f"{today * factor:.2f}".replace(".", ",")
            director.fill(page.locator(field), price, zoom=True, frame=order)
        director.wait(1.0)
        director.reveal(page.get_by_text("Se o alvo executar"))
        director.wait(2.0)
        director.click(
            page.get_by_role(
                "button", name=re.compile(r"^Programar saída de 100 PETR4")
            )
        )
        director.reveal(page.get_by_role("button", name="Cancelar par"))
        # O cursor sai do botão desligado, que abre dica quando apontado
        director.hover(page.get_by_text("Livro de ofertas").first)
        wait_toasts(page)
        director.wait(1.0)


def fund(director: Director, page: Page) -> None:
    """A gestora fundada, com nome, sigla e taxas, e listada na sala."""
    start_match(page, {"funds_enabled": True})
    open_portfolio(director, page)
    preload(director, sidebar(page, "Gestoras"), sidebar(page, "Carteira"))
    with director.scene("fund"):
        director.click(sidebar(page, "Gestoras"))
        director.click(
            page.get_by_role("button", name="Fundar minha gestora")
            .or_(page.get_by_role("link", name="Fundar minha gestora"))
            .first
        )
        director.fill(page.get_by_label("Nome da gestora"), "Aurora Gestão")
        director.fill(page.locator("#found-letters"), "AURO")
        page.get_by_text("AURO11 está livre").wait_for()
        director.fill(page.locator("#found-cash"), "500000", zoom=True)
        fee = page.get_by_role("slider", name=re.compile("administração", re.I))
        director.click(fee)
        page.keyboard.press("ArrowRight")
        director.wait(0.8)
        director.click(
            page.get_by_role("button", name="Fundar a Aurora Gestão"),
            zoom=True,
            frame=card(page, "Como a Aurora Gestão nasce"),
        )
        page.wait_for_url(re.compile(r"/funds/\d+"))
        director.wait(2.5)
        director.click(sidebar(page, "Gestoras"))
        wait_toasts(page)
        director.wait(2.0)


def profession(director: Director, page: Page) -> None:
    """O Locador compra um imóvel da oferta do mês."""
    rules = change_rules(
        page,
        {
            "game_type": "FINANCIAL_INDEPENDENCE",
            "salary_mode": "PROFESSIONS",
            "monthly_salary": "5000",
        },
    )
    path = "/api/simulation/players/me/profession"
    send(page.request, page, "PUT", path, {"profession": "LANDLORD"})
    send(page.request, page, "POST", "/api/simulation/create", rules)
    debug(page, f"set_cash {demo_settings()['host']['nickname']} 600000")
    open_portfolio(director, page)
    preload(director, sidebar(page, "Profissão"), sidebar(page, "Renda variável"))
    with director.scene("profession"):
        director.click(sidebar(page, "Profissão"))
        director.wait(2.0)
        offer = page.get_by_text("Pequeno · kitnet", exact=True).locator("..")
        director.reveal(offer)
        director.wait(2.0)
        director.click(
            offer.get_by_role("button", name="Comprar"), zoom=True, frame=offer
        )
        offer.get_by_text("Comprado este mês").wait_for()
        director.wait(1.0)
        director.reveal(page.get_by_text("Seus imóveis").first)
        wait_toasts(page)
        director.wait(2.0)


def guided(director: Director, page: Page) -> None:
    """A partida guiada começa e o primeiro objetivo se cumpre."""
    back_to_lobby(director, page)
    with director.scene("guided"):
        director.click(page.get_by_role("button", name=re.compile("^Tutoriais")))
        director.wait(1.0)
        director.click(page.get_by_role("button", name="Jogar").first)
        aside = page.get_by_role("complementary", name="Objetivos da partida guiada")
        aside.wait_for()
        director.wait(3.0)
        hint = aside.get_by_text(re.compile("abra a .* e compre")).inner_text()
        match = re.search(r"abra a (\w+) e compre (\d+)", hint)
        assert match, f"o objetivo não diz a ação e a quantidade: {hint!r}"
        ticker, quantity = match.groups()
        director.click(sidebar(page, "Renda variável"))
        director.click(page.get_by_role("row", name=re.compile(f"^{ticker}")))
        order = card(page, "Nova ordem")
        director.fill(page.locator("#order-size"), quantity, zoom=True, frame=order)
        buy = page.get_by_role(
            "button", name=re.compile(f"^Comprar {quantity} {ticker}")
        )
        # A prévia da ordem muda a altura da boleta: o clique espera ela assentar
        expect(buy).to_be_enabled()
        director.wait(1.5)
        director.click(buy)
        aside.get_by_text("A partida pausou aqui").wait_for()
        director.wait(2.5)


@dataclass(frozen=True)
class Block:
    """Cenas que se gravam juntas, na ordem em que `play` passa por elas."""

    scenes: tuple[str, ...]
    play: Callable[[Director, Page], None]


# Na ordem em que o roteiro grava, depois da cena do lobby
BLOCKS = (
    Block(
        ("stocks", "fixed-income", "time", "strategies", "statistics", "closing"),
        match,
    ),
    Block(("government", "map", "president"), campaign),
    Block(("backtest",), backtest),
    Block(("bots",), bots),
    Block(("future-data",), future_data),
    Block(("correlation",), correlation),
    Block(("treasury",), treasury),
    Block(("credit",), credit),
    Block(("target-stop",), target_stop),
    Block(("fund",), fund),
    Block(("profession",), profession),
    Block(("guided",), guided),
)
SCENES = ("lobby", *(scene for block in BLOCKS for scene in block.scenes))


def run(director: Director, page: Page) -> None:
    """Grava os blocos que têm alguma das cenas pedidas."""
    base = save_presets(page)
    if director.keeps("lobby"):
        lobby(director, page)
    else:
        sign_in(page)
    prepare_account(page)
    for block in BLOCKS:
        if any(map(director.keeps, block.scenes)):
            reset_room(page, base)
            director.play(block.scenes, lambda play=block.play: play(director, page))
