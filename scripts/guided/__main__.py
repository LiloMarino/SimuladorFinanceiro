"""
Grava o roteiro de uma partida guiada: roda uma partida de verdade, executa as ações da
receita e guarda, quadro a quadro, as respostas que as telas leem.

Uso:
    uv run python -m scripts.guided first-match           # grava no app de teste (8100)
    uv run python -m scripts.guided first-match --url http://localhost:8000
    uv run python -m scripts.guided first-match --stop-active   # encerra a partida ativa antes (só o host dela pode)

Roteiro novo:
    1. Uma receita em `recipes/`, filha de `Recipe` (recorder.py): o arquivo de saída, a
       origem (`NewMatch` ou `SavedMatch`), as rotas em `reads` e os passos em `run`
       (`snapshot`, `act`, `next_day`, `fast_forward`).
    2. O nome dela em `recipes/__init__.py`.
    3. O roteiro em TypeScript ao lado do arquivo gerado (objetivos, gestos e as respostas
       que ele calcula), registrado em `guided-match/scripts/index.ts`.

Os tipos dos quadros vêm do OpenAPI do front, então o `tsc` acusa quando a API muda e a
gravação fica velha.
"""

import argparse

from backend import config
from scripts.guided.recipes import RECIPES
from scripts.guided.recorder import Recorder


def main() -> None:
    parser = argparse.ArgumentParser(description=(__doc__ or "").strip().split("\n")[0])
    parser.add_argument("recipe", choices=sorted(RECIPES))
    parser.add_argument("--url", default="http://localhost:8100")
    parser.add_argument("--stop-active", action="store_true")
    parser.add_argument(
        "--host",
        default=config.toml.host.nickname,
        help="apelido do host do app (padrão: o do config.toml)",
    )
    args = parser.parse_args()
    recorder = Recorder(args.url, args.host, RECIPES[args.recipe]())
    recorder.enter()
    try:
        recorder.start(args.stop_active)
        recorder.recipe.prepare(recorder)
        recorder.recipe.run(recorder)
        recorder.write(args.recipe)
    finally:
        recorder.close()


if __name__ == "__main__":
    main()
