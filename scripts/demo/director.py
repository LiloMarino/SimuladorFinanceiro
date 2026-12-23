"""
O que o roteiro usa para gravar: mouse que desliza até o alvo, digitação com ritmo,
screenshots e cenas, com cada ação anotada para a câmera (`camera.py`).

A gravação é o screencast do DevTools: cada quadro chega em JPEG com o instante em que
foi pintado, no mesmo relógio (`time.time()`) em que as ações são anotadas.
"""

import base64
import math
import time
from collections.abc import Callable, Collection, Generator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path

from playwright.sync_api import CDPSession, Locator, Page

from scripts.demo.camera import HOLD, PADDING, Action, Rect

VIEWPORT = Rect(0, 0, 1600, 900)
DEVICE_SCALE = 2
JPEG_QUALITY = 90
# Velocidade do cursor, em pixels CSS por segundo, e os limites de cada deslize
CURSOR_SPEED = 1400
GLIDE_MIN, GLIDE_MAX = 0.35, 0.9
GLIDE_STEP_MS = 16
TYPING_DELAY_MS = 70
# Folga em volta de um diálogo ou cartão enquadrado inteiro
FRAME_PADDING = 24
# Intervalo entre as leituras que dizem se a rolagem parou
SCROLL_POLL = 0.15
# O topo fixo da partida cobre o que passa por baixo dele, fora dele e dos diálogos
IS_WHOLE_ON_SCREEN = """el => new Promise(resolve => {
    new IntersectionObserver(([entry], observer) => {
        observer.disconnect();
        const header = [...document.querySelectorAll('header')].find(
            node => getComputedStyle(node).position === 'sticky'
        );
        const uncovered =
            !header ||
            header.contains(el) ||
            el.closest('[role=dialog], [role=alertdialog]') ||
            entry.boundingClientRect.top >= header.getBoundingClientRect().bottom;
        resolve(entry.intersectionRatio >= 0.99 && Boolean(uncovered));
    }).observe(el);
})"""
SMOOTH_SCROLL = (
    "el => el.scrollIntoView("
    "{ behavior: 'smooth', block: 'center', inline: 'nearest' })"
)


@dataclass(frozen=True)
class Frame:
    time: float
    path: Path


class BlockRecorded(Exception):  # noqa: N818 - é sinal de parada, o roteiro terminou bem
    """A última cena ou o último álbum pedido do bloco terminou: o bloco para aqui."""


@dataclass
class Scene:
    name: str
    start: float
    end: float = 0.0
    actions: list[Action] = field(default_factory=list)


class Director:
    """
    Os quadros só chegam enquanto o Playwright processa eventos: as esperas passam por
    `page.wait_for_timeout`, que mantém o screencast correndo.
    """

    def __init__(
        self,
        page: Page,
        cdp: CDPSession,
        frames_dir: Path,
        shots_dir: Path,
        only: Collection[str] = (),
    ):
        """`only` são as cenas e os álbuns pedidos; vazio pede todos."""
        self.only = only
        self.page = page
        self.cdp = cdp
        self.frames_dir = frames_dir
        self.shots_dir = shots_dir
        self.frames: list[Frame] = []
        self.scenes: list[Scene] = []
        self._scene: Scene | None = None
        # A cena ou o álbum em andamento, que dá destino às telas
        self._group: str | None = None
        self._last: str | None = None
        self._mouse = (VIEWPORT.width / 2, VIEWPORT.height / 2)
        self._recording = False

    # ------------------------------------------------------------------
    # Screencast
    # ------------------------------------------------------------------

    def start_recording(self) -> None:
        self.frames_dir.mkdir(parents=True, exist_ok=True)
        self._recording = True
        self.cdp.on("Page.screencastFrame", self._on_frame)
        self.cdp.send(
            "Page.startScreencast",
            {
                "format": "jpeg",
                "quality": JPEG_QUALITY,
                "maxWidth": int(VIEWPORT.width * DEVICE_SCALE),
                "maxHeight": int(VIEWPORT.height * DEVICE_SCALE),
                "everyNthFrame": 1,
            },
        )

    def stop_recording(self) -> None:
        self._recording = False
        self.cdp.send("Page.stopScreencast")

    def _on_frame(self, event: dict) -> None:
        if not self._recording:
            return
        path = self.frames_dir / f"{len(self.frames):06d}.jpg"
        path.write_bytes(base64.b64decode(event["data"]))
        self.frames.append(Frame(event["metadata"]["timestamp"], path))
        self.cdp.send("Page.screencastFrameAck", {"sessionId": event["sessionId"]})

    # ------------------------------------------------------------------
    # Cenas e ações
    # ------------------------------------------------------------------

    @contextmanager
    def scene(self, name: str) -> Generator[Scene]:
        """Um trecho do vídeo, que vira um MP4 e um GIF; começa e termina parado."""
        with self._grouped(name):
            self.wait(0.6)
            scene = Scene(name, time.time())
            self._scene = scene
            try:
                yield scene
            finally:
                self.wait(1.5)
                scene.end = time.time()
                self.scenes.append(scene)
                self._scene = None

    @contextmanager
    def album(self, name: str) -> Generator[None]:
        """Um grupo de telas da mesma partida, sem vídeo."""
        with self._grouped(name):
            yield

    @contextmanager
    def _grouped(self, name: str) -> Generator[None]:
        """O que cena e álbum partilham: o nome das telas e a parada do bloco."""
        self._group = name
        try:
            yield
        finally:
            self._group = None
        if name == self._last:
            raise BlockRecorded

    def play(self, names: Sequence[str], block: Callable[[], None]) -> None:
        """
        Roda um bloco do roteiro, que tem as cenas e os álbuns `names`. Com pedidos, ele
        vai até o último deles; sem, vai até o fim.
        """
        self._last = [n for n in names if self.keeps(n)][-1] if self.only else None
        try:
            block()
        except BlockRecorded:
            pass
        finally:
            self._last = None

    def keeps(self, name: str | None) -> bool:
        """A saída da cena ou do álbum `name` vai para o disco nesta gravação."""
        return not self.only or name in self.only

    def wait(self, seconds: float) -> None:
        self.page.wait_for_timeout(seconds * 1000)

    def click(
        self, target: Locator, zoom: bool = False, frame: Locator | None = None
    ) -> None:
        """
        Com `zoom`, a câmera aproxima do alvo; `frame` é o diálogo ou cartão em volta
        dele, que o plano mostra inteiro.
        """
        box = self._reach(target)
        area = self._area(box, frame) if zoom else None
        self.page.mouse.down()
        self.page.mouse.up()
        clicked = time.time()
        self.wait(0.3)
        # O diálogo que fecha no clique leva o plano junto
        closed = area is not None and frame is not None and not frame.is_visible()
        self._note(area, clicked, hold=0 if closed else HOLD)

    def fill(
        self,
        target: Locator,
        text: str,
        zoom: bool = False,
        frame: Locator | None = None,
    ) -> None:
        self.click(target, zoom, frame)
        # O texto digitado substitui o que o campo já traz
        target.select_text()
        target.press_sequentially(text, delay=TYPING_DELAY_MS)
        if zoom:
            # A digitação estende o plano do clique até a última tecla
            self._note(self._area(self._box(target), frame), time.time())

    def reveal(self, target: Locator) -> None:
        """
        Rola até o alvo num movimento que o vídeo acompanha; o alvo que já está inteiro
        na tela fica onde está.
        """
        target.wait_for(state="visible")
        if target.evaluate(IS_WHOLE_ON_SCREEN):
            return
        target.evaluate(SMOOTH_SCROLL)
        previous = None
        while True:
            self.wait(SCROLL_POLL)
            box = self._box(target)
            if box == previous:
                return
            previous = box

    def _area(self, box: Rect, frame: Locator | None) -> tuple[Rect, float]:
        """O retângulo que o plano mostra e a folga em volta dele."""
        if frame is None:
            return box, PADDING
        return box.union(self._box(frame)), FRAME_PADDING

    def _note(
        self, area: tuple[Rect, float] | None, moment: float, hold: float = HOLD
    ) -> None:
        if self._scene is not None and area is not None:
            self._scene.actions.append(Action(moment, *area, hold))

    def hover(self, target: Locator) -> None:
        self._reach(target)

    def shot(self, name: str, target: Locator | None = None) -> Path:
        """
        Screenshot em pixels CSS, sem o cursor desenhado; com `target`, só dele. Toda
        tela nasce dentro de uma cena ou de um álbum.
        """
        if self._group is None:
            raise RuntimeError(f"A tela {name!r} está fora de cena e de álbum")
        path = self.shots_dir / f"{name}.png"
        if not self.keeps(self._group):
            return path
        self.shots_dir.mkdir(parents=True, exist_ok=True)
        cursor = self.page.locator("#demo-cursor")
        cursor.evaluate("el => (el.hidden = true)")
        (target or self.page).screenshot(path=path, scale="css", animations="disabled")
        cursor.evaluate("el => (el.hidden = false)")
        return path

    def _box(self, target: Locator) -> Rect:
        box = target.bounding_box()
        if box is None:
            raise RuntimeError(f"Elemento sem caixa na tela: {target}")
        return Rect(box["x"], box["y"], box["width"], box["height"])

    def _reach(self, target: Locator) -> Rect:
        """Leva o cursor ao centro do alvo, acelerando e freando como uma mão."""
        self.reveal(target)
        box = self._box(target)
        goal = (box.x + box.width / 2, box.y + box.height / 2)
        start = self._mouse
        distance = math.dist(start, goal)
        duration = min(max(distance / CURSOR_SPEED, GLIDE_MIN), GLIDE_MAX)
        steps = max(int(duration * 1000 / GLIDE_STEP_MS), 1)
        for step in range(1, steps + 1):
            progress = _ease_out(step / steps)
            self.page.mouse.move(
                start[0] + (goal[0] - start[0]) * progress,
                start[1] + (goal[1] - start[1]) * progress,
            )
            self.page.wait_for_timeout(GLIDE_STEP_MS)
        self._mouse = goal
        return box


def _ease_out(progress: float) -> float:
    return 1 - (1 - progress) ** 3
