import { useEffect, useEffectEvent, useState } from "react";
import { useLocation } from "react-router-dom";
import { Button } from "@/shared/components/ui/button";
import { Highlight, type HighlightRect } from "@/shared/components/ui/highlight";
import { dismissDone, hideWhere, useHighlightState } from "../lib/guided-highlight";
import { useGuidedSession, useGuidedSnapshot } from "../lib/guided-session";
import type { GuidedHighlight, GuidedObjective } from "../lib/script-types";

const TARGET_ATTRIBUTE = "data-guided-target";
const POLL_MS = 200;
const BALLOON_WIDTH = 272;
const BALLOON_HEIGHT = 120;
const GAP = 12;

const findTarget = (target: string) => document.querySelector<HTMLElement>(`[${TARGET_ATTRIBUTE}="${target}"]`);

const sameRect = (a: HighlightRect | null, b: HighlightRect | null) =>
  a === b || (!!a && !!b && a.x === b.x && a.y === b.y && a.width === b.width && a.height === b.height);

type Placed = { highlight: GuidedHighlight; rect: HighlightRect };

const samePlaced = (a: Placed | null, b: Placed | null) =>
  a === b || (!!a && !!b && a.highlight.target === b.highlight.target && sameRect(a.rect, b.rect));

/** Acha o destaque na tela e mede o alvo marcado; acompanha rolagem, redimensionamento e o alvo aparecendo depois. */
function usePlaced(find: () => GuidedHighlight | null, enabled: boolean) {
  const [placed, setPlaced] = useState<Placed | null>(null);
  const read = useEffectEvent(() => {
    const highlight = find();
    const bounds = highlight ? findTarget(highlight.target)?.getBoundingClientRect() : undefined;
    const next =
      highlight && bounds
        ? { highlight, rect: { x: bounds.left, y: bounds.top, width: bounds.width, height: bounds.height } }
        : null;
    setPlaced((previous) => (samePlaced(previous, next) ? previous : next));
  });

  useEffect(() => {
    if (!enabled) return;
    const timer = setInterval(read, POLL_MS);
    return () => clearInterval(timer);
  }, [enabled]);

  return enabled ? placed : null;
}

/** O primeiro ponteiro do objetivo cuja tela é a de agora e cujo alvo está na página. */
function resolvePointer(objective: GuidedObjective, pathname: string): GuidedHighlight | null {
  const pointer = objective.pointers.find(
    (candidate) => pathname.startsWith(candidate.screen) && findTarget(candidate.target) !== null,
  );
  return pointer ? { target: pointer.target, balloon: pointer.balloon, veil: false } : null;
}

/** Balão da próxima ação, abaixo do alvo ou acima quando falta espaço, sempre dentro da janela. */
function balloonPosition(rect: HighlightRect) {
  const below = rect.y + rect.height + GAP;
  const top = below + BALLOON_HEIGHT > window.innerHeight ? Math.max(GAP, rect.y - BALLOON_HEIGHT - GAP) : below;
  const left = Math.min(Math.max(GAP, rect.x), window.innerWidth - BALLOON_WIDTH - GAP);
  return { top, left };
}

/** O destaque do "Mostrar onde" e o do objetivo cumprido, desenhados sobre a tela inteira. */
export function GuidedHighlightLayer() {
  const guided = useGuidedSession();
  const snapshot = useGuidedSnapshot();
  const { shownObjective, dismissedDone } = useHighlightState();
  const { pathname } = useLocation();

  const objective: GuidedObjective | undefined = guided?.script.objectives[snapshot?.step ?? -1];
  const doneObjective = guided?.script.objectives.find((candidate) => candidate.id === snapshot?.notice?.objectiveId);

  // O destaque do objetivo cumprido vale enquanto o cartão verde está aberto e ninguém o dispensou
  const done = doneObjective?.onDone && !dismissedDone.includes(doneObjective.id) ? doneObjective.onDone : null;
  const wantsWhere = !!objective && shownObjective === objective.id && !snapshot?.notice;
  const placed = usePlaced(
    () => done ?? (wantsWhere ? resolvePointer(objective, pathname) : null),
    done !== null || wantsWhere,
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
  const { highlight: active, rect } = placed;

  const dismiss = () => (done && doneObjective ? dismissDone(doneObjective.id) : hideWhere());

  return (
    <>
      <Highlight
        key={`${active.target}:${pathname}`}
        rect={rect}
        variant={active.veil ? "veil" : "outline"}
        placement="screen"
        pulse={!active.veil}
      />
      <div
        role="status"
        className="fixed z-[60] flex flex-col gap-2 rounded-lg bg-foreground p-3 text-[13px] text-primary-foreground shadow-lg"
        style={{ ...balloonPosition(rect), width: BALLOON_WIDTH }}
      >
        <span>{active.balloon}</span>
        <Button size="sm" variant="inverse" className="self-end" onClick={dismiss}>
          {active.veil ? "Entendi" : "Ocultar"}
        </Button>
      </div>
    </>
  );
}
