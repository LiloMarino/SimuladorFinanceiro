import { motion } from "motion/react";
import { cn } from "@/shared/lib/utils";
import { seatPositions } from "./seats";
import { SPRING_SOFT, useInstantMotion } from "./motion-core";

export type SeatTone = "yours" | "others" | "fresh";

const SEAT: Record<SeatTone, string> = {
  yours: "fill-primary",
  others: "fill-muted-foreground/30",
  fresh: "fill-warning",
};

/** Plenário em meia-lua: uma cadeira por lote de cotas, da esquerda para a direita, com o traço na metade. */
export function Hemicycle({ seats }: { seats: readonly SeatTone[] }) {
  const instant = useInstantMotion();
  const { points, radius } = seatPositions(seats.length);

  return (
    <svg aria-hidden viewBox="-105 -108 210 116" className="size-full min-h-0">
      {points.map((point, index) => (
        <motion.circle
          key={index}
          r={radius}
          className={cn("transition-[fill] duration-500 motion-reduce:transition-none", SEAT[seats[index] ?? "others"])}
          initial={false}
          animate={{ cx: point.x, cy: point.y }}
          transition={instant ? { duration: 0 } : SPRING_SOFT}
        />
      ))}
      <line x1={0} x2={0} y1={-104} y2={-34} strokeDasharray="4 3" className="stroke-foreground stroke-[1.2]" />
    </svg>
  );
}
