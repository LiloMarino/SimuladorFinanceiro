import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { InfoHint } from "@/shared/components/info-hint";
import { Label } from "@/shared/components/ui/label";
import { Switch } from "@/shared/components/ui/switch";
import { displayQuantity } from "@/shared/lib/utils/display";
import type { Position } from "@/types";
import { useSetPositionLending } from "../hooks/mutations/useSetPositionLending";
import { lendingDescription } from "../lib/lending-text";

type PositionLendingProps = {
  ticker: Position["ticker"];
  lending: NonNullable<Position["lending"]>;
  incomeRate: string;
};

/** O empréstimo das ações da posição: emprestar, as ações emprestadas com o pedido de devolução e o aviso de que ela volta. */
export function PositionLending({ ticker, lending, incomeRate }: PositionLendingProps) {
  const setLending = useSetPositionLending(ticker);
  const hint = <InfoHint label="Como funciona o empréstimo das ações">{lendingDescription(incomeRate)}</InfoHint>;

  // A linha inteira abre a negociação: o controle age sozinho
  return (
    <div
      role="presentation"
      className="flex flex-wrap items-center gap-1.5"
      onClick={(event) => event.stopPropagation()}
    >
      {!lending.enabled && (
        <>
          <Switch
            id={`lending-${ticker}`}
            size="sm"
            checked={false}
            disabled={setLending.isPending}
            onCheckedChange={() => setLending.mutate({ lent: true })}
          />
          <Label htmlFor={`lending-${ticker}`}>Emprestar</Label>
          {hint}
        </>
      )}
      {lending.enabled && (
        <>
          <Badge variant="info" size="sm">
            {displayQuantity(lending.lent)} emprestadas
          </Badge>
          {lending.return_on === null ? (
            <Button
              variant="outline"
              size="xs"
              disabled={setLending.isPending}
              onClick={() => setLending.mutate({ lent: false })}
            >
              Pedir devolução
            </Button>
          ) : (
            <Badge variant="warning" size="sm">
              volta amanhã
            </Badge>
          )}
          {hint}
        </>
      )}
    </div>
  );
}
