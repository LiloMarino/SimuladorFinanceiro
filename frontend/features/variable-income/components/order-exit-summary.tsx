import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import { Card, CardContent } from "@/shared/components/ui/card";
import { displayMoney } from "@/shared/lib/utils/display";
import { exitScenariosOf, type ExitScenario } from "../lib/order-exit";

type OrderExitSummaryProps = {
  quantity: number;
  targetPrice: number;
  protectionPrice: number;
  /** O preço médio da posição: o lucro e o prejuízo se medem contra ele */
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
export function OrderExitSummary({ quantity, targetPrice, protectionPrice, averagePrice }: OrderExitSummaryProps) {
  const { target, protection } = exitScenariosOf(quantity, averagePrice, targetPrice, protectionPrice);
  return (
    <div className="grid gap-3">
      <Alert variant="muted" size="sm">
        <AlertDescription>
          Vende a <b className="font-mono text-foreground">{displayMoney(targetPrice)}</b>; se cair a{" "}
          <b className="font-mono text-foreground">{displayMoney(protectionPrice)}</b>, vende a mercado. Quando uma sai,
          a outra cancela.
        </AlertDescription>
      </Alert>
      <div className="grid grid-cols-2 gap-2">
        <ScenarioTile tone="success" title="Se o alvo executar" scenario={target} />
        <ScenarioTile tone="destructive" title="Se a proteção disparar" approximate scenario={protection} />
      </div>
      <p className="text-xs text-muted-foreground">
        Sobre o preço médio de {displayMoney(averagePrice)}. A proteção vende a mercado: numa queda forte, sai abaixo de{" "}
        {displayMoney(protectionPrice)}.
      </p>
    </div>
  );
}
