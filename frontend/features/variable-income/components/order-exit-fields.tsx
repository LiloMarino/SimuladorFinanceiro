import type { Dispatch } from "react";
import { Field, FieldError, FieldLabel } from "@/shared/components/ui/field";
import { InputGroup, InputGroupAddon, InputGroupInput, InputGroupText } from "@/shared/components/ui/input-group";
import { PriceLadder, PriceLadderStep, PriceLadderToday } from "@/shared/components/ui/price-ladder";
import { displayMoney } from "@/shared/lib/utils/display";
import { distanceFromToday, type ExitErrors } from "../lib/order-exit";
import { orderFieldId } from "../lib/order-field-id";
import type { OrderTicketDraft, OrderTicketEvent } from "../lib/order-ticket-state";

type ExitPriceFieldProps = {
  field: "target" | "protection";
  label: string;
  verb: string;
  value: string;
  distance: string | null;
  error: string | null;
  compact: boolean;
  onChange: (text: string) => void;
};

/** Um preço da escada: o rótulo do lado, o campo em reais e a distância até hoje. */
function ExitPriceField({ field, label, verb, value, distance, error, compact, onChange }: ExitPriceFieldProps) {
  const tone = field === "target" ? "text-success" : "text-destructive";
  return (
    <Field data-invalid={error !== null}>
      <FieldLabel htmlFor={orderFieldId(field, compact)}>
        <span className={`font-semibold ${tone}`}>{label}</span>
        <span className="font-normal text-muted-foreground">{verb}</span>
      </FieldLabel>
      <div className="flex items-center gap-3">
        <InputGroup size={compact ? "default" : "lg"} className="min-w-0 flex-1">
          <InputGroupAddon>
            <InputGroupText>R$</InputGroupText>
          </InputGroupAddon>
          <InputGroupInput
            id={orderFieldId(field, compact)}
            numeric
            inputMode="decimal"
            value={value}
            aria-invalid={error !== null}
            placeholder="0,00"
            onChange={(e) => onChange(e.target.value)}
          />
        </InputGroup>
        {distance && <span className={`shrink-0 font-mono text-xs ${tone}`}>{distance}</span>}
      </div>
      {error !== null && <FieldError>{error}</FieldError>}
    </Field>
  );
}

type OrderExitFieldsProps = {
  ticket: Pick<OrderTicketDraft, "targetText" | "protectionText" | "targetPrice" | "protectionPrice">;
  /** Último fechamento: a referência entre o alvo e a proteção */
  todayPrice: number;
  errors: ExitErrors;
  compact?: boolean;
  dispatch: Dispatch<OrderTicketEvent>;
};

/** A escada de preços da saída em par: o alvo no alto, hoje no meio e a proteção embaixo. */
export function OrderExitFields({ ticket, todayPrice, errors, compact = false, dispatch }: OrderExitFieldsProps) {
  return (
    <PriceLadder>
      <PriceLadderStep tone="success">
        <ExitPriceField
          field="target"
          label="Alvo"
          verb=" · vende a"
          value={ticket.targetText}
          distance={distanceFromToday(ticket.targetPrice, todayPrice)}
          error={errors.target}
          compact={compact}
          onChange={(text) => dispatch({ type: "typeTarget", text })}
        />
      </PriceLadderStep>
      <PriceLadderToday>
        Hoje <b className="font-mono font-semibold text-foreground">{displayMoney(todayPrice)}</b>
      </PriceLadderToday>
      <PriceLadderStep tone="destructive">
        <ExitPriceField
          field="protection"
          label="Proteção"
          verb=" · se cair a, vende a mercado"
          value={ticket.protectionText}
          distance={distanceFromToday(ticket.protectionPrice, todayPrice)}
          error={errors.protection}
          compact={compact}
          onChange={(text) => dispatch({ type: "typeProtection", text })}
        />
      </PriceLadderStep>
    </PriceLadder>
  );
}
