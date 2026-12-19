import { useEffect, useEffectEvent, useState } from "react";
import { motion } from "motion/react";
import { CircleCheck } from "lucide-react";
import { cva, type VariantProps } from "class-variance-authority";
import { usePrefersReducedMotion } from "@/shared/hooks/usePrefersReducedMotion";
import { cn } from "@/shared/lib/utils";
import { useStage } from "./stage-context";
import { measureRect, type Rect } from "./measure";
import type { Finder } from "./targets";

const RETRY_MS = 300;
const RETRIES = 4;
const SETTLE_AGAIN_MS = 700;

/**
 * Mede o elemento que o `finder` acha dentro da peça. O alvo pode ainda estar entrando em cena:
 * a leitura espera `settle` ms e tenta de novo; sem alvo, o resultado fica nulo e a peça segue sem destaque.
 * A medida carrega o `id` do alvo a que pertence.
 */
function useTargetRect(finder: Finder, id: string, settle = 450) {
  const { root } = useStage();
  const [found, setFound] = useState<(Rect & { id: string }) | null>(null);

  const read = useEffectEvent((): Rect | null => (root.current ? measureRect(root.current, finder) : null));

  useEffect(() => {
    const timers: ReturnType<typeof setTimeout>[] = [];
    const attempt = (n: number) => {
      const rect = read();
      if (rect) {
        setFound({ ...rect, id });
        // Segunda leitura: o alvo pode ter terminado de assentar depois da primeira
        timers.push(setTimeout(() => setFound({ ...(read() ?? rect), id }), SETTLE_AGAIN_MS));
      } else if (n < RETRIES) timers.push(setTimeout(() => attempt(n + 1), RETRY_MS));
    };
    timers.push(setTimeout(() => attempt(0), settle));
    return () => timers.forEach(clearTimeout);
  }, [id, settle]);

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
  /** Espera até o alvo terminar de entrar em cena, em ms. */
  settle?: number | undefined;
}

const CURSOR_START = { x: 380, y: 24 };

/** Cursor do exemplo: desliza até o alvo medido no DOM real do palco. */
function Cursor({ finder, id, at = [0.5, 0.5], click = false, start = CURSOR_START, settle }: CursorProps) {
  const rect = useTargetRect(finder, id, settle);
  const reduced = usePrefersReducedMotion();
  const x = rect ? rect.x + rect.width * at[0] : start.x;
  const y = rect ? rect.y + rect.height * at[1] : start.y;

  return (
    <motion.div
      className="pointer-events-none absolute top-0 left-0 z-30"
      animate={{ x, y }}
      transition={{ duration: reduced ? 0 : 0.7, ease: "easeInOut" }}
    >
      {click && rect && !reduced && (
        <motion.span
          key={id}
          className="absolute -top-3 -left-3 size-6 rounded-full bg-primary/40"
          initial={{ scale: 0.4, opacity: 0.9 }}
          animate={{ scale: 1.8, opacity: 0 }}
          transition={{ delay: 0.75, duration: 0.5 }}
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

const highlightVariants = cva("pointer-events-none absolute z-20 rounded-lg", {
  variants: {
    variant: {
      ring: "ring-3 ring-primary/30",
      // Anel de 2 px no alvo e um véu claro sobre o resto do palco, que o `overflow` do palco recorta
      spotlight:
        "shadow-[0_0_0_2px_var(--color-primary),0_0_0_9999px_color-mix(in_oklab,var(--color-background)_40%,transparent)]",
    },
  },
  defaultVariants: { variant: "ring" },
});

// Folga entre o alvo e o anel do holofote, em px
const SPOTLIGHT_PAD = 4;

interface HighlightProps extends VariantProps<typeof highlightVariants> {
  finder: Finder;
  id: string;
  className?: string;
  settle?: number | undefined;
}

/** Destaque no alvo: faz o papel do foco e do mouse em cima, que o palco sem interação não tem. */
export function Highlight({ finder, id, variant, className, settle }: HighlightProps) {
  const rect = useTargetRect(finder, id, settle);
  // Só vale a medida do próprio alvo: a do alvo anterior some até a nova chegar
  if (!rect || rect.id !== id) return null;
  const pad = variant === "spotlight" ? SPOTLIGHT_PAD : 0;
  return (
    <motion.div
      key={id}
      className={cn(highlightVariants({ variant }), className)}
      style={{
        left: rect.x - pad,
        top: rect.y - pad,
        width: rect.width + pad * 2,
        height: rect.height + pad * 2,
      }}
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
    />
  );
}

/** O que o cursor e o holofote apontam em um trecho da animação. */
export interface Target {
  id: string;
  finder: Finder;
  at?: readonly [number, number] | undefined;
  click?: boolean | undefined;
  /** Espera até o alvo terminar de entrar em cena. */
  settle?: number | undefined;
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
        <Highlight variant="spotlight" finder={target.finder} id={target.id} settle={target.settle} />
      )}
      {target.cursor !== false && (
        <Cursor
          finder={target.finder}
          id={`${target.id}:${beat}`}
          at={target.at}
          click={target.click}
          settle={target.settle}
        />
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
  /** Espera antes de começar, para o cursor chegar ao campo. */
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
  /** O botão de alternância deve estar apertado nesta cena. */
  pressed: boolean;
  delay?: number;
}

/** Deixa o seletor no estado da cena: clica só se ele ainda não está assim. */
export function PressWhen({ finder, id, pressed, delay = 0 }: PressWhenProps) {
  useWhenFound(
    finder,
    `${id}:${pressed}`,
    (element) => {
      if ((element.getAttribute("aria-pressed") === "true") !== pressed) element.click();
    },
    delay,
  );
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
