import { type CSSProperties, useEffect, useEffectEvent, useRef, useState } from "react";
import { useLocation } from "react-router-dom";
import { Balloon } from "@/shared/components/ui/balloon";
import { Highlight, type HighlightRect } from "@/shared/components/ui/highlight";
import { cn } from "@/shared/lib/utils";
import { dismissDone, setHighlightEnabled, useHighlightState } from "../lib/guided-highlight";
import { useGuidedSession, useGuidedSnapshot } from "../lib/guided-session";
import { CLOSE_DIALOG, nextStep, type ReadTarget } from "../lib/next-step";
import type { GuidedHighlight, GuidedObjective } from "../lib/script-types";

const TARGET_ATTRIBUTE = "data-guided-target";
// As janelas e os menus: abertos, o passo está dentro deles
const DIALOGS = '[data-slot="dialog-content"], [data-slot="alert-dialog-content"], [data-slot="dropdown-menu-content"]';
const CLOSE_CONTROLS = '[data-slot="dialog-close"], [data-slot="alert-dialog-cancel"]';
const CHECKED_ATTRIBUTES = ["aria-pressed", "aria-checked", "aria-selected"];
const POLL_MS = 200;
const BALLOON_WIDTH = 272;
const BALLOON_HEIGHT = 120;
const GAP = 12;

/**
 * O alvo ao alcance do jogador: com uma janela ou um menu aberto, o que está dentro dele. A boleta repetida numa
 * ilustração (`inert`) ou escondida fica de fora.
 */
function findTarget(target: string) {
  const dialog = [...document.querySelectorAll<HTMLElement>(DIALOGS)].at(-1);
  if (target === CLOSE_DIALOG && !dialog) return null;
  const selector = target === CLOSE_DIALOG ? CLOSE_CONTROLS : `[${TARGET_ATTRIBUTE}="${target}"]`;
  const candidates = [...(dialog ?? document).querySelectorAll<HTMLElement>(selector)];
  return candidates.find((element) => !element.closest("[inert]") && element.checkVisibility()) ?? null;
}

const readTarget: ReadTarget = (target) => {
  const element = findTarget(target);
  if (!element) return null;
  // O alvo pode ser o campo ou o bloco dele com os atalhos
  const input = element instanceof HTMLInputElement ? element : element.querySelector("input");
  return {
    // Controle sem campo de texto, como o seletor, declara o valor no próprio alvo
    value: input?.value ?? element.getAttribute("data-guided-value"),
    checked: CHECKED_ATTRIBUTES.some((attribute) => element.getAttribute(attribute) === "true"),
  };
};

const sameRect = (a: HighlightRect | null, b: HighlightRect | null) =>
  a === b || (!!a && !!b && a.x === b.x && a.y === b.y && a.width === b.width && a.height === b.height);

type Placed = {
  highlight: GuidedHighlight;
  rect: HighlightRect;
  onDark: boolean;
  inDialog: boolean;
  /** O jogador está com o cursor no campo do alvo: o anel de foco do próprio campo já o marca. */
  typing: boolean;
};

const samePlaced = (a: Placed | null, b: Placed | null) =>
  a === b ||
  (!!a &&
    !!b &&
    a.highlight.target === b.highlight.target &&
    a.highlight.balloon === b.highlight.balloon &&
    a.onDark === b.onDark &&
    a.inDialog === b.inDialog &&
    a.typing === b.typing &&
    sameRect(a.rect, b.rect));

/** Acha o destaque na tela e mede o alvo marcado; acompanha rolagem, redimensionamento e o alvo aparecendo depois. */
function usePlaced(find: () => GuidedHighlight | null, enabled: boolean) {
  const [placed, setPlaced] = useState<Placed | null>(null);
  const shown = useRef<HTMLElement | null>(null);
  const read = useEffectEvent(() => {
    const highlight = find();
    const element = highlight ? findTarget(highlight.target) : null;
    // Alvo novo fora da vista: a rolagem o traz uma vez, e depois quem rola é o jogador
    if (element && element !== shown.current) element.scrollIntoView({ block: "nearest", inline: "nearest" });
    shown.current = element;

    let next: Placed | null = null;
    if (highlight && element) {
      const bounds = element.getBoundingClientRect();
      next = {
        highlight,
        rect: { x: bounds.left, y: bounds.top, width: bounds.width, height: bounds.height },
        onDark: element.closest('[data-slot="sidebar"]') !== null,
        inDialog: element.closest(DIALOGS) !== null,
        typing: document.activeElement instanceof HTMLInputElement && element.contains(document.activeElement),
      };
    }
    setPlaced((previous) => (samePlaced(previous, next) ? previous : next));
  });

  useEffect(() => {
    if (!enabled) return;
    const timer = setInterval(read, POLL_MS);
    return () => clearInterval(timer);
  }, [enabled]);

  return enabled ? placed : null;
}

/**
 * Balão dentro da janela: abaixo do alvo, ou apoiado no topo dele quando falta espaço. Ao alvo da barra
 * lateral ele fica ao lado, com os itens vizinhos à vista.
 */
function balloonPosition(rect: HighlightRect, beside: boolean): CSSProperties {
  if (beside) {
    const middle = rect.y + rect.height / 2;
    const half = BALLOON_HEIGHT / 2;
    const center = Math.min(Math.max(GAP + half, middle), window.innerHeight - GAP - half);
    return {
      left: rect.x + rect.width + GAP,
      top: center,
      translate: "0 -50%",
      "--arrow-y": `calc(50% + ${middle - center}px)`,
    } as CSSProperties;
  }
  const left = Math.min(Math.max(GAP, rect.x), window.innerWidth - BALLOON_WIDTH - GAP);
  const below = rect.y + rect.height + GAP;
  return below + BALLOON_HEIGHT > window.innerHeight
    ? { left, bottom: window.innerHeight - rect.y + GAP }
    : { left, top: below };
}

/**
 * O destaque do próximo passo e o do objetivo cumprido, desenhados sobre a tela inteira. Fora de um diálogo
 * ou de um menu, as dicas abrem por cima dele.
 */
export function GuidedHighlightLayer() {
  const guided = useGuidedSession();
  const snapshot = useGuidedSnapshot();
  const { enabled, dismissedDone } = useHighlightState();
  const { pathname } = useLocation();

  const objective: GuidedObjective | undefined = guided?.script.objectives[snapshot?.step ?? -1];
  const doneObjective = guided?.script.objectives.find((candidate) => candidate.id === snapshot?.notice?.objectiveId);

  // O destaque do objetivo cumprido vale enquanto o cartão verde está aberto e ninguém o dispensou
  const done = doneObjective?.onDone && !dismissedDone.includes(doneObjective.id) ? doneObjective.onDone : null;
  const placed = usePlaced(
    () => {
      if (done && findTarget(done.target)) return done;
      if (!enabled || !snapshot) return null;
      const { notice, finished, speed } = snapshot;
      return nextStep({ objective, notice: notice !== null, finished, speed, pathname }, readTarget);
    },
    done !== null || enabled,
  );

  // Clicar no alvo destacado com véu o dispensa
  useEffect(() => {
    if (!done || !doneObjective) return;
    const onClick = (event: MouseEvent) => {
      const element = findTarget(done.target);
      if (element?.contains(event.target as Node)) dismissDone(doneObjective.id);
    };
    document.addEventListener("click", onClick, true);
    return () => document.removeEventListener("click", onClick, true);
  }, [done, doneObjective]);

  if (!placed) return null;
  const { highlight: active, rect, onDark, inDialog, typing } = placed;

  const dismiss = () => (active.veil && doneObjective ? dismissDone(doneObjective.id) : setHighlightEnabled(false));
  const outline = onDark ? "outline-inverse" : "outline";

  return (
    <>
      {(active.veil || !typing) && (
        <Highlight
          key={`${active.target}:${pathname}`}
          rect={rect}
          variant={active.veil ? "veil" : outline}
          placement={inDialog ? "dialog" : "screen"}
          pulse={!active.veil}
        />
      )}
      <Balloon
        role="status"
        tone={onDark ? "inverse" : "default"}
        side={onDark ? "right" : "none"}
        className={cn("fixed", inDialog ? "z-[60]" : "z-50")}
        style={{ ...balloonPosition(rect, onDark), width: BALLOON_WIDTH }}
        action={{ label: active.veil ? "Entendi" : "Ocultar", onClick: dismiss }}
      >
        {active.balloon}
      </Balloon>
    </>
  );
}
