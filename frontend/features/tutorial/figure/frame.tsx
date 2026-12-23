import type { CSSProperties, ReactNode } from "react";
import { cn } from "@/shared/lib/utils";
import { StillProvider } from "./motion";
import { SWATCH, type Swatch } from "./tones";

/** Quadro da figura: ocupa o palco inteiro, com o título, o gráfico e a legenda em coluna. */
export function Frame({ still = false, children }: { still?: boolean; children: ReactNode }) {
  return (
    <StillProvider still={still}>
      <div className="absolute inset-0 flex flex-col gap-4 px-6 py-5">{children}</div>
    </StillProvider>
  );
}

export function Heading({ children }: { children: ReactNode }) {
  return <h4 className="text-[13px] font-semibold text-secondary-foreground">{children}</h4>;
}

/** Peça da figura que acende com o passo: apagada fica a 30% e volta suave. */
export function Part({
  lit = true,
  className,
  style,
  children,
}: {
  lit?: boolean | undefined;
  className?: string;
  style?: CSSProperties;
  children: ReactNode;
}) {
  return (
    <div
      className={cn("transition-opacity duration-300 motion-reduce:transition-none", !lit && "opacity-30", className)}
      style={style}
    >
      {children}
    </div>
  );
}

/** Legenda: um quadradinho da cor da peça (ou um traço, para as linhas tracejadas) e o que ela é. */
export function Legend({ items }: { items: readonly { swatch: Swatch | "dash"; label: string }[] }) {
  return (
    <ul className="flex flex-wrap gap-x-4 gap-y-1.5 text-xs text-secondary-foreground">
      {items.map((item) => (
        <li key={item.label} className="inline-flex items-center gap-1.5">
          {item.swatch === "dash" ? (
            <span className="w-3.5 shrink-0 border-t-2 border-dashed border-foreground" />
          ) : (
            <span className={cn("size-3 shrink-0 rounded-[3px]", SWATCH[item.swatch])} />
          )}
          {item.label}
        </li>
      ))}
    </ul>
  );
}
