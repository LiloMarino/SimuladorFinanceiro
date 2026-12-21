import type { Dispatch } from "react";
import { InfoHint } from "@/shared/components/info-hint";
import { Field, FieldDescription, FieldError, FieldLabel } from "@/shared/components/ui/field";
import { InputGroup, InputGroupAddon, InputGroupInput, InputGroupText } from "@/shared/components/ui/input-group";
import { PriceLadder, PriceLadderStep, PriceLadderToday } from "@/shared/components/ui/price-ladder";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import { saveAmountMode } from "@/shared/lib/amount-mode-preference";
import type { AmountMode } from "@/shared/lib/amount-shortcuts";
import { displayMoney, displaySignedPercent } from "@/shared/lib/utils/display";
import type { OrderAction } from "@/types";
import {
  distanceFromToday,
  exitModeOf,
  parseExitPercent,
  TODAY_REFERENCE,
  type ExitErrors,
  type ExitLeg,
  type ExitReference,
} from "../lib/order-exit";
import { orderFieldId } from "../lib/order-field-id";
import type { OrderTicketDraft, OrderTicketEvent } from "../lib/order-ticket-state";

type ExitPriceFieldProps = {
  field: ExitLeg;
  label: string;
  verb: string;
  value: string;
  /** Em % o campo escreve o resultado sobre o preço médio; em R$, o preço */
  mode: AmountMode;
  /** A porcentagem existe quando há preço médio; sem ele o campo fica em reais */
  percentAvailable: boolean;
  /** O preço em reais que o texto descreve */
  price: number | null;
  /** O preço equivale à estimativa pela base da ordem de entrada: a base real é a média da execução */
  approximate: boolean;
  /** A dica de como o % é lido nesta perna */
  hint: string;
  distance: string | null;
  error: string | null;
  compact: boolean;
  onChange: (text: string) => void;
  onModeChange: (mode: AmountMode) => void;
};

/** Uma perna da escada: o rótulo do lado, o campo em R$ ou %, a distância até hoje e, em %, o preço equivalente. */
function ExitPriceField({
  field,
  label,
  verb,
  value,
  mode,
  percentAvailable,
  price,
  approximate,
  hint,
  distance,
  error,
  compact,
  onChange,
  onModeChange,
}: ExitPriceFieldProps) {
  const tone = field === "target" ? "text-success" : "text-destructive";
  const percent = mode === "percent";
  const sign = field === "target" ? "+" : "−";
  return (
    <Field data-invalid={error !== null}>
      <div className="flex items-center gap-1.5">
        <FieldLabel htmlFor={orderFieldId(field, compact)}>
          <span className={`font-semibold ${tone}`}>{label}</span>
          <span className="font-normal text-muted-foreground">{verb}</span>
        </FieldLabel>
        {percent && (
          <InfoHint label={`Como o ${label.toLowerCase()} em % é lido`} topic="target-and-stop">
            {hint}
          </InfoHint>
        )}
      </div>
      <div className="flex items-center gap-3">
        <InputGroup size={compact ? "default" : "lg"} className="min-w-0 flex-1">
          {!percent && (
            <InputGroupAddon>
              <InputGroupText>R$</InputGroupText>
            </InputGroupAddon>
          )}
          <InputGroupInput
            id={orderFieldId(field, compact)}
            numeric
            inputMode={percent ? "text" : "decimal"}
            value={value}
            aria-invalid={error !== null}
            placeholder={percent ? `${sign}2,0` : "0,00"}
            onChange={(e) => onChange(e.target.value)}
          />
          {percentAvailable && (
            <InputGroupAddon align="inline-end">
              {/* Unidade do campo */}
              <ToggleGroup
                variant="segmented"
                size="xs"
                aria-label={`Unidade do ${label.toLowerCase()}`}
                value={[mode]}
                onValueChange={(values) => values[0] && onModeChange(values[0] as AmountMode)}
              >
                <ToggleGroupItem value="money">R$</ToggleGroupItem>
                <ToggleGroupItem value="percent">%</ToggleGroupItem>
              </ToggleGroup>
            </InputGroupAddon>
          )}
        </InputGroup>
        {distance && <span className={`shrink-0 font-mono text-xs ${tone}`}>{distance}</span>}
      </div>
      {error !== null ? (
        <FieldError>{error}</FieldError>
      ) : (
        percent &&
        price !== null && (
          <FieldDescription>
            <span className="font-mono">
              {displaySignedPercent((parseExitPercent(value, field) ?? 0) / 100, 1)} {approximate ? "≈" : "="}{" "}
              {displayMoney(price)}
            </span>
          </FieldDescription>
        )
      )}
    </Field>
  );
}

type OrderExitFieldsProps = {
  /** A venda põe o alvo no alto; a recompra, a proteção */
  action: OrderAction;
  ticket: Pick<
    OrderTicketDraft,
    "targetText" | "protectionText" | "targetMode" | "protectionMode" | "targetPrice" | "protectionPrice" | "exitBase"
  >;
  /** O preço entre o alvo e a proteção: o último fechamento, ou o limite da ordem de entrada */
  todayPrice: number;
  /** O nome desse preço na escada; hoje quando não se diz outro */
  reference?: ExitReference;
  /** A saída vai anexada à ordem de entrada: o par nasce quando ela executa e o % vale sobre o preço médio da execução */
  attached?: boolean;
  errors: ExitErrors;
  compact?: boolean;
  dispatch: Dispatch<OrderTicketEvent>;
};

/** A escada de preços da saída em par, em R$ ou em % sobre o preço médio: na venda o alvo no alto, hoje no meio e a proteção embaixo; na recompra, o inverso. */
export function OrderExitFields({
  action,
  ticket,
  todayPrice,
  reference = TODAY_REFERENCE,
  attached = false,
  errors,
  compact = false,
  dispatch,
}: OrderExitFieldsProps) {
  const selling = action === "sell";
  const basis = selling ? "o preço médio que você pagou" : "o preço médio da venda";
  const estimate = attached
    ? ` O preço mostrado é uma estimativa com ${reference.name}: vale o preço médio em que a ordem executar.`
    : "";
  const marketSide = selling ? "abrir abaixo dela, a venda sai" : "abrir acima dela, a recompra sai";
  const changeMode = (leg: ExitLeg, mode: AmountMode) => {
    saveAmountMode(leg === "target" ? "exit-target" : "exit-protection", mode);
    dispatch({ type: "selectExitMode", leg, mode, base: ticket.exitBase });
  };
  const target = (
    <PriceLadderStep tone="success">
      <ExitPriceField
        field="target"
        label="Alvo"
        verb={selling ? " · vende a" : " · recompra a"}
        value={ticket.targetText}
        mode={exitModeOf(ticket.targetMode, ticket.exitBase)}
        percentAvailable={ticket.exitBase !== null}
        price={ticket.targetPrice}
        approximate={attached}
        hint={`+2% é 2% de lucro sobre ${basis}, e não sobre o preço de hoje. O alvo ${selling ? "vende" : "recompra"} nesse preço.${estimate}`}
        distance={distanceFromToday(ticket.targetPrice, todayPrice, reference)}
        error={errors.target}
        compact={compact}
        onChange={(text) => dispatch({ type: "typeTarget", text })}
        onModeChange={(mode) => changeMode("target", mode)}
      />
    </PriceLadderStep>
  );
  const protection = (
    <PriceLadderStep tone="destructive">
      <ExitPriceField
        field="protection"
        label="Proteção"
        verb={selling ? " · se cair a, vende a mercado" : " · se subir a, recompra a mercado"}
        value={ticket.protectionText}
        mode={exitModeOf(ticket.protectionMode, ticket.exitBase)}
        percentAvailable={ticket.exitBase !== null}
        price={ticket.protectionPrice}
        approximate={attached}
        hint={`−2% é uma perda de 2% sobre ${basis}; digitar 2 ou −2 dá no mesmo. Ao ser tocada, a proteção vira ordem a mercado: se o ativo ${marketSide} por um preço pior.${estimate}`}
        distance={distanceFromToday(ticket.protectionPrice, todayPrice, reference)}
        error={errors.protection}
        compact={compact}
        onChange={(text) => dispatch({ type: "typeProtection", text })}
        onModeChange={(mode) => changeMode("protection", mode)}
      />
    </PriceLadderStep>
  );
  return (
    <PriceLadder variant={selling ? "default" : "inverted"}>
      {selling ? target : protection}
      <PriceLadderToday>
        {reference.label} <b className="font-mono font-semibold text-foreground">{displayMoney(todayPrice)}</b>
      </PriceLadderToday>
      {selling ? protection : target}
    </PriceLadder>
  );
}
