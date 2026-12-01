import type { Dispatch } from "react";
import { Empty, EmptyDescription, EmptyHeader, EmptyTitle } from "@/shared/components/ui/empty";
import { Field, FieldDescription, FieldError, FieldLabel } from "@/shared/components/ui/field";
import { Input } from "@/shared/components/ui/input";
import { QuantityShortcuts } from "@/shared/components/quantity-shortcuts";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import { displayMoney } from "@/shared/lib/utils/display";
import type { OrderAction, OrderType } from "@/types";
import { formatMoney, formatQuantityInput } from "@/shared/lib/utils/format";
import type { OrderTicketDraft, OrderTicketEvent, SizeMode } from "../lib/order-ticket-state";

type OrderSizeFieldProps = {
  ticket: Pick<OrderTicketDraft, "mode" | "byAmount" | "buyingAtMarket" | "fractional">;
  /** O que o campo mostra: o digitado, ou a estimativa da prévia no Máx */
  value: string;
  invalid: boolean;
  error: string;
  hint: string | null;
  dispatch: Dispatch<OrderTicketEvent>;
  onPick: (share: number) => void;
};

/** Quantidade ou valor da ordem, com o seletor de medida (compra a mercado) e os atalhos de fração. */
export function OrderSizeField({ ticket, value, invalid, error, hint, dispatch, onPick }: OrderSizeFieldProps) {
  const { mode, byAmount, buyingAtMarket, fractional } = ticket;

  return (
    <Field data-invalid={invalid}>
      <div className="flex min-h-6.5 items-center justify-between">
        <FieldLabel htmlFor="order-size">{byAmount ? "Valor" : "Quantidade"}</FieldLabel>
        {buyingAtMarket && (
          <ToggleGroup
            variant="segmented"
            size="xs"
            aria-label="Medir a ordem por"
            value={[mode]}
            onValueChange={(values) => {
              if (!values[0]) return;
              dispatch({ type: "selectMode", mode: values[0] as SizeMode });
            }}
          >
            <ToggleGroupItem value="quantity">Quantidade</ToggleGroupItem>
            <ToggleGroupItem value="amount">Valor</ToggleGroupItem>
          </ToggleGroup>
        )}
      </div>
      <div className="flex gap-1.5">
        <Input
          id="order-size"
          autoFocus
          numeric
          inputMode={byAmount || !fractional ? "numeric" : "decimal"}
          value={value}
          aria-invalid={invalid}
          onChange={(e) => {
            if (byAmount) dispatch({ type: "typeAmount", text: formatMoney(e.target.value) });
            else dispatch({ type: "typeQuantity", text: formatQuantityInput(e.target.value, fractional) });
          }}
        />
        <QuantityShortcuts maxLabel={buyingAtMarket ? "Tudo" : "Máx"} onPick={onPick} />
      </div>
      {invalid ? <FieldError>{error}</FieldError> : <FieldDescription>{hint}</FieldDescription>}
    </Field>
  );
}

type OrderLimitFieldProps = {
  value: string;
  limitPrice: number | null;
  selling: boolean;
  /** Último fechamento: a referência de hoje sob o preço limite */
  todayPrice: number;
  /** De quem é a oferta do livro que preencheu o campo */
  pickSource: string | null;
  dispatch: Dispatch<OrderTicketEvent>;
};

/** Preço limite da ordem Limitada, com o que ele quer dizer para quem compra ou vende. */
export function OrderLimitField({
  value,
  limitPrice,
  selling,
  todayPrice,
  pickSource,
  dispatch,
}: OrderLimitFieldProps) {
  return (
    <Field>
      <FieldLabel htmlFor="order-limit">Preço limite</FieldLabel>
      <Input
        id="order-limit"
        numeric
        inputMode="decimal"
        value={value}
        onChange={(e) => dispatch({ type: "typeLimit", text: e.target.value })}
        placeholder="0,00"
      />
      <FieldDescription>
        Só executa se alguém {selling ? "comprar" : "vender"} a{" "}
        <b className="font-mono text-foreground">{limitPrice ? displayMoney(limitPrice) : "esse preço"}</b> ou{" "}
        {selling ? "mais" : "menos"}. Hoje: <b className="font-mono text-foreground">{displayMoney(todayPrice)}</b>.
      </FieldDescription>
      {pickSource && <p className="text-xs text-primary">Preenchido pelo livro: {pickSource}.</p>}
    </Field>
  );
}

/** Comprar ou vender. */
export function OrderActionToggle({ action, dispatch }: { action: OrderAction; dispatch: Dispatch<OrderTicketEvent> }) {
  return (
    <ToggleGroup
      variant="segmented"
      size="lg"
      aria-label="Comprar ou vender"
      value={[action]}
      onValueChange={(values) => {
        if (!values[0]) return;
        dispatch({ type: "selectAction", action: values[0] as OrderAction });
      }}
      className="w-full *:flex-1"
    >
      <ToggleGroupItem value="buy" tone="success">
        Comprar
      </ToggleGroupItem>
      <ToggleGroupItem value="sell" tone="destructive">
        Vender
      </ToggleGroupItem>
    </ToggleGroup>
  );
}

/** A mercado ou Limitada. */
export function OrderKindToggle({ kind, dispatch }: { kind: OrderType; dispatch: Dispatch<OrderTicketEvent> }) {
  return (
    <ToggleGroup
      variant="segmented"
      aria-label="Tipo de ordem"
      value={[kind]}
      onValueChange={(values) => {
        if (!values[0]) return;
        dispatch({ type: "selectKind", kind: values[0] as OrderType });
      }}
      className="w-full *:flex-1"
    >
      <ToggleGroupItem value="market">A mercado</ToggleGroupItem>
      <ToggleGroupItem value="limit">Limitada</ToggleGroupItem>
    </ToggleGroup>
  );
}

/** O que a venda mostra no lugar do formulário quando não há posição. */
export function NoPositionNotice({ ticker }: { ticker: string }) {
  return (
    <Empty variant="dashed">
      <EmptyHeader>
        <EmptyTitle>Você não tem {ticker}</EmptyTitle>
        <EmptyDescription>Pra vender, primeiro compre. Venda a descoberto não existe no simulador.</EmptyDescription>
      </EmptyHeader>
    </Empty>
  );
}
