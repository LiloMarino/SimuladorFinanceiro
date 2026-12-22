import { useEffect, useEffectEvent, useState } from "react";
import { motion } from "motion/react";
import { CircleCheck } from "lucide-react";
import { Highlight, HighlightVeil } from "@/shared/components/ui/highlight";
import { usePrefersReducedMotion } from "@/shared/hooks/usePrefersReducedMotion";
import { useStage } from "./stage-context";
import { measureOnce, measureRect, type Rect } from "./measure";
import { PIECE_SLIDE_S } from "./stage-piece";
import type { Finder } from "./targets";

const RETRY_MS = 300;
const RETRIES = 4;

// A peça termina de deslizar em PIECE_SLIDE_S; o alvo é medido logo depois, com a peça parada
const PIECE_STOPPED_MS = PIECE_SLIDE_S * 1000 + 50;
const CURSOR_MOVE_S = 0.7;
const CLICK_PULSE_S = 0.05;

/** Tempo, a partir da entrada do trecho, até o cursor chegar ao alvo: a peça para, o alvo é medido e o cursor anda. */
export const CURSOR_ARRIVAL_MS = PIECE_STOPPED_MS + CURSOR_MOVE_S * 1000;

type Fraction = readonly [number, number];

const CENTER: Fraction = [0.5, 0.5];

type Measured = Rect & {
  /** Alvo a que a medida pertence. */
  id: string;
  /** Ponto do alvo, como fração da largura e da altura, que vale para esta medida. */
  at: Fraction;
  /** O ponto está em outro lugar da peça que o da medida anterior. */
  moved: boolean;
};

type Placed = Rect & { at: Fraction };

const pointOf = (measured: Placed) => ({
  x: measured.x + measured.width * measured.at[0],
  y: measured.y + measured.height * measured.at[1],
});

const samePoint = (a: Placed, b: Placed) => {
  const [from, to] = [pointOf(a), pointOf(b)];
  return Math.abs(from.x - to.x) < 0.5 && Math.abs(from.y - to.y) < 0.5;
};

/**
 * Mede o elemento que o `finder` acha dentro da peça: uma medida por alvo, tirada quando a peça já parou
 * de deslizar, na posição final do layout. A medida carrega o `id` e o ponto (`at`) do alvo a que pertence;
 * sem alvo em cena, o resultado fica nulo e a peça segue sem destaque.
 */
function useTargetRect(finder: Finder, id: string, at: Fraction = CENTER) {
  const { root } = useStage();
  const [found, setFound] = useState<Measured | null>(null);

  const read = useEffectEvent((): Rect | null => (root.current ? measureRect(root.current, finder) : null));
  const pointAt = useEffectEvent(() => at);

  useEffect(
    () =>
      measureOnce(
        read,
        (rect) => {
          const next = { ...rect, id, at: pointAt() };
          setFound((previous) => ({ ...next, moved: !previous || !samePoint(previous, next) }));
        },
        PIECE_STOPPED_MS,
      ),
    [id],
  );

  return found;
}

interface CursorProps {
  finder: Finder;
  /** Identifica o alvo: o cursor volta a medir quando ele muda. */
  id: string;
  /** Ponto do alvo em que o cursor para, como fração da largura e da altura. */
  at?: readonly [number, number] | undefined;
  /** Pulso de clique ao chegar. */
  click?: boolean | undefined;
  /** De onde o cursor parte antes do primeiro alvo, em px a partir do canto da peça. */
  start?: { x: number; y: number };
}

const CURSOR_START = { x: 380, y: 24 };

/** Cursor do exemplo: desliza até o alvo medido no DOM real do palco. */
function Cursor({ finder, id, at, click = false, start = CURSOR_START }: CursorProps) {
  const rect = useTargetRect(finder, id, at);
  const reduced = usePrefersReducedMotion();
  // O cursor fica no ponto da última medida até a do novo alvo chegar
  const { x, y } = rect ? pointOf(rect) : start;

  return (
    <motion.div
      className="pointer-events-none absolute top-0 left-0 z-30"
      initial={{ x: start.x, y: start.y }}
      animate={{ x, y }}
      transition={{ duration: reduced ? 0 : CURSOR_MOVE_S, ease: "easeInOut" }}
    >
      {click && rect?.id === id && !reduced && (
        <motion.span
          key={id}
          className="absolute -top-3 -left-3 size-6 rounded-full bg-primary/40"
          initial={{ scale: 0.4, opacity: 0.9 }}
          animate={{ scale: 1.8, opacity: 0 }}
          transition={{ delay: rect.moved ? CURSOR_MOVE_S + CLICK_PULSE_S : CLICK_PULSE_S, duration: 0.5 }}
        />
      )}
      <svg width="22" height="22" viewBox="0 0 24 24" className="drop-shadow-[0_2px_3px_rgba(0,0,0,0.3)]">
        <path
          d="M5 3l14 7-6 2-2 6z"
          fill="var(--foreground)"
          stroke="var(--color-card)"
          strokeWidth="1.5"
          strokeLinejoin="round"
        />
      </svg>
    </motion.div>
  );
}

interface StageHighlightProps {
  finder: Finder;
  id: string;
  variant?: "ring" | "spotlight";
  className?: string;
  /** Segundo alvo aceso junto com o primeiro, sob o mesmo véu. */
  also?: Finder | undefined;
}

const NO_TARGET: Finder = () => null;

/** Destaque no alvo: faz o papel do foco e do mouse em cima, que o palco sem interação não tem. */
export function StageHighlight({ finder, id, variant, className, also }: StageHighlightProps) {
  const rect = useTargetRect(finder, id);
  const alsoRect = useTargetRect(also ?? NO_TARGET, `${id}:also`);
  // Só vale a medida do próprio alvo: a do alvo anterior some até a nova chegar
  if (!rect || rect.id !== id) return null;
  if (also && alsoRect?.id === `${id}:also`) {
    return (
      <>
        <HighlightVeil holes={[rect, alsoRect]} />
        <Highlight key={id} rect={rect} variant="focus" placement="stage" className={className ?? ""} />
        <Highlight key={`${id}:also`} rect={alsoRect} variant="focus" placement="stage" className={className ?? ""} />
      </>
    );
  }
  return <Highlight key={id} rect={rect} variant={variant} placement="stage" className={className ?? ""} />;
}

/** O que o cursor e o holofote apontam em um trecho da animação. */
export interface Target {
  id: string;
  finder: Finder;
  at?: readonly [number, number] | undefined;
  click?: boolean | undefined;
  /** Segundo alvo que o holofote acende junto com o primeiro. */
  also?: Finder | undefined;
  /** Holofote no alvo; o padrão é ligado. */
  spotlight?: boolean | undefined;
  /** Cursor no alvo; o padrão é ligado. */
  cursor?: boolean | undefined;
}

/** Holofote e cursor do trecho em cena, dentro da peça que contém o alvo. */
export function Guide({ target, beat }: { target: Target | undefined; beat: number }) {
  if (!target) return null;
  return (
    <>
      {target.spotlight !== false && (
        <StageHighlight variant="spotlight" finder={target.finder} id={target.id} also={target.also} />
      )}
      {target.cursor !== false && (
        <Cursor finder={target.finder} id={`${target.id}:${beat}`} at={target.at} click={target.click} />
      )}
    </>
  );
}

/** Tenta a ação até o alvo existir: ele pode ainda estar entrando em cena. */
function useWhenFound(finder: Finder, id: string, action: (element: HTMLElement) => void, delay: number) {
  const { root } = useStage();
  const run = useEffectEvent(action);
  const find = useEffectEvent(() => (root.current ? finder(root.current) : null));

  useEffect(() => {
    let timer: ReturnType<typeof setTimeout>;
    const attempt = (n: number) => {
      const element = find();
      if (element) run(element);
      else if (n < RETRIES) timer = setTimeout(() => attempt(n + 1), RETRY_MS);
    };
    timer = setTimeout(() => attempt(0), delay);
    return () => clearTimeout(timer);
  }, [id, delay]);
}

/** Escreve no campo pelo mesmo caminho do teclado: o React recebe um evento de input e a boleta reage. */
function setInputValue(input: HTMLInputElement, value: string) {
  // oxlint-disable-next-line typescript/unbound-method
  // O setter nativo roda com o input como `this`: é o valor que o React confere ao receber o evento
  // oxlint-disable-next-line typescript/unbound-method
  const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value")?.set;
  setter?.call(input, value);
  input.dispatchEvent(new Event("input", { bubbles: true }));
}

interface TypeIntoProps {
  finder: Finder;
  /** O texto que o campo mostra nesta cena. */
  text: string;
  /** Digita caractere a caractere em vez de escrever de uma vez. */
  typing: boolean;
  /** Espera antes de começar, em ms; `CURSOR_ARRIVAL_MS` começa quando o cursor chega ao campo. */
  delay?: number;
  /** Tempo entre um caractere e o seguinte, em ms. */
  interval?: number;
}

export function TypeInto({ finder, text, typing, delay = 0, interval = 350 }: TypeIntoProps) {
  const { root } = useStage();
  const reduced = usePrefersReducedMotion();
  const write = useEffectEvent((value: string) => {
    const element = root.current && finder(root.current);
    if (element instanceof HTMLInputElement && element.value !== value) setInputValue(element, value);
  });

  // Digitação: um caractere a cada `interval`; sem digitar, o campo recebe o texto inteiro assim que existe
  useEffect(() => {
    const timers: ReturnType<typeof setTimeout>[] = [];
    if (typing && !reduced) {
      for (let length = 1; length <= text.length; length++) {
        timers.push(setTimeout(() => write(text.slice(0, length)), delay + length * interval));
      }
    } else {
      for (let n = 0; n <= RETRIES; n++) timers.push(setTimeout(() => write(text), n * RETRY_MS));
    }
    return () => timers.forEach(clearTimeout);
  }, [text, typing, reduced, delay, interval]);

  return null;
}

interface PressWhenProps {
  finder: Finder;
  id: string;
  /** O botão ou o interruptor deve estar ligado nesta cena. */
  pressed: boolean;
  delay?: number;
}

/** Deixa o seletor ou o interruptor no estado da cena (`aria-pressed` ou `aria-checked`): clica só se ele ainda não está assim. */
export function PressWhen({ finder, id, pressed, delay = 0 }: PressWhenProps) {
  useWhenFound(
    finder,
    `${id}:${pressed}`,
    (element) => {
      const on = (element.getAttribute("aria-pressed") ?? element.getAttribute("aria-checked")) === "true";
      if (on !== pressed) element.click();
    },
    delay,
  );
  return null;
}

interface ClickWhenProps {
  finder: Finder;
  id: string;
  delay?: number;
}

/** Clica uma vez no elemento que o `finder` acha, depois de `delay`: o botão reage como no clique de verdade. */
export function ClickWhen({ finder, id, delay = 0 }: ClickWhenProps) {
  useWhenFound(finder, id, (element) => element.click(), delay);
  return null;
}

/** Aviso de compra feita, desenhado dentro do palco e fora do Toaster real. */
export function StageToast({ children }: { children: string }) {
  return (
    <motion.div
      className="absolute right-4 bottom-4 z-30 flex max-w-[260px] items-center gap-2.5 rounded-[10px] bg-toast px-3.5 py-3 text-[13px] text-toast-foreground shadow-lg"
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.35 }}
    >
      <CircleCheck className="size-4 shrink-0 text-toast-success" />
      {children}
    </motion.div>
  );
}
