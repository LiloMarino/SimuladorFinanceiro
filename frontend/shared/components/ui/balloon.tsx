import type * as React from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { Button } from "@/shared/components/ui/button";
import { cn } from "@/shared/lib/utils";

const balloonVariants = cva("flex flex-col gap-2 rounded-lg p-3 text-[13px] shadow-lg", {
  variants: {
    tone: {
      default: "bg-foreground text-primary-foreground",
      // Claro, para o que fala de um alvo sobre fundo escuro (barra lateral)
      inverse: "border border-border bg-card text-card-foreground",
    },
    // O lado do alvo em que o balão fica, quando uma seta o aponta
    side: {
      none: "",
      // À direita do alvo; `--arrow-y` leva a seta à altura do centro dele
      right:
        "before:absolute before:-left-1.5 before:top-(--arrow-y,50%) before:size-3 before:-translate-y-1/2 before:rotate-45 before:bg-inherit",
    },
  },
  compoundVariants: [{ tone: "inverse", side: "right", class: "before:border-b before:border-l before:border-border" }],
  defaultVariants: { tone: "default", side: "none" },
});

type BalloonProps = React.ComponentProps<"div"> &
  VariantProps<typeof balloonVariants> & {
    /** O botão sob o texto; o tom do balão escolhe a variante dele */
    action?: { label: string; onClick: () => void };
  };

/** Balão de ajuda ancorado num alvo: o texto e, quando há o que dispensar, o botão. */
export function Balloon({ tone = "default", side, action, className, children, ...props }: BalloonProps) {
  return (
    <div data-slot="balloon" className={cn(balloonVariants({ tone, side }), className)} {...props}>
      <span>{children}</span>
      {action && (
        <Button
          size="sm"
          variant={tone === "inverse" ? "secondary" : "inverse"}
          className="self-end"
          onClick={action.onClick}
        >
          {action.label}
        </Button>
      )}
    </div>
  );
}
