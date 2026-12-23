"""
Grava a demonstração do app: screenshots e um GIF por cena, em `docs/static/demo/`.

Uso:
    pnpm demo                    # builda o front, grava e exporta
    pnpm demo --skip-build       # usa o front já buildado em backend/static
    pnpm demo --scene guided     # regrava uma cena só; o resto de docs/static/demo fica
    pnpm demo --scene fund --scene guided    # regrava as cenas pedidas
    pnpm demo publish            # publica docs/static/demo no branch `demo`
    pnpm demo pull               # baixa o branch `demo` para docs/static/demo, se a pasta estiver vazia
    pnpm demo fetch-data         # baixa de novo as cotações fixas (muda as imagens)

`--scene` vai direto ao bloco da cena (`BLOCKS`, em `script.py`): a que continua a partida
de outra joga também as anteriores do bloco, sem exportá-las.

Pede o ffmpeg no PATH, `POSTGRES_DEMO_DATABASE_URL` no .env e, uma vez,
`uv run playwright install chromium`.

As imagens moram no branch `demo`, que guarda só a última publicação: o `main` não
acumula binários a cada regravação. O build dos docs as busca de lá (`pull`).
"""

import argparse
import json
import os
import shutil
import subprocess
import time
from collections.abc import Collection
from concurrent.futures import ThreadPoolExecutor

from playwright.sync_api import APIRequestContext, Playwright, Route, sync_playwright

from backend.core.enum import IndicatorSeries
from backend.core.utils import PROJECT_ROOT
from scripts.demo.data import CRYPTOS, DATA_DIR, ETFS, STOCKS, fetch_data
from scripts.demo.director import (
    DEVICE_SCALE,
    VIEWPORT,
    Director,
    Scene,
)
from scripts.demo.render import make_gif, render_scene
from scripts.demo.script import SCENES, run
from scripts.demo.server import (
    DEMO_DIR,
    base_database_url,
    build_frontend,
    demo_server,
    recording_database,
)

WORK_DIR = PROJECT_ROOT / "build" / "demo"
OUTPUT_DIR = PROJECT_ROOT / "docs" / "static" / "demo"
# O aviso "Tópico sobre esta tela" cobriria a cena
TUTORIAL_OFF = 'localStorage.setItem("tutorial", JSON.stringify({ style: "off" }));'
# O link de convite mostra o IP da máquina que grava; nas imagens vai um da rede local
INVITE_URL = "http://192.168.0.10:8000"
# As telas publicadas mostram pastas de exemplo no lugar das do computador que grava
APP_FOLDERS = {"config": r"C:\FinSim", "logs": r"C:\FinSim\logs"}
INDICATOR_ATTEMPTS = 5
# O ffmpeg e o gifski já usam vários núcleos cada um
EXPORT_WORKERS = 6
PUBLISH_BRANCH = "demo"
DOCS_WORKFLOW = "deploy-docs.yml"


def seed(playwright: Playwright, base_url: str) -> None:
    """
    Prepara o banco-base. As cotações entram sempre, porque os CSVs são a fonte; os
    indicadores, só as séries que ainda não estão lá.
    """
    api = playwright.request.new_context(base_url=base_url)
    import_stocks(api)
    for series in missing_indicators(api):
        fetch_indicator(api, series)
    api.dispose()


def import_stocks(api: APIRequestContext) -> None:
    """Os ativos da demonstração, importados dos CSVs e classificados."""
    for ticker, (sector, segment) in STOCKS.items():
        import_csv(api, ticker)
        classify(api, ticker, "segment", {"sector": sector, "segment": segment})
    # O código terminado em 11 sugeriria fundo imobiliário: a classe é dita aqui
    for ticker in ETFS:
        import_csv(api, ticker)
        classify(api, ticker, "asset-class", {"asset_class": "ETF"})
    # A cripto entra como o yfinance a traria: classe cripto e origem internacional
    for ticker in CRYPTOS:
        import_csv(api, ticker)
        classify(api, ticker, "asset-class", {"asset_class": "CRYPTO"})
        classify(api, ticker, "origin", {"origin": "FOREIGN"})


def import_csv(api: APIRequestContext, ticker: str) -> None:
    csv = DATA_DIR / f"{ticker}.csv"
    response = api.post(
        "/api/import-assets/csv",
        multipart={
            "ticker": ticker,
            "overwrite": "true",
            "csv_file": {
                "name": csv.name,
                "mimeType": "text/csv",
                "buffer": csv.read_bytes(),
            },
        },
    )
    if not response.ok:
        raise RuntimeError(f"Importação de {ticker} falhou: {response.text()}")


def classify(api: APIRequestContext, ticker: str, field: str, data: dict) -> None:
    response = api.put(f"/api/import-assets/stocks/{ticker}/{field}", data=data)
    if not response.ok:
        raise RuntimeError(f"Classificação de {ticker} falhou: {response.text()}")


def missing_indicators(api: APIRequestContext) -> list[str]:
    """As séries sem histórico na base, de qualquer tipo."""
    coverage = api.get("/api/import-assets/coverage").json()
    present = {item["key"] for item in coverage if item["start"] is not None}
    return [series.value for series in IndicatorSeries if series.value not in present]


def fetch_indicator(api: APIRequestContext, series: str) -> None:
    """O Banco Central às vezes responde 502; a nova tentativa pede a série de novo."""
    for attempt in range(1, INDICATOR_ATTEMPTS + 1):
        response = api.post(f"/api/import-assets/indicators/{series}", timeout=180_000)
        if response.ok:
            return
        print(f"{series}, tentativa {attempt}: {response.text()}")
        time.sleep(5)
    raise RuntimeError(
        f"{series} não veio da fonte depois de {INDICATOR_ATTEMPTS} tentativas."
    )


def mask_invite(route: Route) -> None:
    response = route.fetch()
    status = response.json()
    if status.get("url"):
        status["url"] = INVITE_URL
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


def record(only: Collection[str] = ()) -> Director:
    shutil.rmtree(WORK_DIR / "frames", ignore_errors=True)
    if not only:
        shutil.rmtree(OUTPUT_DIR, ignore_errors=True)
    with sync_playwright() as playwright:
        with demo_server(WORK_DIR, base_database_url()) as app_url:
            seed(playwright, app_url)
        with (
            recording_database() as database_url,
            demo_server(WORK_DIR, database_url, debug=True) as app_url,
        ):
            return film(playwright, app_url, only)


def film(playwright: Playwright, app_url: str, only: Collection[str]) -> Director:
    """Joga a partida do roteiro num navegador gravado pelo screencast."""
    # O idioma do navegador rege os campos nativos, como o de data
    browser = playwright.chromium.launch(args=["--lang=pt-BR"])
    context = browser.new_context(
        viewport={"width": int(VIEWPORT.width), "height": int(VIEWPORT.height)},
        device_scale_factor=DEVICE_SCALE,
        locale="pt-BR",
        color_scheme="light",
    )
    context.add_init_script(path=DEMO_DIR / "cursor.js")
    context.add_init_script(TUTORIAL_OFF)
    context.route("**/api/tunnel/status", mask_invite)
    context.route("**/api/settings/folders", mask_folders)
    context.route("**/api/settings", mask_debug)
    page = context.new_page()
    director = Director(
        page,
        context.new_cdp_session(page),
        WORK_DIR / "frames",
        OUTPUT_DIR / "screens",
        only,
    )
    page.goto(f"{app_url}/login")
    page.wait_for_load_state("networkidle")
    director.start_recording()
    try:
        run(director, page)
    except Exception:
        page.screenshot(path=WORK_DIR / "failure.png")
        print(f"A tela no momento da falha: {WORK_DIR / 'failure.png'}")
        raise
    finally:
        director.stop_recording()
        browser.close()
    return director


def export(director: Director) -> None:
    """O MP4 de cada cena é o intermediário do GIF e fica na pasta de trabalho."""
    clips, gifs = WORK_DIR / "clips", OUTPUT_DIR / "gifs"
    clips.mkdir(parents=True, exist_ok=True)
    gifs.mkdir(parents=True, exist_ok=True)

    def export_scene(scene: Scene) -> None:
        clip = clips / f"{scene.name}.mp4"
        render_scene(director.frames, scene, clip)
        make_gif(clip, gifs / f"{scene.name}.gif")
        print(f"Exportada {scene.name} ({scene.end - scene.start:.0f} s)")

    kept = [scene for scene in director.scenes if director.keeps(scene.name)]
    with ThreadPoolExecutor(EXPORT_WORKERS) as pool:
        # A lista espera todas e repassa o erro da cena que falhar
        list(pool.map(export_scene, kept))


def git(*args: str, env: dict[str, str] | None = None) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=PROJECT_ROOT,
        env=env,
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def publish() -> None:
    """
    Troca o conteúdo do branch `demo` por `docs/static/demo/`, num commit sem pai: o
    branch nunca tem mais que a última publicação. O índice é um arquivo próprio, então
    o que está em andamento no `main` fica intocado. Depois, dispara o deploy dos docs.
    """
    if not any(OUTPUT_DIR.rglob("*.gif")):
        raise RuntimeError(f"Nada para publicar em {OUTPUT_DIR}: rode `pnpm demo`.")
    index = WORK_DIR / "publish-index"
    index.unlink(missing_ok=True)
    env = {**os.environ, "GIT_INDEX_FILE": str(index)}
    git("--work-tree", str(OUTPUT_DIR), "add", "--all", env=env)
    tree = git("write-tree", env=env)
    commit = git(
        "commit-tree", tree, "-m", "docs: Atualizadas as imagens da demonstração"
    )
    git("push", "--force", "origin", f"{commit}:refs/heads/{PUBLISH_BRANCH}")
    subprocess.run(
        ["gh", "workflow", "run", DOCS_WORKFLOW, "--ref", "main"], check=True
    )
    print(f"Publicado no branch {PUBLISH_BRANCH}; deploy dos docs disparado.")


def pull() -> None:
    """
    Baixa o branch `demo` para `docs/static/demo/`. Só age com a pasta vazia: o build do
    CI sempre baixa, e a gravação local fica intacta até ser publicada.
    """
    if OUTPUT_DIR.exists() and any(OUTPUT_DIR.iterdir()):
        print(f"{OUTPUT_DIR} já tem imagens; nada a baixar.")
        return
    try:
        git("fetch", "--depth=1", "origin", PUBLISH_BRANCH)
    except subprocess.CalledProcessError as error:
        raise RuntimeError(
            f"O branch `{PUBLISH_BRANCH}` não está no remoto: rode `pnpm demo` e "
            f"`pnpm demo publish`.\n{error.stderr}"
        ) from error
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    archive = subprocess.run(
        ["git", "archive", "FETCH_HEAD"],
        cwd=PROJECT_ROOT,
        check=True,
        capture_output=True,
    )
    subprocess.run(
        ["tar", "-x", "-C", str(OUTPUT_DIR)], input=archive.stdout, check=True
    )
    print(f"Imagens do branch {PUBLISH_BRANCH} baixadas em {OUTPUT_DIR}.")


def main() -> None:
    parser = argparse.ArgumentParser(prog="pnpm demo", description=__doc__)
    parser.add_argument(
        "command", nargs="?", choices=["record", "publish", "pull", "fetch-data"]
    )
    parser.add_argument("--skip-build", action="store_true")
    parser.add_argument(
        "--scene",
        action="append",
        default=[],
        choices=SCENES,
        help="regrava só esta cena; repita para pedir mais de uma",
    )
    args = parser.parse_args()

    if args.command == "fetch-data":
        fetch_data()
        return
    if args.command == "publish":
        publish()
        return
    if args.command == "pull":
        pull()
        return
    if not args.skip_build:
        build_frontend()
    export(record(args.scene))
    shutil.rmtree(WORK_DIR / "frames", ignore_errors=True)
    print(f"Demonstração gravada em {OUTPUT_DIR}; publique com `pnpm demo publish`.")


if __name__ == "__main__":
    main()
