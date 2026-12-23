import type { SVGProps } from "react";
import { cn } from "@/shared/lib/utils";

const KINDS = {
  axis: "fill-muted-foreground font-mono text-xs",
  label: "fill-secondary-foreground text-xs font-medium",
  strong: "fill-foreground text-xs font-semibold",
  value: "fill-foreground font-mono text-xs font-semibold",
  note: "fill-muted-foreground text-xs",
  title: "fill-foreground text-[13px] font-semibold",
  big: "fill-foreground font-mono text-base font-semibold",
  total: "fill-foreground font-mono text-xl font-semibold",
  huge: "fill-primary font-mono text-[26px] font-semibold",
} as const;

export type SvgTextKind = keyof typeof KINDS;

/** Texto dentro do SVG da figura. Com `halo`, o contorno da cor do fundo dá espaço próprio sobre a grade. */
export function SvgText({
  kind = "axis",
  halo = false,
  className,
  ...props
}: SVGProps<SVGTextElement> & { kind?: SvgTextKind; halo?: boolean }) {
  return (
    <text
      className={cn(KINDS[kind], halo && "stroke-background stroke-[5px] [paint-order:stroke]", className)}
      {...props}
    />
  );
}
