import type { ReactNode } from "react";
import { cn } from "@/shared/lib/utils";
import { Part } from "./frame";

interface ReadoutItem {
  label: string;
  value: ReactNode;
  /** Leitura curta sob o número. */
  note?: string;
  tone?: "default" | "danger" | "success";
  lit?: boolean;
}

/** Números do trecho em cena, lado a lado: o rótulo, o valor e uma frase de leitura. */
export function Readout({ items }: { items: readonly ReadoutItem[] }) {
  return (
    <div className="grid gap-2" style={{ gridTemplateColumns: `repeat(${items.length}, minmax(0, 1fr))` }}>
      {items.map((item) => (
        <Part key={item.label} lit={item.lit} className="grid gap-0.5 rounded-lg border bg-card px-3 py-2">
          <span className="text-xs text-muted-foreground">{item.label}</span>
          <b
            className={cn(
              "font-mono text-[17px] font-semibold",
              item.tone === "danger" && "text-destructive",
              item.tone === "success" && "text-success",
            )}
          >
            {item.value}
          </b>
          {item.note && <span className="text-xs text-secondary-foreground">{item.note}</span>}
        </Part>
      ))}
    </div>
  );
}
