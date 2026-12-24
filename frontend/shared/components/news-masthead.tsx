import { cn } from "@/shared/lib/utils";
import { displayShortDate } from "@/shared/lib/utils/display";

type NewsMastheadProps = {
  date: string;
  /** O que ocupa o lugar da data, à direita do título */
  children?: React.ReactNode;
  /** `wide`: o alto de uma edição de página larga */
  size?: "default" | "wide";
};

/** O título do jornal com a data da manchete, no alto do cartão, da janela e da edição do resultado. */
export function NewsMasthead({ date, children, size = "default" }: NewsMastheadProps) {
  return (
    <div
      className={cn(
        "flex justify-between gap-3 border-b-[3px] border-double border-foreground pt-2 pb-1.5",
        size === "wide" ? "mx-7 items-center" : "items-baseline px-3.5",
      )}
    >
      <b
        className={cn(
          "font-serif font-bold tracking-tight lining-nums",
          size === "wide" ? "text-[17px]" : "text-[15px]",
        )}
      >
        Diário do Pregão
      </b>
      {children ?? <span className="font-mono text-xs text-muted-foreground">{displayShortDate(date)}</span>}
    </div>
  );
}
