import type { Dispatch, ReactNode } from "react";
import { Field, FieldDescription, FieldError, FieldLabel } from "@/shared/components/ui/field";
import { Input } from "@/shared/components/ui/input";
import { Label } from "@/shared/components/ui/label";
import { Switch } from "@/shared/components/ui/switch";
import { FundLeverageHint } from "@/shared/components/fund-leverage-hint";
import { InfoHint } from "@/shared/components/info-hint";
import { QuantityShortcuts } from "@/shared/components/quantity-shortcuts";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import { displayMoney } from "@/shared/lib/utils/display";
import type { FundLeverage, OrderAction, TriggerDirection } from "@/types";
import { formatMoney, formatQuantityInput } from "@/shared/lib/utils/format";
import type { OrderTicketDraft, OrderTicketEvent, SizeMode } from "../lib/order-ticket-state";
import { orderFieldId } from "../lib/order-field-id";
import { leverageUsage } from "@/shared/lib/fund-risk";
import { triggerSentence } from "../lib/order-trigger";
import type { OrderExecution } from "@/shared/lib/order-kind";
import type { TopicId } from "@/shared/lib/tutorial-topic-ids";

type OrderSizeFieldProps = {
  ticket: Pick<OrderTicketDraft, "mode" | "byAmount" | "buyingAtMarket" | "fractional">;
  /** O que o campo mostra: o digitado, ou a estimativa da prévia no Máx */
  value: string;
  invalid: boolean;
  error: string;
  hint: string | null;
  /** Boleta compacta: ids próprios e o foco fica com o gráfico */
  compact?: boolean;
  dispatch: Dispatch<OrderTicketEvent>;
  onPick: (share: number) => void;
  /** O atalho que zera a operação alavancada, quando há uma aberta deste lado */
  close?: { label: string; onPick: () => void } | null;
};

/** Quantidade ou valor da ordem, com o seletor de medida (compra a mercado) e os atalhos de fração. */
export function OrderSizeField({
  ticket,
  value,
  invalid,
  error,
  hint,
  compact = false,
  dispatch,
  onPick,
  close,
}: OrderSizeFieldProps) {
  const { mode, byAmount, buyingAtMarket, fractional } = ticket;

  return (
    <Field data-invalid={invalid}>
      <div className="flex min-h-6.5 items-center justify-between">
        <FieldLabel htmlFor={orderFieldId("size", compact)}>{byAmount ? "Valor" : "Quantidade"}</FieldLabel>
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
            <ToggleGroupItem value="quantity" data-guided-target="order-quantity-mode">
              Quantidade
            </ToggleGroupItem>
            <ToggleGroupItem value="amount">Valor</ToggleGroupItem>
          </ToggleGroup>
        )}
      </div>
      <div className="grid grid-cols-[minmax(0,1fr)_auto] gap-1.5">
        <Input
          id={orderFieldId("size", compact)}
          data-guided-target="order-size"
          autoFocus={!compact}
          fieldSize={compact ? "dense" : "default"}
          numeric
          inputMode={byAmount || !fractional ? "numeric" : "decimal"}
          value={value}
          aria-invalid={invalid}
          onChange={(e) => {
            if (byAmount) dispatch({ type: "typeAmount", text: formatMoney(e.target.value) });
            else dispatch({ type: "typeQuantity", text: formatQuantityInput(e.target.value, fractional) });
          }}
        />
        <QuantityShortcuts onPick={onPick} size={compact ? "sm" : "default"} {...(close ? { close } : {})} />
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
  /** A ordem espera um gatilho: o limite vale depois que ele dispara */
  afterTrigger: boolean;
  compact?: boolean;
  dispatch: Dispatch<OrderTicketEvent>;
};

/** Preço limite da ordem Limitada, com o que ele quer dizer para quem compra ou vende. */
export function OrderLimitField({
  value,
  limitPrice,
  selling,
  todayPrice,
  pickSource,
  afterTrigger,
  compact = false,
  dispatch,
}: OrderLimitFieldProps) {
  const price = <b className="font-mono text-foreground">{limitPrice ? displayMoney(limitPrice) : "esse preço"}</b>;
  return (
    <Field>
      <FieldLabel htmlFor={orderFieldId("limit", compact)}>
        {afterTrigger ? "Preço limite depois do gatilho" : "Preço limite"}
      </FieldLabel>
      <Input
        id={orderFieldId("limit", compact)}
        fieldSize={compact ? "dense" : "default"}
        numeric
        inputMode="decimal"
        value={value}
        onChange={(e) => dispatch({ type: "typeLimit", text: e.target.value })}
        placeholder="0,00"
      />
      <FieldDescription>
        {afterTrigger ? (
          <>
            Depois do gatilho, {selling ? "vende" : "compra"} a {price} ou {selling ? "mais" : "menos"}.
          </>
        ) : (
          <>
            Só executa se alguém {selling ? "comprar" : "vender"} a {price} ou {selling ? "mais" : "menos"}. Hoje:{" "}
            <b className="font-mono text-foreground">{displayMoney(todayPrice)}</b>.
          </>
        )}
      </FieldDescription>
      {pickSource && <p className="text-xs text-primary">Preenchido pelo livro: {pickSource}.</p>}
    </Field>
  );
}

/** Comprar ou vender. */
export function OrderActionToggle({
  action,
  compact = false,
  dispatch,
}: {
  action: OrderAction;
  compact?: boolean;
  dispatch: Dispatch<OrderTicketEvent>;
}) {
  return (
    <ToggleGroup
      variant="segmented"
      size={compact ? "strip" : "lg"}
      aria-label="Comprar ou vender"
      value={[action]}
      onValueChange={(values) => {
        if (!values[0]) return;
        dispatch({ type: "selectAction", action: values[0] as OrderAction });
      }}
      className="w-full *:flex-1"
    >
      <ToggleGroupItem value="buy" tone="success" data-guided-target="order-buy">
        Comprar
      </ToggleGroupItem>
      <ToggleGroupItem value="sell" tone="destructive">
        Vender
      </ToggleGroupItem>
    </ToggleGroup>
  );
}

/** Como a ordem executa: a mercado, Limitada ou, para quem vende ações livres, o par alvo e proteção; sempre uma marcada. */
export function OrderExecutionToggle({
  execution,
  oco,
  ocoAvailable,
  action,
  ocoQuantity,
  compact = false,
  dispatch,
}: {
  execution: OrderExecution;
  oco: boolean;
  /** A venda de ações livres e a recompra do vendido oferecem a saída em par */
  ocoAvailable: boolean;
  action: OrderAction;
  /** A quantidade que o par protege (ações livres ou vendido sem recompra), na forma que o campo mostra */
  ocoQuantity: string;
  compact?: boolean;
  dispatch: Dispatch<OrderTicketEvent>;
}) {
  return (
    <>
      <ToggleGroup
        variant="segmented"
        {...(compact ? { size: "strip" as const } : {})}
        aria-label="Tipo de ordem"
        value={[oco ? "oco" : execution]}
        onValueChange={(values) => {
          const [value] = values;
          if (!value) return;
          if (value === "oco") dispatch({ type: "selectOco", action, quantity: ocoQuantity });
          else dispatch({ type: "selectExecution", execution: value as OrderExecution });
        }}
        className="w-full *:flex-1"
      >
        <ToggleGroupItem value="market" data-guided-target="order-market">
          A mercado
        </ToggleGroupItem>
        <ToggleGroupItem value="limit">Limitada</ToggleGroupItem>
        {ocoAvailable && <ToggleGroupItem value="oco">Alvo e proteção</ToggleGroupItem>}
      </ToggleGroup>
      {oco && (
        <p className="-mt-1 flex items-center gap-1 text-xs text-muted-foreground">
          {action === "sell" ? "Duas vendas" : "Duas compras"} armadas juntas: quando uma executa, a outra cancela.
          <InfoHint label="Como funciona a saída em par" topic="target-and-stop">
            <span className="text-left text-xs leading-snug">
              {action === "sell"
                ? "O alvo vende se o preço subir até ele; a proteção vende a mercado se cair até ela."
                : "O alvo recompra se o preço cair até ele; a proteção recompra a mercado se subir até ela."}
            </span>
          </InfoHint>
        </p>
      )}
    </>
  );
}

type OrderSwitchProps = {
  id: string;
  label: string;
  checked: boolean;
  onCheckedChange: (checked: boolean) => void;
  hintLabel: string;
  /** A explicação da chave, na dica ⓘ */
  hint: ReactNode;
  /** O tópico do Como jogar que o clique no ⓘ abre */
  topic: TopicId;
  /** Nome da chave para o destaque da partida guiada */
  guidedTarget?: string;
  disabled?: boolean;
};

/** Chave com rótulo e dica: a forma única do gatilho e da margem. */
function OrderSwitch({
  id,
  label,
  checked,
  onCheckedChange,
  hintLabel,
  hint,
  topic,
  guidedTarget,
  disabled = false,
}: OrderSwitchProps) {
  return (
    <div className="flex items-center gap-2">
      <Switch
        id={id}
        checked={checked}
        onCheckedChange={onCheckedChange}
        disabled={disabled}
        data-guided-target={guidedTarget}
      />
      <Label htmlFor={id}>{label}</Label>
      <InfoHint label={hintLabel} topic={topic}>
        <div className="grid gap-1 text-left text-xs leading-snug">{hint}</div>
      </InfoHint>
    </div>
  );
}

/** A chave que faz a ordem esperar o preço tocar o gatilho antes de ir ao livro. */
export function OrderTriggerSwitch({
  triggered,
  compact = false,
  dispatch,
}: {
  triggered: boolean;
  compact?: boolean;
  dispatch: Dispatch<OrderTicketEvent>;
}) {
  return (
    <OrderSwitch
      id={orderFieldId("triggerSwitch", compact)}
      guidedTarget="order-trigger"
      label="Esperar um gatilho (stop)"
      checked={triggered}
      onCheckedChange={(checked) => dispatch({ type: "toggleTrigger", triggered: checked })}
      hintLabel="Como funciona a ordem com gatilho"
      topic="stop-order"
      hint={
        <>
          <span>
            A ordem espera o preço tocar o gatilho. A reserva do caixa ou das ações vale até ela executar ou ser
            cancelada.
          </span>
          <span>Ex.: gatilho de venda abaixo do preço de hoje limita a perda (stop loss).</span>
        </>
      }
    />
  );
}

/** A chave que leva o alvo e a proteção na própria ordem de entrada: o par nasce quando ela executa. */
export function OrderExitSwitch({
  withExit,
  action,
  compact = false,
  dispatch,
}: {
  withExit: boolean;
  /** O lado da ordem de entrada: a compra sai vendendo e a venda a descoberto, recomprando */
  action: OrderAction;
  compact?: boolean;
  dispatch: Dispatch<OrderTicketEvent>;
}) {
  const selling = action === "sell";
  return (
    <OrderSwitch
      id={orderFieldId("exitSwitch", compact)}
      guidedTarget="order-exit"
      label="Com alvo e proteção"
      checked={withExit}
      onCheckedChange={(checked) => dispatch({ type: "toggleExit", withExit: checked })}
      hintLabel="Como funciona o alvo e a proteção na ordem"
      topic="target-and-stop"
      hint={
        <span>
          Quando a ordem executar, o alvo e a proteção entram em par para a quantidade executada e{" "}
          {selling ? "recompram" : "vendem"} sozinhos. Cancelar a ordem antes cancela a saída junto.
        </span>
      }
    />
  );
}

/** A chave que transforma a compra em compra com margem: a corretora empresta o que o caixa não cobre. */
export function OrderMarginField({
  margin,
  blocked = false,
  compact = false,
  dispatch,
}: {
  margin: boolean;
  /** A conta não abre operação alavancada agora: a chave fica travada, e ligada ainda dá para desligar */
  blocked?: boolean;
  compact?: boolean;
  dispatch: Dispatch<OrderTicketEvent>;
}) {
  return (
    <OrderSwitch
      id={orderFieldId("margin", compact)}
      guidedTarget="order-margin"
      label="Comprar com margem"
      checked={margin}
      disabled={blocked && !margin}
      onCheckedChange={(checked) => dispatch({ type: "toggleMargin", margin: checked })}
      hintLabel="Como funciona a compra com margem"
      topic="margin-buy"
      hint={
        <>
          <span>
            A corretora empresta o que falta e você paga juros (Selic + o adicional da sala) por pregão que passar.
          </span>
          <span>Ex.: 100 ações a R$ 40 com R$ 2.000 seus e R$ 2.000 emprestados.</span>
        </>
      }
    />
  );
}

/** Na conta de gestora, o quanto do limite do tipo está em uso e, sem poder alavancar, o motivo. */
export function FundLeverageNote({ leverage, selling }: { leverage: FundLeverage; selling: boolean }) {
  return (
    <div className="grid gap-0.5 text-xs">
      <p className="flex flex-wrap items-center gap-1 text-muted-foreground">
        Dinheiro da gestora preso em operações: {leverageUsage(leverage)}.
        <FundLeverageHint leverage={leverage} />
      </p>
      {leverage.blocked !== null && (
        <p className="text-warning">
          {selling ? "Venda a descoberto" : "Compra com margem"} travada: {leverage.blocked}
        </p>
      )}
    </div>
  );
}

type OrderTriggerFieldProps = {
  execution: OrderExecution;
  action: OrderAction;
  value: string;
  triggerPrice: number | null;
  direction: TriggerDirection | null;
  /** Último fechamento: a referência de hoje sob o gatilho */
  todayPrice: number;
  compact?: boolean;
  dispatch: Dispatch<OrderTicketEvent>;
};

/** Preço do gatilho da ordem com gatilho, com a frase da regra que ele cria. */
export function OrderTriggerField({
  execution,
  action,
  value,
  triggerPrice,
  direction,
  todayPrice,
  compact = false,
  dispatch,
}: OrderTriggerFieldProps) {
  const invalid = triggerPrice !== null && direction === null;
  const next = execution === "limit" ? "vira uma ordem limitada" : "executa a mercado";
  return (
    <Field data-invalid={invalid}>
      <FieldLabel htmlFor={orderFieldId("trigger", compact)}>Preço do gatilho</FieldLabel>
      <Input
        id={orderFieldId("trigger", compact)}
        fieldSize={compact ? "dense" : "default"}
        numeric
        inputMode="decimal"
        value={value}
        aria-invalid={invalid}
        onChange={(e) => dispatch({ type: "typeTrigger", text: e.target.value })}
        placeholder="0,00"
      />
      {invalid ? (
        <FieldError>O gatilho precisa ficar acima ou abaixo do preço atual, {displayMoney(todayPrice)}.</FieldError>
      ) : (
        <FieldDescription>
          {triggerPrice !== null && direction !== null ? (
            <b className="text-foreground">{triggerSentence(action, direction, triggerPrice)}</b>
          ) : (
            "Dispara quando o preço tocar este valor."
          )}{" "}
          A partir do próximo pregão, se a vela tocar o gatilho, a ordem {next}. Hoje:{" "}
          <b className="font-mono text-foreground">{displayMoney(todayPrice)}</b>.
        </FieldDescription>
      )}
    </Field>
  );
}
