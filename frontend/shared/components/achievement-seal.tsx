import { CircleHelp, Lock } from "lucide-react";
import { motion } from "motion/react";
import { ACHIEVEMENT_ICONS } from "@/shared/lib/achievement-icons";
import { usePrefersReducedMotion } from "@/shared/hooks/usePrefersReducedMotion";
import { CATEGORY_COLORS, CATEGORY_INK } from "@/shared/lib/achievements";
import { cn } from "@/shared/lib/utils";
import type { AchievementCategory, AchievementIconName } from "@/types";

// Linha do tempo da entrada, em segundos: o anel fecha em RING_S e o selo é carimbado logo depois
const RING_START_S = 0.2;
const RING_S = 0.7;
const STAMP_S = 0.3;
const STAGGER_S = 0.12;
// O cadeado da conquista secreta gira, a partir da entrada do próprio selo, quando o anel está quase fechado
const LOCK_FLIP_OFFSET_S = 0.5;
const LOCK_FLIP_S = 0.22;
const ICON_FLIP_S = 0.3;

const SIZES = {
  lg: { box: "size-16", disc: "inset-1", ring: 4, icon: "size-[26px]", flip: 26 },
  sm: { box: "size-11", disc: "inset-[3px]", ring: 3, icon: "size-[18px]", flip: 18 },
  xs: { box: "size-[30px]", disc: "inset-[2.5px]", ring: 2.5, icon: "size-[14px]", flip: 14 },
} as const;

type AchievementSealProps = {
  icon: AchievementIconName;
  category: AchievementCategory;
  size?: keyof typeof SIZES;
  /** Desbloqueada: anel e ícone na cor da categoria. Bloqueada: anel cinza com o arco do progresso. Secreta: borda tracejada e interrogação */
  state?: "unlocked" | "locked" | "secret";
  /** Fração da meta já cumprida (0 a 1), desenhada como arco no anel da conquista bloqueada */
  progress?: number;
  /** Posição do selo numa pilha: cada um entra um pouco depois do anterior */
  order?: number;
  /** Conquista secreta recém-revelada: o selo chega com um cadeado que gira e mostra o ícone */
  reveal?: boolean;
  /** O selo entra com o anel se fechando e o carimbo; parado, ele já nasce desenhado */
  animated?: boolean;
  /** Selo empilhado sobre outro: um halo na cor do aviso separa os dois */
  stacked?: boolean;
  /** Nome acessível do selo; sem ele, o selo é decorativo */
  label?: string;
};

/** Selo redondo da conquista: anel e ícone na cor da categoria. O anel se fecha e o selo é carimbado na entrada. */
export function AchievementSeal({
  icon,
  category,
  size = "lg",
  state = "unlocked",
  progress = 0,
  order = 0,
  reveal = false,
  animated = true,
  stacked = false,
  label,
}: AchievementSealProps) {
  const reduced = usePrefersReducedMotion();
  const still = reduced || !animated;
  const Icon = state === "secret" ? CircleHelp : ACHIEVEMENT_ICONS[icon];
  const { box, disc, ring, icon: iconSize, flip } = SIZES[size];
  const delay = RING_START_S + order * STAGGER_S;
  const flipping = reveal && !still && state === "unlocked";
  // O anel é uma circunferência de raio 32 - ring/2, no viewBox de 64
  const radius = 32 - ring / 2;
  const color = state === "locked" ? CATEGORY_INK[category] : CATEGORY_COLORS[category];

  return (
    <motion.span
      role={label ? "img" : undefined}
      aria-label={label}
      aria-hidden={label ? undefined : true}
      className={cn(
        "relative grid shrink-0 place-items-center rounded-full",
        box,
        stacked && "shadow-[0_0_0_3px_var(--toast)]",
        state === "secret" && "border-[1.5px] border-dashed border-input bg-subtle",
      )}
      style={{ color }}
      initial={still ? false : { scale: 1.14 }}
      animate={{ scale: 1 }}
      transition={{ delay: delay + RING_S, duration: STAMP_S, ease: [0.22, 1, 0.36, 1] }}
    >
      {state === "secret" ? (
        <Icon className={cn("relative text-faint-foreground", iconSize)} />
      ) : (
        <>
          {/* Anel */}
          <svg viewBox="0 0 64 64" className="absolute inset-0 -rotate-90">
            <circle
              cx="32"
              cy="32"
              r={radius}
              fill="none"
              strokeWidth={ring}
              className={state === "locked" ? "stroke-border" : "stroke-white/8"}
            />
            {state === "unlocked" && (
              <motion.circle
                cx="32"
                cy="32"
                r={radius}
                fill="none"
                stroke="currentColor"
                strokeWidth={ring}
                initial={still ? false : { pathLength: 0 }}
                animate={{ pathLength: 1 }}
                transition={{ delay, duration: RING_S, ease: [0.4, 0, 0.2, 1] }}
              />
            )}
            {state === "locked" && progress > 0 && (
              <circle
                cx="32"
                cy="32"
                r={radius}
                fill="none"
                stroke="currentColor"
                strokeWidth={ring}
                strokeLinecap="round"
                pathLength={1}
                strokeDasharray={`${Math.min(progress, 1)} 1`}
              />
            )}
          </svg>

          {/* Disco e ícone */}
          <span
            className={cn(
              "absolute rounded-full",
              state === "locked"
                ? "bg-subtle"
                : "bg-[radial-gradient(100%_100%_at_50%_25%,color-mix(in_srgb,currentColor_24%,var(--toast-well-glow)),var(--toast-well))]",
              disc,
            )}
          />
          {flipping ? (
            <span className="relative z-10 block [perspective:200px]" style={{ width: flip, height: flip }}>
              <motion.span
                className="absolute inset-0 grid place-items-center"
                initial={{ rotateY: 0, opacity: 1 }}
                animate={{ rotateY: 90, opacity: 0 }}
                transition={{ delay: delay + LOCK_FLIP_OFFSET_S, duration: LOCK_FLIP_S, ease: "easeIn" }}
              >
                <Lock className={iconSize} />
              </motion.span>
              <motion.span
                className="absolute inset-0 grid place-items-center"
                initial={{ rotateY: -90, opacity: 0 }}
                animate={{ rotateY: 0, opacity: 1 }}
                transition={{ delay: delay + LOCK_FLIP_OFFSET_S + LOCK_FLIP_S, duration: ICON_FLIP_S, ease: "easeOut" }}
              >
                <Icon className={iconSize} />
              </motion.span>
            </span>
          ) : (
            <Icon className={cn("relative z-10", iconSize, state === "locked" && "text-faint-foreground")} />
          )}
        </>
      )}
    </motion.span>
  );
}
