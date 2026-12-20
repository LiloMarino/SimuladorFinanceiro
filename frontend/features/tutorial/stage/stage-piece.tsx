import { useEffect, useEffectEvent, useLayoutEffect, useRef, useState, type ReactNode } from "react";
import { motion } from "motion/react";
import { TrendingUp, type LucideIcon } from "lucide-react";
import { usePrefersReducedMotion } from "@/shared/hooks/usePrefersReducedMotion";
import { cn } from "@/shared/lib/utils";
import { PATH_BAND, placePiece, type Placement } from "./placement";
import { StageContext } from "./stage-context";
import { measureRect } from "./measure";
import type { Finder } from "./targets";

/** Duração do deslizar da peça entre dois alvos, em segundos. */
export const PIECE_SLIDE_S = 0.7;

// Reposicionamentos depois da entrada em cena: o conteúdo da peça (prévia, linhas) termina de assentar
const SETTLE_REPLACE_MS = [450, 1100];

interface StagePieceProps {
  /** A peça em cena; as outras ficam montadas e invisíveis, com o que foi digitado nelas. */
  active: boolean;
  /** Caminho de telas até a peça, mostrado no topo do palco; a peça sem caminho aparece sem o rótulo. */
  path?: readonly string[];
  icon?: LucideIcon;
  /** Alvo que a peça mantém à vista quando não cabe inteira. */
  focus: Finder | null;
  /** Largura da peça. */
  className: string;
  children: ReactNode;
}

type PlacementState = Placement & { instant: boolean };

/** Uma tela do exemplo em tamanho real: centrada quando cabe, subindo até o alvo quando não cabe. */
export function StagePiece({
  active,
  path = [],
  icon: Icon = TrendingUp,
  focus,
  className,
  children,
}: StagePieceProps) {
  const frame = useRef<HTMLDivElement>(null);
  const piece = useRef<HTMLDivElement>(null);
  const reduced = usePrefersReducedMotion();
  const [placement, setPlacement] = useState<PlacementState>({ top: PATH_BAND, fits: true, instant: true });

  const place = useEffectEvent((instant: boolean) => {
    if (!frame.current || !piece.current) return;
    const target = focus ? measureRect(piece.current, focus) : null;
    const next = placePiece({
      stageHeight: frame.current.clientHeight,
      pieceHeight: piece.current.offsetHeight,
      targetY: target ? target.y + target.height / 2 : null,
    });
    setPlacement((current) =>
      current.top === next.top && current.fits === next.fits ? current : { ...next, instant },
    );
  });

  // A peça entra já na posição final: o deslocamento só anima entre alvos da mesma peça
  useLayoutEffect(() => {
    if (active) place(true);
  }, [active]);

  // O conteúdo termina de assentar e o alvo da cena muda: a posição acompanha
  useEffect(() => {
    if (!active) return;
    place(false);
    const timers = SETTLE_REPLACE_MS.map((ms) => setTimeout(() => place(false), ms));
    return () => timers.forEach(clearTimeout);
  }, [active, focus]);

  // O tamanho do palco ou da peça mudou
  useEffect(() => {
    if (!frame.current || !piece.current) return;
    const observer = new ResizeObserver(() => {
      if (active) place(true);
    });
    observer.observe(frame.current);
    observer.observe(piece.current);
    return () => observer.disconnect();
  }, [active]);

  const jump = placement.instant || reduced;

  return (
    <div ref={frame} className="pointer-events-none absolute inset-0">
      <motion.div
        ref={piece}
        className={cn("absolute top-0 left-1/2", className)}
        style={{ x: "-50%" }}
        initial={false}
        animate={{ y: placement.top, opacity: active ? 1 : 0 }}
        transition={{
          y: jump ? { duration: 0 } : { duration: PIECE_SLIDE_S, ease: [0.16, 1, 0.3, 1] },
          opacity: { duration: reduced ? 0 : 0.2 },
        }}
      >
        <StageContext.Provider value={{ root: piece }}>{children}</StageContext.Provider>
      </motion.div>

      {/* Caminho da peça */}
      <div
        className={cn(
          "absolute inset-x-0 top-0 z-10 flex h-11 items-center gap-2 bg-background px-5 text-[13px] text-muted-foreground transition-opacity duration-200",
          active ? "opacity-100" : "opacity-0",
        )}
      >
        <Icon className="size-4 shrink-0" />
        {path.map((part, index) => (
          <span key={part} className="flex items-center gap-2">
            {index > 0 && <span aria-hidden>›</span>}
            <span className={cn(index === path.length - 1 && "font-medium text-foreground")}>{part}</span>
          </span>
        ))}
      </div>

      {/* Esmaecido de cima e de baixo, onde a peça passa da borda do palco */}
      {active && placement.top < PATH_BAND && (
        <div className="absolute inset-x-0 top-11 z-10 h-6 bg-linear-to-b from-background to-transparent" />
      )}
      {active && !placement.fits && (
        <div className="absolute inset-x-0 bottom-0 z-10 h-16 bg-linear-to-t from-background to-transparent" />
      )}
    </div>
  );
}
