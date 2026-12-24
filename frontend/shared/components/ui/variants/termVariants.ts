import { cva } from "class-variance-authority";

/** O termo sublinhado em pontilhado no meio do texto: `card` abre um cartão sobre ele, `link` leva a outro lugar. */
export const termVariants = cva(
  "underline decoration-faint-foreground decoration-dotted underline-offset-3 outline-none focus-visible:ring-3 focus-visible:ring-ring/50",
  { variants: { opens: { card: "cursor-help", link: "cursor-pointer" } } },
);
