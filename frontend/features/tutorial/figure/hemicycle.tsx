import { motion } from "motion/react";
import { cn } from "@/shared/lib/utils";
import { seatPositions } from "./seats";
import { SPRING_SOFT, useInstantMotion } from "./motion-core";

export type SeatTone = "yours" | "others" | "fresh" | "empty" | "against" | "defector";

const SEAT: Record<SeatTone, string> = {
  yours: "fill-primary",
  others: "fill-muted-foreground/30",
  fresh: "fill-warning",
  empty: "fill-card stroke-input",
  against: "fill-card stroke-muted-foreground/60",
  defector: "fill-card stroke-destructive stroke-[1.8]",
};

/**
 * Plenário em meia-lua: as cadeiras vão da esquerda para a direita, com o traço na metade quando `divider`.
 * `colors` pinta a cadeira de mesmo índice com a cor do partido, por cima do tom.
 */
export function Hemicycle({
  seats,
  colors,
  divider = true,
}: {
  seats: readonly SeatTone[];
  colors?: readonly (string | undefined)[];
  divider?: boolean;
}) {
  const instant = useInstantMotion();
  const { points, radius } = seatPositions(seats.length);

  return (
    <svg aria-hidden viewBox="-105 -108 210 116" className="size-full min-h-0">
      {points.map((point, index) => (
        <motion.circle
          key={index}
          r={radius}
          className={cn("transition-[fill] duration-500 motion-reduce:transition-none", SEAT[seats[index] ?? "others"])}
          style={{ fill: colors?.[index] }}
          initial={false}
          animate={{ cx: point.x, cy: point.y }}
          transition={instant ? { duration: 0 } : SPRING_SOFT}
        />
      ))}
      {divider && (
        <line x1={0} x2={0} y1={-104} y2={-34} strokeDasharray="4 3" className="stroke-foreground stroke-[1.2]" />
      )}
    </svg>
  );
}
