import { ChevronDown, ListOrdered } from "lucide-react";
import { InfoHint } from "@/shared/components/info-hint";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Label } from "@/shared/components/ui/label";
import { Popover, PopoverContent, PopoverTrigger } from "@/shared/components/ui/popover";
import { Switch } from "@/shared/components/ui/switch";
import { displayMoney, displaySignedPercent } from "@/shared/lib/utils/display";
import { distanceOf, ORDER_LINE_STROKE, ORDER_LINE_TOKEN, type OrderLine } from "../../lib/order-lines";
import { LayerTrigger } from "../layer-trigger";

interface OrdersPanelProps {
  enabled: boolean;
  onEnabledChange: (enabled: boolean) => void;
  /** As linhas que a camada desenha: vazia com a camada desligada */
  lines: OrderLine[];
  todayPrice: number;
  /** Faixa de tela cheia (gatilho de camada) ou card (botão do seletor) */
  layer: boolean;
}

/** O traço da linha na cor dela, para casar a lista com o gráfico. */
function LineSwatch({ kind }: { kind: OrderLine["kind"] }) {
  const { dash, width } = ORDER_LINE_STROKE[kind];
  return (
    <svg width="22" height="8" aria-hidden="true" className="shrink-0">
      <line
        x1="0"
        x2="22"
        y1="4"
        y2="4"
        strokeWidth={width}
        strokeDasharray={dash.join(" ")}
        style={{ stroke: `var(${ORDER_LINE_TOKEN[kind]})` }}
      />
    </svg>
  );
}

/** A camada "Ordens e posição": o liga/desliga e a lista das linhas com o preço e a distância de hoje. */
export function OrdersPanel({ enabled, onEnabledChange, lines, todayPrice, layer }: OrdersPanelProps) {
  const sorted = [...lines].sort((a, b) => b.price - a.price);
  return (
    <Popover>
      {layer ? (
        <LayerTrigger icon={<ListOrdered />} name="Ordens e posição" count={lines.length} active={enabled} />
      ) : (
        <PopoverTrigger render={<Button variant="outline-toggle" size="sm" />}>
          <ListOrdered />
          Ordens e posição
          {lines.length > 0 && (
            <Badge variant="info" size="sm" numeric>
              {lines.length}
            </Badge>
          )}
          <ChevronDown />
        </PopoverTrigger>
      )}
      <PopoverContent align="end" variant="flush" className="max-h-[min(80vh,520px)] w-96">
        {/* Liga e desliga */}
        <div className="flex items-center gap-2 border-b px-3.5 py-3">
          <Label htmlFor="order-lines-layer">Mostrar no gráfico</Label>
          <InfoHint label="O que são as linhas das ordens">
            Cada ordem aberta e a sua posição nesta ação viram uma linha no preço em que valem.
          </InfoHint>
          <Switch
            id="order-lines-layer"
            size="sm"
            className="ml-auto"
            checked={enabled}
            onCheckedChange={onEnabledChange}
          />
        </div>

        {/* Lista das linhas */}
        <div className="min-h-0 overflow-y-auto pb-2">
          {!enabled ? (
            <p className="px-3.5 py-3 text-xs text-muted-foreground">
              Ligado, o gráfico marca o preço médio da posição e o preço de cada ordem aberta.
            </p>
          ) : sorted.length === 0 ? (
            <p className="px-3.5 py-3 text-xs text-muted-foreground">
              Você não tem ordem aberta nem posição nesta ação.
            </p>
          ) : (
            <ul>
              {sorted.map((line) => (
                <li key={line.key} className="flex items-center gap-2.5 px-3.5 py-2 text-sm">
                  <LineSwatch kind={line.kind} />
                  <span className="min-w-0 flex-1 truncate">{line.name}</span>
                  <span className="tabular-nums">{displayMoney(line.price)}</span>
                  <span className="w-14 text-right text-xs text-muted-foreground tabular-nums">
                    {displaySignedPercent(distanceOf(line.price, todayPrice), 1)}
                  </span>
                </li>
              ))}
            </ul>
          )}
        </div>

        {/* Rodapé */}
        <p className="border-t px-3.5 py-2.5 text-xs text-muted-foreground">
          As linhas são só para ver. Cancelar e mudar ficam em Suas ordens.
        </p>
      </PopoverContent>
    </Popover>
  );
}
