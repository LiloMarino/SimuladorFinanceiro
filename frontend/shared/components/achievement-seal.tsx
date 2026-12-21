import { Lock } from "lucide-react";
import { motion } from "motion/react";
import { ACHIEVEMENT_ICONS } from "@/shared/lib/achievement-icons";
import { usePrefersReducedMotion } from "@/shared/hooks/usePrefersReducedMotion";
import { CATEGORY_COLORS } from "@/shared/lib/achievements";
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
  sm: { box: "size-11 shadow-[0_0_0_3px_var(--toast)]", disc: "inset-[3px]", ring: 3, icon: "size-[18px]", flip: 18 },
} as const;

type AchievementSealProps = {
  icon: AchievementIconName;
  category: AchievementCategory;
  size?: "lg" | "sm";
  /** Posição do selo numa pilha: cada um entra um pouco depois do anterior */
  order?: number;
  /** Conquista secreta recém-revelada: o selo chega com um cadeado que gira e mostra o ícone */
  reveal?: boolean;
};

/** Selo redondo da conquista: anel e ícone na cor da categoria. O anel se fecha e o selo é carimbado na entrada. */
export function AchievementSeal({ icon, category, size = "lg", order = 0, reveal = false }: AchievementSealProps) {
  const reduced = usePrefersReducedMotion();
  const Icon = ACHIEVEMENT_ICONS[icon];
  const { box, disc, ring, icon: iconSize, flip } = SIZES[size];
  const delay = RING_START_S + order * STAGGER_S;
  const flipping = reveal && !reduced;
  // O anel é uma circunferência de raio 32 - ring/2, no viewBox de 64
  const radius = 32 - ring / 2;

  return (
    <motion.span
      aria-hidden="true"
      className={cn("relative grid shrink-0 place-items-center rounded-full", box)}
      style={{ color: CATEGORY_COLORS[category] }}
      initial={reduced ? false : { scale: 1.14 }}
      animate={{ scale: 1 }}
      transition={{ delay: delay + RING_S, duration: STAMP_S, ease: [0.22, 1, 0.36, 1] }}
    >
      {/* Anel */}
      <svg viewBox="0 0 64 64" className="absolute inset-0 -rotate-90">
        <circle cx="32" cy="32" r={radius} fill="none" strokeWidth={ring} className="stroke-white/8" />
        <motion.circle
          cx="32"
          cy="32"
          r={radius}
          fill="none"
          stroke="currentColor"
          strokeWidth={ring}
          initial={reduced ? false : { pathLength: 0 }}
          animate={{ pathLength: 1 }}
          transition={{ delay, duration: RING_S, ease: [0.4, 0, 0.2, 1] }}
        />
      </svg>

      {/* Disco e ícone */}
      <span
        className={cn(
          "absolute rounded-full bg-[radial-gradient(100%_100%_at_50%_25%,color-mix(in_srgb,currentColor_24%,var(--toast-well-glow)),var(--toast-well))]",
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
        <Icon className={cn("relative z-10", iconSize)} />
      )}
    </motion.span>
  );
}
