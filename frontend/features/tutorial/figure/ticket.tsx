import type { ReactNode } from "react";
import { cn } from "@/shared/lib/utils";

/** Cartão de uma ordem na lateral do gráfico: o nome dela, os campos e o estado em que está. */
export function Ticket({
  title,
  rows,
  status,
  done = false,
  dimmed = false,
  children,
}: {
  title: string;
  rows: readonly (readonly [label: string, value: string])[];
  status?: string | undefined;
  done?: boolean;
  dimmed?: boolean;
  children?: ReactNode;
}) {
  return (
    <div
      className={cn(
        "grid w-full gap-1 rounded-lg border bg-card px-2.5 py-2 text-xs transition-opacity duration-300",
        dimmed && "opacity-40",
      )}
    >
      <b className="font-semibold">{title}</b>
      {rows.map(([label, value]) => (
        <span key={label} className="flex justify-between gap-2">
          {label && <span className="text-muted-foreground">{label}</span>}
          <span className="font-mono font-semibold">{value}</span>
        </span>
      ))}
      {status && <span className={cn("font-semibold", done ? "text-success" : "text-primary")}>{status}</span>}
      {children}
    </div>
  );
}
