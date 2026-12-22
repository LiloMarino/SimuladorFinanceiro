import type { SVGProps } from "react";
import { cn } from "@/shared/lib/utils";

const KINDS = {
  axis: "fill-muted-foreground font-mono text-xs",
  label: "fill-secondary-foreground text-xs font-medium",
  strong: "fill-foreground text-xs font-semibold",
  value: "fill-foreground font-mono text-xs font-semibold",
} as const;

/** Texto dentro do SVG da figura. Com `halo`, o contorno da cor do fundo dá espaço próprio sobre a grade. */
export function SvgText({
  kind = "axis",
  halo = false,
  className,
  ...props
}: SVGProps<SVGTextElement> & { kind?: keyof typeof KINDS; halo?: boolean }) {
  return (
    <text
      className={cn(KINDS[kind], halo && "stroke-background stroke-[5px] [paint-order:stroke]", className)}
      {...props}
    />
  );
}
