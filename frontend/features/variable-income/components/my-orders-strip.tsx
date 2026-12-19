import { Link } from "react-router-dom";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Progress } from "@/shared/components/ui/progress";
import { displayMoney, displayQuantity } from "@/shared/lib/utils/display";
import type { Order } from "@/types";
import { displayDayMonth } from "../lib/order-book";
import { OCO_LABEL, ORDER_KIND_LABEL } from "@/shared/lib/order-kind";
import { attachedLegText, myOrderEntriesOf } from "../lib/order-exit";
import { triggerSentence } from "../lib/order-trigger";
import { hasTrigger } from "@/shared/lib/order-kind";
import { OrderOwnerBadge } from "./order-owner-badge";

type MyOrdersStripProps = {
  orders: Order[];
  ticker: string;
  /** Melhor compra do livro, a régua do "quanto falta" das compras limitadas */
  bestBuy: number | undefined;
  /** Com a estratégia automática ligada só ela cancela */
  automatic: boolean;
  cancelling: boolean;
  onCancel: (order: Order) => void;
};

/** O que já executou da ordem: tamanho menos o que falta. */
const executedQuantity = (order: Order) => Number(order.size) - Number(order.remaining);

function MyOrder({
  order,
  bestBuy,
  automatic,
  cancelling,
  onCancel,
}: Omit<MyOrdersStripProps, "orders"> & { order: Order }) {
  const partial = order.status === "partial";
  const gap =
    order.order_type === "limit" && order.action === "buy" && order.limit_price !== null && bestBuy !== undefined
      ? bestBuy - order.limit_price
      : 0;
  const trigger =
    hasTrigger(order.order_type) && order.trigger_price !== null && order.trigger_direction !== null
      ? triggerSentence(order.action, order.trigger_direction, order.trigger_price)
      : null;

  return (
    <li data-book-row className="grid gap-1 px-3 py-2">
      <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
        <OrderOwnerBadge order={order} />
        <span className="text-[13px] font-medium">
          {order.player_nickname} <span className="font-normal text-muted-foreground">(você)</span>
        </span>
        <Badge variant={order.action === "buy" ? "success" : "destructive"}>
          {order.action === "buy" ? "Compra" : "Venda"}
        </Badge>
        <span className="font-mono text-[13px]">
          {displayQuantity(order.size)}{" "}
          {order.limit_price === null ? "a mercado" : `a ${displayMoney(order.limit_price)}`}
        </span>
        <span className="text-xs text-muted-foreground">
          {ORDER_KIND_LABEL[order.order_type]} · desde {displayDayMonth(order.placed_on)}
        </span>
        {partial && (
          <span className="flex items-center gap-2 text-xs text-warning">
            <Progress
              value={(executedQuantity(order) / Number(order.size)) * 100}
              size="sm"
              indicatorTone="warning"
              className="w-[60px] flex-nowrap"
              aria-label="Quanto da ordem já executou"
            />
            executou {displayQuantity(String(executedQuantity(order)))} de {displayQuantity(order.size)}
          </span>
        )}
        {!automatic && (
          <Button
            variant="outline-destructive"
            size="sm"
            className="ml-auto"
            disabled={cancelling}
            onClick={() => onCancel(order)}
          >
            {partial ? `Cancelar as ${displayQuantity(order.remaining)} restantes` : "Cancelar"}
          </Button>
        )}
      </div>
      {trigger && <p className="text-xs text-muted-foreground">{trigger}.</p>}
      {order.attached_exit && (
        <p className="text-xs text-muted-foreground">
          Com <b className="text-success">alvo {attachedLegText(order.attached_exit.target)}</b> e{" "}
          <b className="text-destructive">proteção {attachedLegText(order.attached_exit.protection)}</b>
          {order.attached_exit.target.mode === "percent" && " sobre o preço médio da execução"}: o par é armado com o
          que executar.
        </p>
      )}
      {gap > 0 && bestBuy !== undefined && (
        <p className="text-xs text-muted-foreground">
          {displayMoney(gap)} abaixo da melhor compra ({displayMoney(bestBuy)}): executa se o preço cair até lá.
        </p>
      )}
    </li>
  );
}

/** A saída em par aberta: uma entrada com as duas pernas, que se cancelam juntas. */
function MyPair({
  target,
  protection,
  ticker,
  automatic,
  cancelling,
  onCancel,
}: Pick<MyOrdersStripProps, "ticker" | "automatic" | "cancelling" | "onCancel"> & {
  target: Order;
  protection: Order;
}) {
  const targetPartial = target.status === "partial";
  // O par de venda protege ações; o de compra recompra o vendido: a proteção dispara do lado oposto
  const selling = target.action === "sell";
  // A proteção encolhe junto com o alvo que executa: o tamanho original é o do alvo
  const protectionShrunk = Number(protection.remaining) < Number(target.size);

  return (
    <li data-book-row className="grid gap-1.5 px-3 py-2">
      <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
        <OrderOwnerBadge order={target} />
        <span className="text-[13px] font-medium">
          {target.player_nickname} <span className="font-normal text-muted-foreground">(você)</span>
        </span>
        <Badge variant={selling ? "destructive" : "success"}>{selling ? "Venda" : "Compra"}</Badge>
        <Badge variant="info">{OCO_LABEL}</Badge>
        <span className="font-mono text-[13px]">
          {displayQuantity(target.remaining)} {ticker}
        </span>
        <span className="text-xs text-muted-foreground">
          alvo ou proteção · desde {displayDayMonth(target.placed_on)}
        </span>
        {!automatic && (
          <Button
            variant="outline-destructive"
            size="sm"
            className="ml-auto"
            disabled={cancelling}
            onClick={() => onCancel(target)}
          >
            {targetPartial ? `Cancelar as ${displayQuantity(target.remaining)} restantes` : "Cancelar par"}
          </Button>
        )}
      </div>
      <ul className="grid gap-1 border-l-2 border-info-border pl-3 text-xs">
        <li className="flex flex-wrap items-center gap-x-2">
          <b className="text-success">Alvo</b>
          <span className="font-mono">
            {displayQuantity(target.size)} a {displayMoney(target.limit_price ?? 0)}
          </span>
          <span className="text-muted-foreground">limitada</span>
          {targetPartial && (
            <span className="flex items-center gap-2 text-warning">
              <Progress
                value={(executedQuantity(target) / Number(target.size)) * 100}
                size="sm"
                indicatorTone="warning"
                className="w-[60px] flex-nowrap"
                aria-label="Quanto do alvo já executou"
              />
              executou {displayQuantity(String(executedQuantity(target)))} de {displayQuantity(target.size)}
            </span>
          )}
        </li>
        <li className="flex flex-wrap items-center gap-x-2">
          <b className="text-destructive">Proteção</b>
          <span className="font-mono">
            {displayQuantity(protection.remaining)} {selling ? "se cair a" : "se subir a"}{" "}
            {displayMoney(protection.trigger_price ?? 0)}
          </span>
          <span className="text-muted-foreground">stop a mercado</span>
          {protectionShrunk && (
            <span className="text-muted-foreground">· era {displayQuantity(target.size)}: encolheu com o alvo</span>
          )}
        </li>
      </ul>
      <p className="text-xs text-muted-foreground">Quando uma executa, a outra cancela.</p>
    </li>
  );
}

/** Faixa no topo do livro com as ordens abertas do jogador, sempre à vista. */
export function MyOrdersStrip({ orders, ...rest }: MyOrdersStripProps) {
  if (orders.length === 0) return null;
  const entries = myOrderEntriesOf(orders);

  return (
    <section aria-label="Suas ordens" className="mx-5 mb-3 rounded-[10px] border border-info-border bg-info-soft">
      <h4 className="px-3 pt-2 text-xs font-semibold tracking-wide text-info uppercase">
        Suas ordens · {entries.length}
      </h4>
      {rest.automatic && (
        <p className="flex flex-wrap items-center gap-x-2 px-3 pt-1 text-xs text-info">
          A estratégia automática cuida das suas ordens: ela cancela e refaz a cada pregão.
          <Button variant="link" size="sm" nativeButton={false} render={<Link to="/strategies" />}>
            Ver estratégia
          </Button>
        </p>
      )}
      <ul className="divide-y divide-info-border">
        {entries.map((entry) =>
          entry.kind === "pair" ? (
            <MyPair key={entry.target.id} target={entry.target} protection={entry.protection} {...rest} />
          ) : (
            <MyOrder key={entry.order.id} order={entry.order} {...rest} />
          ),
        )}
      </ul>
    </section>
  );
}
