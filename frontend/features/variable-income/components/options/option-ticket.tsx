import { useState } from "react";
import { DisabledHint } from "@/shared/components/disabled-hint";
import { ErrorState } from "@/shared/components/error-state";
import type ApiError from "@/shared/lib/models/ApiError";
import { InfoHint } from "@/shared/components/info-hint";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { QuantityStepper } from "@/shared/components/quantity-stepper";
import { TradeLockNotice } from "@/shared/components/trade-lock-notice";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { Spinner } from "@/shared/components/ui/spinner";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { useSubmitOptionOrder } from "@/shared/hooks/mutations/useSubmitOptionOrder";
import { useTradeLock } from "@/shared/hooks/useTradeLock";
import { accountTone } from "@/shared/lib/active-account";
import { optionName } from "@/shared/lib/derivative-text";
import type { TopicId } from "@/shared/lib/tutorial-topic-ids";
import { cn } from "@/shared/lib/utils";
import { displayMoney, displayQuantity, displayResult, displayShortDate } from "@/shared/lib/utils/display";
import type { OptionPreview } from "@/types";
import type { OptionChoice } from "../../lib/option-goals";
import {
  breakEvenReading,
  chanceReading,
  isNakedCallSale,
  optionBadge,
  optionMeaning,
  shownPayoff,
} from "../../lib/option-ticket-text";
import { ticketAccountHeading } from "@/shared/lib/ticket-account-heading";
import { TicketAccountBand } from "@/shared/components/ticket-account-band";
import { NakedConfirmDialog } from "./naked-confirm-dialog";

/** A dica do título da boleta e o tópico do Como jogar que explica cada objetivo */
const OPTION_TOPICS: Record<OptionChoice["goal"], { topic: TopicId; text: string }> = {
  protect: {
    topic: "protective-put",
    text: "A put funciona como um seguro: a perda das ações para no preço combinado.",
  },
  rise: { topic: "call-put", text: "A call paga o quanto a ação passar do preço combinado no vencimento." },
  fall: { topic: "call-put", text: "A put paga o quanto a ação ficar abaixo do preço combinado no vencimento." },
  earn: {
    topic: "write-options",
    text: "Quem vende recebe o preço da opção agora e paga a diferença se o comprador usar a opção.",
  },
};

type OptionTicketProps = {
  ticker: string;
  choice: OptionChoice;
  /** As ações da conta e as que nenhuma venda já usa */
  shares: { total: string; free: string };
  preview: OptionPreview | undefined;
  /** A prévia na tela ainda é a da ordem anterior */
  checking: boolean;
  error: ApiError | null;
  onRetry: () => void;
  onQuantity: (quantity: number) => void;
};

/** Boleta de opções: a ordem escolhida, o que ela faz com o caixa e o risco, antes de enviar. */
export function OptionTicket({
  ticker,
  choice,
  shares,
  preview,
  checking,
  error,
  onRetry,
  onQuantity,
}: OptionTicketProps) {
  const { fund } = useActiveAccount();
  const tradeLock = useTradeLock();
  const submit = useSubmitOptionOrder({ activeAccount: true });
  const [confirming, setConfirming] = useState(false);
  const { order, chosen, quantity, lot, goal, kind } = choice;
  const tone = accountTone(fund);
  const locked = tradeLock !== null;

  if (!order || !chosen) return null;

  const selling = order.action === "sell";
  const premium = preview ? Math.abs(Number(preview.premium)) : 0;
  const badge = preview && optionBadge(preview);
  const canSend = !!preview && preview.refusal === null && !checking && !error && !locked;

  const send = () => submit.mutate(order, { onSettled: () => setConfirming(false) });
  const submitOrder = () => {
    if (preview && isNakedCallSale(preview)) setConfirming(true);
    else send();
  };

  const who = fund && tone !== "personal" ? "pela gestora" : null;
  const count = displayQuantity(String(quantity));
  const label = who
    ? `${selling ? "Vender" : "Comprar"} ${count} ${who}`
    : selling
      ? `Vender ${count}${preview ? ` e receber ${displayMoney(premium)}` : ""}`
      : `Comprar ${count}${preview ? ` por ${displayMoney(premium)}` : ""}`;

  return (
    <Card variant={tone === "personal" ? "default" : tone}>
      {fund && tone !== "personal" && <TicketAccountBand tone={tone}>{ticketAccountHeading(fund)}</TicketAccountBand>}
      <CardHeader>
        <div className="flex flex-wrap items-center gap-2">
          <CardTitle>{optionName(kind, order.strike as string)}</CardTitle>
          <InfoHint label="Como essa opção funciona" topic={OPTION_TOPICS[goal].topic}>
            {OPTION_TOPICS[goal].text}
          </InfoHint>
          {badge && <Badge variant={badge.variant}>{badge.label}</Badge>}
        </div>
        <p className="text-xs text-muted-foreground">
          Vence em {displayShortDate(order.expiry)} · {chosen.code}
        </p>
      </CardHeader>

      <CardContent>
        <div className="grid gap-4">
          {tradeLock && <TradeLockNotice lock={tradeLock} />}
          <div inert={locked} className={cn("grid gap-4", locked && "opacity-55")}>
            {preview && <p className="text-[13px]">{optionMeaning(goal, preview)}</p>}

            {/* Quantidade */}
            <div className="grid gap-2">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <span className="text-sm font-semibold">Quantidade</span>
                <span className="text-xs text-muted-foreground">1 opção vale por 1 ação</span>
              </div>
              <QuantityStepper value={quantity} step={lot} label={`${count} opções`} onChange={onQuantity} />
              {goal === "protect" && (
                <p className="text-xs text-muted-foreground">
                  Você tem {displayQuantity(shares.total)} {ticker}
                  {choice.unprotected < Number(shares.total) &&
                    `, ${displayQuantity(String(choice.unprotected))} ainda sem proteção`}
                  .
                </p>
              )}
            </div>

            {error ? (
              <ErrorState
                title="Não deu para conferir a ordem"
                description="Atualize a prévia antes de enviar."
                error={error}
                onRetry={onRetry}
              />
            ) : preview ? (
              <Summary ticker={ticker} goal={goal} preview={preview} />
            ) : (
              <Skeleton className="h-40" />
            )}

            {checking && (
              <p role="status" className="text-sm text-muted-foreground">
                Conferindo a ordem…
              </p>
            )}

            {/* Avisos */}
            {preview && isNakedCallSale(preview) && (
              <Alert variant="warning">
                <AlertDescription>
                  Você não tem ações livres para cobrir {count} opções (tem {displayQuantity(shares.free)}). Se {ticker}{" "}
                  disparar, a perda não tem teto.
                </AlertDescription>
              </Alert>
            )}
            {preview?.refusal && !checking && (
              <Alert variant="warning">
                <AlertDescription>{preview.refusal}</AlertDescription>
              </Alert>
            )}

            <DisabledHint reason={submit.isPending ? null : (preview?.refusal ?? null)} className="flex *:flex-1">
              <Button
                type="button"
                size="lg-wrap"
                variant={tone === "personal" ? (selling ? "destructive" : "success") : tone}
                disabled={!canSend || submit.isPending}
                onClick={submitOrder}
              >
                {submit.isPending && <Spinner />}
                {label}
              </Button>
            </DisabledHint>
          </div>
        </div>
      </CardContent>

      <NakedConfirmDialog
        preview={confirming ? (preview ?? null) : null}
        pending={submit.isPending}
        onCancel={() => setConfirming(false)}
        onConfirm={send}
      />
    </Card>
  );
}

/** As contas da ordem, todas vindas da prévia do servidor. */
function Summary({ ticker, goal, preview }: { ticker: string; goal: OptionChoice["goal"]; preview: OptionPreview }) {
  const { payoff, sharesOnly } = shownPayoff(goal, preview);
  const selling = preview.order.action === "sell";
  const guaranteeChange = Number(preview.guarantee_change);
  const breakEven = breakEvenReading(goal, preview);
  const chance = chanceReading(goal, preview);
  const held = preview.held_series;

  // Com as ações na venda, a perda é a da própria ação; sem elas, o teto em reais, quando existe
  const lossText = (maxLoss: string | null) => {
    if (sharesOnly && selling) return "a queda das ações";
    if (maxLoss === null) return <span className="text-destructive">sem limite</span>;
    return displayResult(-Number(maxLoss));
  };

  return (
    <div className="border-t border-muted">
      <KeyValueRow
        label={Number(preview.premium) < 0 ? "Você paga" : "Você recebe agora"}
        value={displayMoney(Math.abs(Number(preview.premium)))}
        className="font-semibold"
      />
      <KeyValueRow label="Preço por ação" value={displayMoney(preview.price)} />
      {preview.realized_result !== null && (
        <KeyValueRow label="Resultado do que fecha" value={displayResult(preview.realized_result)} />
      )}
      {guaranteeChange !== 0 && (
        <KeyValueRow
          label={
            <span className="inline-flex items-center gap-1">
              {guaranteeChange > 0 ? "Garantia presa" : "Garantia que volta"}
              <InfoHint label="O que é a garantia" topic="write-options">
                Dinheiro que sai do caixa enquanto a posição está aberta e volta quando ela fecha. É refeita todo
                pregão.
              </InfoHint>
            </span>
          }
          value={displayMoney(Math.abs(guaranteeChange))}
          note={guaranteeChange > 0 ? "volta para o caixa quando a posição fecha" : undefined}
        />
      )}
      {selling && Number(preview.covered) > 0 && (
        <KeyValueRow label="Ações presas" value={`${displayQuantity(preview.covered)} ${ticker}`} />
      )}
      {payoff && (
        <KeyValueRow
          label={sharesOnly ? "Perda máxima com as ações" : "Perda máxima"}
          value={lossText(payoff.max_loss)}
        />
      )}
      {payoff && held && (
        <KeyValueRow
          label={`Com as ${displayQuantity(held.quantity)} que você já tem`}
          note={`perda máxima das ${displayQuantity(String(Number(held.quantity) + Number(preview.opening)))} juntas`}
          value={lossText(sharesOnly ? held.max_loss_with_shares : held.max_loss)}
        />
      )}
      {breakEven && (
        <KeyValueRow
          label={
            <span className="inline-flex items-center gap-1">
              {breakEven.label}
              <InfoHint label="O que é o empate">
                É o empate: se {ticker} terminar o vencimento em {displayMoney(breakEven.price)}, você não ganha nem
                perde. De um lado desse preço o resultado é ganho e do outro é perda.
              </InfoHint>
            </span>
          }
          value={displayMoney(breakEven.price)}
          note={breakEven.note}
        />
      )}
      {chance && (
        <KeyValueRow
          label={
            <span className="inline-flex items-center gap-1">
              {chance.label}
              <InfoHint label="Como ler a chance">{chance.hint}</InfoHint>
            </span>
          }
          value={chance.value}
        />
      )}
      {preview.fund_room && Number(preview.fund_room.added) > 0 && (
        <KeyValueRow
          label="Do limite da gestora"
          value={displayMoney(preview.fund_room.added)}
          note={`${displayMoney(preview.fund_room.used)} já usados de ${displayMoney(preview.fund_room.limit)}.`}
        />
      )}
      {Number(preview.cash_after) >= 0 && (
        <KeyValueRow
          label="Caixa depois"
          value={displayMoney(preview.cash_after)}
          note={guaranteeChange > 0 ? "já sem a garantia" : undefined}
        />
      )}
    </div>
  );
}
