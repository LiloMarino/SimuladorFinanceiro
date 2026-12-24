import { ChevronRight } from "lucide-react";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { cn } from "@/shared/lib/utils";
import { displayMoneyLarge, displayNumber } from "@/shared/lib/utils/display";
import type { GovernmentMeasure } from "@/types";
import { shareLabel } from "../../lib/budget";

type MeasureSummaryProps = {
  measure: GovernmentMeasure;
  /** Abre a votação pela linha inteira; ausente na medida sem votação a mostrar */
  onOpen: (() => void) | undefined;
};

/** O título e o que a medida faz nas contas, por ano, e na inflação. */
export function MeasureSummary({ measure, onOpen }: MeasureSummaryProps) {
  const amount = Number(measure.budget_amount);
  const inflation = Number(measure.inflation_effect);
  const moves = Math.abs(inflation) >= 0.005;
  const points = displayNumber(Math.abs(inflation));

  return (
    <div className="grid min-w-0 gap-1">
      <div className="flex flex-wrap items-center gap-x-2 gap-y-1">
        {onOpen ? (
          <span>
            <Button variant="row-title" onClick={onOpen}>
              {measure.title}
              <ChevronRight />
            </Button>
          </span>
        ) : (
          <b className="text-[15px] font-semibold">{measure.title}</b>
        )}
        {measure.fulfills_promise && (
          <Badge variant="info" size="sm">
            cumpre a promessa
          </Badge>
        )}
      </div>
      <div className="flex flex-wrap gap-x-3.5 gap-y-0.5 text-[13px] text-secondary-foreground">
        {amount === 0 ? (
          <span>Não mexe nas contas</span>
        ) : (
          <span>
            {amount < 0 ? "Custa ao governo" : "Rende ao governo"}{" "}
            <b className={cn("font-semibold", amount < 0 ? "text-destructive" : "text-success")}>
              {displayMoneyLarge(Math.abs(amount))} por ano
            </b>{" "}
            ({shareLabel(Math.abs(Number(measure.budget_effect)))} do PIB)
          </span>
        )}
        {moves ? (
          <span>
            {inflation > 0 ? "Soma " : "Tira "}
            <b className={cn("font-semibold", inflation > 0 ? "text-destructive" : "text-success")}>{points} ponto</b>
            {inflation > 0 ? " à inflação" : " da inflação"}
          </span>
        ) : (
          <span>Não mexe na inflação</span>
        )}
      </div>
    </div>
  );
}
