import * as React from "react";
import { cn } from "@/shared/lib/utils";

/** Escada de preços: uma trilha vertical que liga os degraus do mais alto ao mais baixo; na ordem padrão o verde fica no alto e o vermelho embaixo, na invertida o contrário. */
function PriceLadder({
  className,
  variant = "default",
  ...props
}: React.ComponentProps<"div"> & { variant?: "default" | "inverted" }) {
  return (
    <div
      data-slot="price-ladder"
      data-variant={variant}
      className={cn(
        "relative grid gap-3 pl-6 before:absolute before:top-3 before:bottom-3 before:left-[5px] before:w-0.5 before:rounded-full before:bg-linear-to-b before:from-success before:via-border before:to-destructive data-[variant=inverted]:before:from-destructive data-[variant=inverted]:before:to-success",
        className,
      )}
      {...props}
    />
  );
}

/** Um degrau da escada, com a bolinha da cor do lado que ele protege. */
function PriceLadderStep({
  className,
  tone,
  ...props
}: React.ComponentProps<"div"> & { tone: "success" | "destructive" }) {
  return (
    <div
      data-slot="price-ladder-step"
      data-tone={tone}
      className={cn(
        "relative before:absolute before:top-2 before:-left-[23px] before:size-2.5 before:rounded-full before:ring-2 before:ring-card data-[tone=destructive]:before:bg-destructive data-[tone=success]:before:bg-success",
        className,
      )}
      {...props}
    />
  );
}

/** A linha de referência entre os degraus: o preço de hoje. */
function PriceLadderToday({ className, ...props }: React.ComponentProps<"div">) {
  return (
    <div
      data-slot="price-ladder-today"
      className={cn(
        "relative flex items-center gap-2 text-xs text-muted-foreground before:absolute before:-left-[21px] before:size-1.5 before:rounded-full before:bg-muted-foreground before:ring-2 before:ring-card after:h-px after:flex-1 after:border-t after:border-dashed after:border-border",
        className,
      )}
      {...props}
    />
  );
}

export { PriceLadder, PriceLadderStep, PriceLadderToday };
