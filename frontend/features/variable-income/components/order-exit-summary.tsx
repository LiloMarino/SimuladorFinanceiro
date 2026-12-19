import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import { Card, CardContent } from "@/shared/components/ui/card";
import { displayMoney } from "@/shared/lib/utils/display";
import type { OrderAction } from "@/types";
import { exitScenariosOf, type ExitScenario } from "../lib/order-exit";

type OrderExitSummaryProps = {
  action: OrderAction;
  quantity: number;
  targetPrice: number;
  protectionPrice: number;
  /** O preço médio da posição (na venda a descoberto, o preço médio da venda): o lucro e o prejuízo se medem contra ele */
  averagePrice: number;
};

const signedResult = (result: number) => `${result >= 0 ? "+" : "-"}${displayMoney(Math.abs(result))}`;

type ScenarioTileProps = {
  tone: "success" | "destructive";
  title: string;
  approximate?: boolean;
  scenario: ExitScenario;
};

/** Um desfecho do par: o total que entra no caixa e o ganho ou a perda sobre o preço médio. */
function ScenarioTile({ tone, title, approximate = false, scenario }: ScenarioTileProps) {
  const profit = scenario.result >= 0;
  return (
    <Card variant={tone === "success" ? "success-soft" : "destructive-soft"} size="sm">
      <CardContent>
        <div className="grid gap-0.5">
          <span className="text-xs text-muted-foreground">{title}</span>
          <b className="font-mono text-base font-semibold">
            {approximate && "~"}
            {displayMoney(scenario.total)}
          </b>
          <span className={`font-mono text-xs ${profit ? "text-success" : "text-destructive"}`}>
            {signedResult(scenario.result)} de {profit ? "lucro" : "prejuízo"}
          </span>
        </div>
      </CardContent>
    </Card>
  );
}

/** O que o par faz: a regra em uma frase e os dois desfechos, ambos sobre o preço médio da posição. */
export function OrderExitSummary({
  action,
  quantity,
  targetPrice,
  protectionPrice,
  averagePrice,
}: OrderExitSummaryProps) {
  const selling = action === "sell";
  const { target, protection } = exitScenariosOf(action, quantity, averagePrice, targetPrice, protectionPrice);
  return (
    <div className="grid gap-3">
      <Alert variant="muted" size="sm">
        <AlertDescription>
          {selling ? "Vende" : "Recompra"} a <b className="font-mono text-foreground">{displayMoney(targetPrice)}</b>;
          se {selling ? "cair" : "subir"} a <b className="font-mono text-foreground">{displayMoney(protectionPrice)}</b>
          , {selling ? "vende" : "recompra"} a mercado. Quando uma sai, a outra cancela.
        </AlertDescription>
      </Alert>
      <div className="grid grid-cols-2 gap-2">
        <ScenarioTile tone="success" title="Se o alvo executar" scenario={target} />
        <ScenarioTile tone="destructive" title="Se a proteção disparar" approximate scenario={protection} />
      </div>
      <p className="text-xs text-muted-foreground">
        Resultado bruto, antes de corretagem e IR, sobre o preço médio {selling ? "de" : "da venda,"}{" "}
        {displayMoney(averagePrice)}. A proteção {selling ? "vende" : "recompra"} a mercado: numa{" "}
        {selling ? "queda" : "alta"} forte, sai {selling ? "abaixo" : "acima"} de {displayMoney(protectionPrice)}.
      </p>
    </div>
  );
}
