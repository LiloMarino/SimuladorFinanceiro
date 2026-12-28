import { cva } from "class-variance-authority";

export const collapsibleTriggerVariants = cva(
  "flex w-full items-center gap-2 rounded-md text-left transition-colors outline-none focus-visible:ring-[3px] focus-visible:ring-ring/50 [&_svg]:pointer-events-none [&_svg]:shrink-0 [&_svg]:transition-transform",
  {
    variants: {
      variant: {
        default:
          "justify-between text-[13px] font-medium text-muted-foreground hover:text-foreground data-panel-open:[&_svg]:rotate-180",
        // A escolha de agora numa caixa que abre para comparar: a última seta vira com a caixa aberta
        field:
          "rounded-lg border border-input bg-card px-3 py-2.5 text-sm text-foreground hover:bg-subtle data-panel-open:[&>svg:last-child]:rotate-180",
        // Linha de uma lista que abre: a seta vem antes do título e aponta para baixo com a linha aberta
        row: "py-3 text-sm font-semibold text-foreground hover:text-info data-panel-open:[&_svg]:rotate-90 [&_svg]:size-4",
      },
    },
    defaultVariants: {
      variant: "default",
    },
  },
);
