import type { ReactNode } from "react";
import { Clock } from "lucide-react";
import { Label } from "@/shared/components/ui/label";
import { Switch } from "@/shared/components/ui/switch";
import { TableCell } from "@/shared/components/ui/table";
import { displayDayMonth, displayMoney, displayQuantity } from "@/shared/lib/utils/display";
import type { PortfolioState } from "@/types";
import { useSetPositionLending } from "../hooks/mutations/useSetPositionLending";
import { lendingCellOf } from "../lib/lending-cell";

type StockPosition = PortfolioState["variable_income"][number];

/** Duas linhas: a primeira com o marcador (chave, relógio ou traço) e o estado; a segunda com o efeito. */
function CellLines({ lead, title, detail }: { lead: ReactNode; title: ReactNode; detail: ReactNode }) {
  return (
    <div className="grid min-w-[150px] grid-cols-[24px_1fr] items-center gap-x-2 gap-y-px">
      <span className="grid place-items-center text-faint-foreground">{lead}</span>
      {title}
      <span className="col-start-2 text-xs text-muted-foreground">{detail}</span>
    </div>
  );
}

const monthlyIncomeText = (value: string) => (
  <>
    rende <span className="font-mono">{displayMoney(value)}</span>/mês
  </>
);

/** A célula Empréstimo: a chave empresta e, desligada numa emprestada, pede a devolução. */
export function PositionLendingCell({ position }: { position: StockPosition }) {
  const setLending = useSetPositionLending(position.ticker);
  const state = lendingCellOf(position);
  const switchId = `lending-${position.ticker}`;

  return (
    // A chave age sozinha: a linha inteira abre a negociação
    <TableCell onClick={(event) => event.stopPropagation()}>
      {state.kind === "available" && (
        <CellLines
          lead={
            <Switch
              id={switchId}
              size="sm"
              checked={false}
              disabled={setLending.isPending}
              onCheckedChange={() => setLending.mutate({ lent: true })}
            />
          }
          title={<Label htmlFor={switchId}>Emprestar</Label>}
          detail={monthlyIncomeText(state.monthlyIncome)}
        />
      )}
      {state.kind === "lent" && (
        <CellLines
          lead={
            <Switch
              size="sm"
              checked
              aria-label={`Pedir a devolução das ações de ${position.ticker}`}
              disabled={setLending.isPending}
              onCheckedChange={() => setLending.mutate({ lent: false })}
            />
          }
          title={<span className="text-sm font-semibold text-info">{displayQuantity(state.lent)} emprestadas</span>}
          detail={monthlyIncomeText(state.monthlyIncome)}
        />
      )}
      {state.kind === "returning" && (
        <CellLines
          lead={<Clock className="size-4 text-muted-foreground" aria-hidden="true" />}
          title={<span className="text-sm font-medium">Devolução pedida</span>}
          detail={`pode vender em ${displayDayMonth(state.returnOn)}`}
        />
      )}
      {state.kind === "reserved" && (
        <CellLines
          lead="—"
          title={<span className="text-sm font-medium text-muted-foreground">Sem ações livres</span>}
          detail={`${displayQuantity(state.reserved)} na ordem de venda`}
        />
      )}
      {state.kind === "leveraged" && (
        <CellLines
          lead="—"
          title={<span className="text-sm font-medium text-muted-foreground">Não se empresta</span>}
          detail={state.side === "short" ? "venda a descoberto" : "comprada com margem"}
        />
      )}
      {state.kind === "unsupported" && <span className="text-faint-foreground">—</span>}
    </TableCell>
  );
}
