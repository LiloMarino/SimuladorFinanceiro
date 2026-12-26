"""
Os passos que o roteiro das cenas e o dos álbuns repetem: o navegador preparado, a sala
e a partida pela API, e os atalhos da tela.
"""

import json
import re
from urllib.parse import urljoin

from playwright.sync_api import (
    APIRequestContext,
    Browser,
    BrowserContext,
    Locator,
    Page,
    Route,
)

from backend.core.version import get_version
from scripts.demo.director import DEVICE_SCALE, VIEWPORT, Director
from scripts.demo.server import DEMO_DIR, demo_settings

# O aviso "Tópico sobre esta tela" cobriria a cena
TUTORIAL_OFF = 'localStorage.setItem("tutorial", JSON.stringify({ style: "off" }));'
# A faixa de novidades do lobby cobriria a cena: a versão instalada entra como vista
NEWS_SEEN = f'localStorage.setItem("news-seen-version", "{get_version()}");'
# O link de convite mostra o IP da máquina que grava; nas imagens vai um da rede local
INVITE_URL = "http://192.168.0.10:8000"
# As telas publicadas mostram pastas de exemplo no lugar das do computador que grava
APP_FOLDERS = {"config": r"C:\FinSim", "logs": r"C:\FinSim\logs"}


def mask_invite(route: Route) -> None:
    response = route.fetch()
    status = response.json()
    if status.get("lan_url"):
        status["lan_url"] = INVITE_URL
    route.fulfill(response=response, body=json.dumps(status))


def mask_debug(route: Route) -> None:
    """O debug serve aos comandos do roteiro; a tela grava como sem ele."""
    if route.request.method != "GET":
        route.fallback()
        return
    response = route.fetch()
    settings = response.json()
    settings["debug"] = False
    route.fulfill(response=response, body=json.dumps(settings))


def mask_folders(route: Route) -> None:
    route.fulfill(json=APP_FOLDERS)


def open_context(browser: Browser) -> BrowserContext:
    """O navegador de um jogador, com o idioma, o tamanho, o cursor e as máscaras da gravação."""
    context = browser.new_context(
        viewport={"width": int(VIEWPORT.width), "height": int(VIEWPORT.height)},
        device_scale_factor=DEVICE_SCALE,
        locale="pt-BR",
        color_scheme="light",
    )
    context.add_init_script(path=DEMO_DIR / "cursor.js")
    context.add_init_script(TUTORIAL_OFF)
    context.add_init_script(NEWS_SEEN)
    context.route("**/api/tunnel/status", mask_invite)
    context.route("**/api/settings/folders", mask_folders)
    context.route("**/api/settings", mask_debug)
    return context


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


def second_player(page: Page, nickname: str) -> Page:
    """
    Outra pessoa na sala, num contexto próprio e com o mesmo preparo do da anfitriã.
    O apelido é único na gravação inteira, e quem chama fecha o contexto no fim do álbum.
    """
    browser = page.context.browser
    assert browser
    guest = open_context(browser).new_page()
    guest.goto(urljoin(page.url, "/login"))
    guest.wait_for_load_state("networkidle")
    send(guest.request, guest, "POST", "/api/user/register", {"nickname": nickname})
    guest.goto(urljoin(page.url, "/lobby"))
    quiet_notifications(guest)
    return guest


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


def close_edition(page: Page) -> None:
    """
    A edição extra do resultado abre sozinha enquanto a partida está pausada por ele,
    inclusive depois de recarregar a página.
    """
    dialog = page.get_by_role("dialog").filter(has_text="EDIÇÃO EXTRA")
    dialog.wait_for()
    page.keyboard.press("Escape")
    dialog.wait_for(state="hidden")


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
    account: int | None = None,
) -> None:
    """Chama a API como o jogador ou, com `account`, pela conta da gestora dele."""
    headers = None if account is None else {"X-Account": str(account)}
    response = api.fetch(
        urljoin(page.url, path), method=method, data=data, headers=headers
    )
    if not response.ok:
        raise RuntimeError(f"{method} {path}: HTTP {response.status} {response.text()}")


def room_rules(api: APIRequestContext, page: Page) -> dict:
    return api.get(urljoin(page.url, "/api/simulation/settings")).json()["simulation"]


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


def start_government_match(
    director: Director, page: Page, changes: dict | None = None
) -> None:
    """
    Uma partida própria, avançada fora de cena pela campanha até pouco antes do prazo
    de filiação, 3 de abril: a cena funda o partido e tem menos meses para correr.
    """
    start_match(page, GOVERNMENT_RULES | (changes or {}))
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


def government_entry(page: Page) -> Locator:
    """A entrada do menu: o aviso de eleição do topo também é um link "Governo"."""
    return sidebar(page, re.compile("^Governo")).first


def guided_order(aside: Locator) -> tuple[str, str]:
    """O ativo e a quantidade que o primeiro objetivo da partida guiada manda comprar."""
    hint = aside.get_by_text(re.compile("abra a .* e compre")).inner_text()
    match = re.search(r"abra a (\w+) e compre (\d+)", hint)
    assert match, f"o objetivo não diz a ação e a quantidade: {hint!r}"
    return match[1], match[2]


def back_to_lobby(director: Director, page: Page) -> None:
    page.goto(urljoin(page.url, "/lobby"))
    page.get_by_role("button", name="Iniciar nova simulação").wait_for()
    director.wait(1.0)
