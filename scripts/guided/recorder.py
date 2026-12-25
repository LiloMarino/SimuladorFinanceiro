"""
O que é comum a toda gravação de partida guiada: a sessão no app, a leitura das rotas,
o quadro só com o que mudou, a ação com a resposta dela, o pregão que passa e o arquivo
gerado. O que muda de um roteiro para outro mora na receita (`Recipe`).
"""

import json
import re
import sys
import time
from abc import ABC, abstractmethod
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from enum import IntEnum
from pathlib import Path
from typing import Any
from urllib.parse import quote

import httpx2

from backend.core.utils import PROJECT_ROOT

GUIDED_MATCH = PROJECT_ROOT / "frontend" / "features" / "guided-match"
SCRIPT_TYPES = GUIDED_MATCH / "lib" / "script-types"

# Sem espaços depois de vírgulas e dois-pontos: o arquivo gerado é lido por máquina
COMPACT = (",", ":")

SETTINGS_PATH = "/api/settings"

# Quem cria a partida é o host da sala; nos quadros o jogador aparece como DISPLAY_NAME
DISPLAY_NAME = "Você"
MATCH_NAME = "Partida guiada"

STATE_PATH = "/api/get-simulation-state"
# O motor abre um pregão a cada 1 / velocidade segundos: é o tempo que o gravador tem para
# ver o dia virar e pausar antes do seguinte
RECORDING_SPEED = 10
POLL_SECONDS = 0.005

Route = dict[str, Any]


@dataclass(frozen=True)
class Read:
    """Uma rota que as telas leem: o caminho como a API o declara e a url pedida."""

    path: str
    url: str
    # Com corpo, a leitura é um POST (a prévia da ordem, os indicadores)
    body: Any = None

    @property
    def method(self) -> str:
        return "get" if self.body is None else "post"


def read(path: str, *, query: str = "", body: Any = None, **params: object) -> Read:
    """A leitura de `path` com os trechos `{...}` preenchidos por `params`."""
    url = path.format(**params)
    return Read(path, f"{url}?{query}" if query else url, body)


@dataclass(frozen=True)
class NewMatch:
    """Partida nova: as regras que o roteiro muda sobre as regras padrão da sala."""

    rules: Mapping[str, Any]


@dataclass(frozen=True)
class SavedMatch:
    """Partida salva, retomada de onde parou; a gravação joga nela e a avança."""

    name: str


class FrameStep(IntEnum):
    """Quantos pregões cada quadro da passagem rápida cobre."""

    DAY = 1
    WEEK = 5
    MONTH = 21


class Recipe(ABC):
    """A receita de um roteiro: de onde a partida parte, o que se lê e o que se faz."""

    output: Path
    origin: NewMatch | SavedMatch

    def prepare(self, recorder: "Recorder") -> None:
        """Roda com a partida já aberta e antes do primeiro quadro, sem gravar nada."""
        return

    @abstractmethod
    def reads(self, recorder: "Recorder") -> list[Read]:
        """As rotas das telas do roteiro; o estado da partida já vem junto."""

    def trim(self, path: str, data: Any) -> Any:
        """Encurta o que a tela só usa pela ponta."""
        return data

    @abstractmethod
    def run(self, recorder: "Recorder") -> None:
        """Os passos do roteiro, pregão a pregão."""

    def exports(self, recorder: "Recorder") -> dict[str, Any]:
        """O que o roteiro lê em `recording`, além do identificador da partida."""
        return {}


def match_pause(state: Mapping[str, Any]) -> bool:
    """A partida parou por conta própria (o resultado de um turno, por exemplo)."""
    return state["pause_reason"] not in (None, "HOST")


class Recorder:
    def __init__(self, base_url: str, nickname: str, recipe: Recipe) -> None:
        self.nickname = nickname
        self.recipe = recipe
        self.match_name = ""
        self.http = httpx2.Client(base_url=base_url, timeout=180)
        self.simulation_id = 0
        self.frames: list[dict[str, Any]] = []
        self.last: dict[str, Any] = {}

    # Sessão e partida

    def send(self, method: str, path: str, body: Any = None) -> httpx2.Response:
        response = self.http.request(method, path, json=body)
        if response.status_code >= 400:
            raise RuntimeError(
                f"{method} {path}: {response.status_code} {response.text[:300]}"
            )
        return response

    def call(self, method: str, path: str, body: Any = None) -> Any:
        response = self.send(method, path, body)
        return response.json() if response.content else None

    def enter(self) -> None:
        self.http.post("/api/session/init").raise_for_status()
        claimed = self.http.post("/api/user/claim", json={"nickname": self.nickname})
        if claimed.status_code == 404:
            self.call("POST", "/api/user/register", {"nickname": self.nickname})
        elif claimed.status_code == 409:
            sys.exit(f"O apelido {self.nickname} está preso a outro cliente: libere-o.")
        else:
            claimed.raise_for_status()
        self.call("GET", "/api/session/me")

    def start(self, stop_active: bool) -> None:
        """Abre a partida de onde a receita parte."""
        if self.call("GET", "/api/simulation/status")["active"]:
            if not stop_active:
                sys.exit("Há uma partida ativa: encerre-a ou use --stop-active.")
            self.call("POST", "/api/simulation/stop")
            time.sleep(1)
        origin = self.recipe.origin
        if isinstance(origin, NewMatch):
            rules = self.call("GET", "/api/simulation/settings")["simulation"]
            # O nome é único no app; nos quadros a partida aparece como MATCH_NAME
            rules.update(origin.rules, name=f"Guiada {time.strftime('%d%H%M%S')}")
            self.call("POST", "/api/simulation/create", rules)
        else:
            saves = self.call(
                "GET", f"/api/simulation/list?search={quote(origin.name)}"
            )
            save = next((s for s in saves if s["name"] == origin.name), None)
            if save is None:
                sys.exit(f"Não há partida salva chamada {origin.name}.")
            self.call("PUT", "/api/simulation/selection", {"id": save["id"]})
            self.call("POST", "/api/simulation/continue")
        match = self.call("GET", "/api/simulation/status")["simulation"]
        self.simulation_id = match["id"]
        self.match_name = match["name"]

    def close(self) -> None:
        """Encerra a partida gravada, devolve o lobby e sai."""
        if self.simulation_id:
            self.call("POST", "/api/simulation/stop")
            if isinstance(self.recipe.origin, SavedMatch):
                self.call("DELETE", "/api/simulation/selection")
        self.http.post("/api/session/logout")

    # Leitura das telas

    def read_all(self, reads: Sequence[Read]) -> list[Route]:
        """Lê cada rota uma vez, na ordem em que aparece."""
        entries: list[Route] = []
        for item in {(item.method, item.url): item for item in reads}.values():
            data = self.call(item.method.upper(), item.url, item.body)
            # A partida guiada é a do jogo sem modo debug, seja qual for o app que grava
            if item.path == SETTINGS_PATH:
                data = {**data, "debug": False}
            entries.append(
                {
                    "method": item.method,
                    "path": item.path,
                    "url": item.url,
                    "response": self.recipe.trim(item.path, data),
                }
            )
        return entries

    def screens(self, extra: Sequence[Read] = ()) -> list[Route]:
        """As telas inteiras: as rotas da receita e o estado da partida."""
        return self.read_all([*self.recipe.reads(self), read(STATE_PATH), *extra])

    def frame(
        self,
        entries: list[Route],
        label: str,
        *,
        answers: Sequence[Route] = (),
        passage: bool = False,
    ) -> int:
        """Guarda o quadro com as leituras que mudaram e as respostas das ações; devolve o índice."""
        # A primeira leitura de cada rota entra sempre, mesmo quando a resposta é nula
        changed = [
            entry
            for entry in entries
            if self.key(entry) not in self.last
            or self.last[self.key(entry)] != entry["response"]
        ]
        for entry in entries:
            self.last[self.key(entry)] = entry["response"]
        day = next(e["response"] for e in entries if e["path"] == STATE_PATH)[
            "current_date"
        ]
        self.frames.append(
            {
                "label": label,
                "date": day,
                "passage": passage,
                "routes": [*changed, *answers],
            }
        )
        print(f"quadro {len(self.frames) - 1}: {label} {day}")
        return len(self.frames) - 1

    @staticmethod
    def key(entry: Route) -> str:
        return f"{entry['method']} {entry['url']}"

    def discard(self) -> None:
        """Esquece os quadros lidos até aqui: a gravação começa no próximo."""
        self.frames.clear()
        self.last.clear()

    def index_of(self, label: str) -> int:
        return next(i for i, f in enumerate(self.frames) if f["label"] == label)

    # Passos do roteiro

    def snapshot(self, label: str) -> int:
        return self.frame(self.screens(), label)

    def act(
        self,
        label: str,
        method: str,
        path: str,
        body: Any = None,
        **params: object,
    ) -> int:
        """Executa a ação, lê as telas depois dela e junta a resposta da ação ao quadro."""
        url = path.format(**params)
        response = self.send(method.upper(), url, body)
        answer: Route = {
            "method": method.lower(),
            "path": path,
            "url": url,
            "status": response.status_code,
        }
        if response.content:
            answer["response"] = response.json()
        return self.frame(self.screens(), label, answers=[answer])

    def state(self) -> dict[str, Any]:
        return self.call("GET", STATE_PATH)

    def today(self) -> date:
        return date.fromisoformat(self.state()["current_date"])

    def next_day(self) -> dict[str, Any]:
        """
        Deixa passar exatamente um pregão e pausa; a resposta da pausa sai com o dia já
        fechado, e as telas podem ser lidas em seguida. A pausa que a própria partida fez
        fica como está, com o motivo dela. Devolve o estado do dia.
        """
        before = self.state()["current_date"]
        self.call("POST", "/api/set-speed", {"speed": RECORDING_SPEED})
        while (state := self.state())["current_date"] == before:
            time.sleep(POLL_SECONDS)
        if match_pause(state):
            return state
        self.call("POST", "/api/set-speed", {"speed": 0})
        day, stopped = state["current_date"], self.state()["current_date"]
        if stopped != day:
            raise RuntimeError(
                f"A pausa chegou tarde: a partida passou de {day} para {stopped}."
                " Grave de novo; nada foi gravado."
            )
        return state

    def fast_forward(
        self,
        until: date,
        *,
        step: FrameStep = FrameStep.DAY,
        extra: Sequence[Read] = (),
        monthly_screens: bool = True,
    ) -> int:
        """
        Passagem rápida até `until`: cada quadro traz o estado, a carteira e as rotas de
        `extra`; as telas inteiras são lidas ao virar o mês, quando a partida pausa sozinha
        e no fim. Sem `monthly_screens`, a virada do mês não lê as telas. Devolve o índice do
        último quadro.
        """
        light = [read(STATE_PATH), read("/api/portfolio"), *extra]
        screens_month = self.today().replace(day=1)
        days = 0
        while True:
            state = self.next_day()
            days += 1
            day = date.fromisoformat(state["current_date"])
            paused = match_pause(state)
            arrived = day >= until
            if not (arrived or paused or days >= step):
                continue
            days = 0
            turned = monthly_screens and day.replace(day=1) != screens_month
            if arrived or paused or turned:
                screens_month = day.replace(day=1)
                entries = self.screens(light)
            else:
                entries = self.read_all(light)
            index = self.frame(entries, "passagem", passage=True)
            if arrived:
                return index

    # Arquivo gerado

    def rename(self, node: Any) -> Any:
        """Troca o apelido do host e o nome único da partida pelos de exibição."""
        if isinstance(node, dict):
            return {key: self.rename(value) for key, value in node.items()}
        if isinstance(node, list):
            return [self.rename(value) for value in node]
        if node == self.match_name:
            return MATCH_NAME
        # O apelido também vem dentro de frases, como a manchete do resultado da eleição
        if isinstance(node, str):
            return re.sub(rf"\b{re.escape(self.nickname)}\b", DISPLAY_NAME, node)
        return node

    def render(self, command: str) -> str:
        """O módulo TypeScript com `recording` e os quadros."""
        recording = {
            "simulationId": self.simulation_id,
            **self.recipe.exports(self),
        }
        frames = [
            {
                "date": frame["date"],
                **({"passage": True} if frame["passage"] else {}),
                "routes": self.rename(frame["routes"]),
            }
            for frame in self.frames
        ]
        routes = [route for frame in frames for route in frame["routes"]]

        def union(reading: bool) -> str:
            paths = {r["path"] for r in routes if (r["method"] == "get") == reading}
            return " | ".join(json.dumps(path) for path in sorted(paths)) or "never"

        def literal(value: Any) -> str:
            return json.dumps(value, ensure_ascii=False, separators=COMPACT)

        types = SCRIPT_TYPES.relative_to(self.recipe.output.parent, walk_up=True)
        specifier = types.as_posix()
        if not specifier.startswith("."):
            specifier = f"./{specifier}"
        return (
            f"// Gerado por `uv run python -m scripts.guided {command}`: não editar à mão.\n"
            f'import type {{ GuidedFrame }} from "{specifier}";\n\n'
            f"export const recording = {literal(recording)} as const;\n\n"
            f"export const frames = {literal(frames)} "
            f"satisfies GuidedFrame<{union(True)}, {union(False)}>[];\n"
        )

    def write(self, command: str) -> None:
        body = self.render(command)
        output = self.recipe.output
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(body, encoding="utf-8", newline="\n")
        size = len(body.encode()) // 1024
        print(f"{output} ({size} KB, {len(self.frames)} quadros)")
