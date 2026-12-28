import { DisabledHint } from "@/shared/components/disabled-hint";
import { Button } from "@/shared/components/ui/button";
import { Spinner } from "@/shared/components/ui/spinner";
import { cn } from "@/shared/lib/utils";

type SaveBarProps = {
  label: string;
  /** Por que ainda não dá para salvar; nulo quando dá */
  reason: string | null;
  pending: boolean;
  onSave: () => void;
  /** A partir de quando a mudança vale */
  effect?: string;
  /** Botão da largura da coluna, com o texto embaixo: para colunas estreitas */
  stacked?: boolean;
};

/** O botão que grava uma alavanca, com o motivo quando está travado. */
export function SaveBar({
  label,
  reason,
  pending,
  onSave,
  effect = "Vale a partir do próximo pregão.",
  stacked = false,
}: SaveBarProps) {
  return (
    <div className={cn(stacked ? "grid justify-items-center gap-2 text-center" : "flex flex-wrap items-center gap-3")}>
      <DisabledHint reason={reason} {...(stacked ? { className: "w-full" } : {})}>
        <Button
          variant="bank"
          className={cn(stacked && "w-full")}
          disabled={reason !== null || pending}
          onClick={onSave}
        >
          {pending && <Spinner />}
          {label}
        </Button>
      </DisabledHint>
      <span className="text-xs text-muted-foreground">{effect}</span>
      {reason !== null && (
        <span role="status" className="text-xs font-medium text-destructive">
          {reason}
        </span>
      )}
    </div>
  );
}
