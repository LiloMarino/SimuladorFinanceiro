import { DisabledHint } from "@/shared/components/disabled-hint";
import { ErrorState } from "@/shared/components/error-state";
import { InfoHint } from "@/shared/components/info-hint";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { QuantityStepper } from "@/shared/components/quantity-stepper";
import { TradeLockNotice } from "@/shared/components/trade-lock-notice";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { Spinner } from "@/shared/components/ui/spinner";
import { TicketAccountBand } from "@/shared/components/ticket-account-band";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import { useSubmitFutureOrder } from "@/shared/hooks/mutations/useSubmitFutureOrder";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { useTradeLock } from "@/shared/hooks/useTradeLock";
import { accountTone } from "@/shared/lib/active-account";
import { FUTURE_CONTRACT_TEXT, futureHolding, futurePriceText } from "@/shared/lib/derivative-text";
import { ticketAccountHeading } from "@/shared/lib/ticket-account-heading";
import { cn } from "@/shared/lib/utils";
import { displayMoney, displayPercent, displayResult, displayShortDate } from "@/shared/lib/utils/display";
import type { FutureContractPreview, FutureContractsPage, OrderAction } from "@/types";
import { useFutureContractPreview } from "../hooks/queries/useFutureContractPreview";

type Quote = FutureContractsPage["contracts"][number];

type FutureTicketProps = {
  quote: Quote;
  action: OrderAction;
  quantity: number;
  onAction: (action: OrderAction) => void;
  onQuantity: (quantity: number) => void;
};

/** Boleta do contrato escolhido: o que entra e sai a cada 1%, a garantia e o caixa depois. */
export function FutureTicket({ quote, action, quantity, onAction, onQuantity }: FutureTicketProps) {
  const { fund } = useActiveAccount();
  const tradeLock = useTradeLock();
  const submit = useSubmitFutureOrder({ activeAccount: true });
  const order = { contract: quote.contract, expiry: quote.expiry, action, quantity };
  const preview = useFutureContractPreview(order);
  const text = FUTURE_CONTRACT_TEXT[quote.contract];
  const tone = accountTone(fund);
  const locked = tradeLock !== null;
  const selling = action === "sell";
  const canSend =
    !!preview.data && preview.data.refusal === null && !preview.isPlaceholderData && !preview.error && !locked;

  const count = `${quantity} ${quantity === 1 ? "contrato" : "contratos"}`;
  const who = fund && tone !== "personal" ? "pela gestora" : text.button;

  return (
    <Card variant={tone === "personal" ? "default" : tone}>
      {fund && tone !== "personal" && <TicketAccountBand tone={tone}>{ticketAccountHeading(fund)}</TicketAccountBand>}
      <CardHeader>
        <CardTitle>
          {text.short} · {displayShortDate(quote.expiry)}
        </CardTitle>
        <p className="text-xs text-muted-foreground">
          {futurePriceText(quote.contract, quote.price)} · {quote.code}
        </p>
      </CardHeader>

      <CardContent>
        <div className="grid gap-4">
          {tradeLock && <TradeLockNotice lock={tradeLock} />}
          <div inert={locked} className={cn("grid gap-4", locked && "opacity-55")}>
            <ToggleGroup
              variant="segmented"
              size="lg"
              aria-label="Comprar ou vender"
              value={[action]}
              onValueChange={(values) => {
                if (values[0]) onAction(values[0] as OrderAction);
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

            <QuantityStepper value={quantity} step={1} label={count} onChange={onQuantity} />

            {Number(quote.held_quantity) !== 0 && (
              <p className="text-xs text-muted-foreground">
                Você tem {futureHolding(quote.contract, quote.held_quantity)} neste vencimento.
              </p>
            )}

            {preview.error ? (
              <ErrorState
                title="Não deu para conferir a ordem"
                description="Atualize a prévia antes de enviar."
                error={preview.error}
                onRetry={() => void preview.refetch()}
              />
            ) : preview.data ? (
              <Summary quote={quote} preview={preview.data} />
            ) : (
              <Skeleton className="h-44" />
            )}

            {preview.isPlaceholderData && (
              <p role="status" className="text-sm text-muted-foreground">
                Conferindo a ordem…
              </p>
            )}
            {preview.data?.refusal && !preview.isPlaceholderData && (
              <Alert variant="warning">
                <AlertDescription>{preview.data.refusal}</AlertDescription>
              </Alert>
            )}

            <DisabledHint reason={submit.isPending ? null : (preview.data?.refusal ?? null)} className="flex *:flex-1">
              <Button
                type="button"
                size="lg-wrap"
                variant={tone === "personal" ? (selling ? "destructive" : "success") : tone}
                disabled={!canSend || submit.isPending}
                onClick={() => submit.mutate(order)}
              >
                {submit.isPending && <Spinner />}
                {selling ? "Vender" : "Comprar"} {count} {who}
              </Button>
            </DisabledHint>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}

/** As contas da ordem, todas vindas da prévia do servidor. */
function Summary({ quote, preview }: { quote: Quote; preview: FutureContractPreview }) {
  const guaranteeChange = Number(preview.guarantee_change);
  const share = Number(quote.guarantee) / Number(quote.contract_value);

  return (
    <div className="grid gap-3">
      {Number(preview.quantity_after) === 0 ? (
        <p className="text-[13px]">Esta ordem fecha a sua posição.</p>
      ) : (
        <div className="grid grid-cols-2 gap-2">
          <Movement title="Subiu 1%" result={preview.rise_result} />
          <Movement title="Caiu 1%" result={preview.fall_result} />
        </div>
      )}
      <div>
        {preview.realized_result !== null && (
          <KeyValueRow label="Resultado do que fecha" value={displayResult(preview.realized_result)} />
        )}
        {guaranteeChange !== 0 && (
          <KeyValueRow
            label={
              <span className="inline-flex items-center gap-1">
                {guaranteeChange > 0 ? `Garantia presa (${displayPercent(share, 0)})` : "Garantia que volta"}
                <InfoHint label="O que é a garantia" topic="futures-settlement">
                  Uma parte do valor movimentado que sai do caixa enquanto o contrato está aberto e volta quando ele
                  fecha. É refeita todo pregão com o preço do dia.
                </InfoHint>
              </span>
            }
            value={displayMoney(Math.abs(guaranteeChange))}
            className="font-semibold"
          />
        )}
        <KeyValueRow label="Valor movimentado" value={displayMoney(preview.contract_value)} />
        {preview.fund_room && Number(preview.fund_room.added) > 0 && (
          <KeyValueRow
            label="Do limite da gestora"
            value={displayMoney(preview.fund_room.added)}
            note={`${displayMoney(preview.fund_room.used)} já usados de ${displayMoney(preview.fund_room.limit)}.`}
          />
        )}
        {Number(preview.cash_after) >= 0 && (
          <KeyValueRow label="Caixa depois" value={displayMoney(preview.cash_after)} />
        )}
        {preview.bearable_move !== null && (
          <BearableMove move={Number(preview.bearable_move)} long={Number(preview.quantity_after) > 0} />
        )}
      </div>
    </div>
  );
}

// Acima disso a queda ou a alta já é remota demais para a casa decimal dizer algo
const BEARABLE_CEILING = 0.5;
const BEARABLE_WARNING = 0.05;

/** Quanto o preço anda contra a posição até o caixa acabar e o jogo fechá-la. */
function BearableMove({ move, long }: { move: number; long: boolean }) {
  return (
    <KeyValueRow
      label={
        <span className="inline-flex items-center gap-1">
          O caixa aguenta uma {long ? "queda" : "alta"} de
          <InfoHint label="Quanto o caixa aguenta" topic="futures-settlement">
            Todo pregão o acerto do contrato sai do caixa e a garantia é refeita com o preço novo. Faltando caixa, o
            jogo vende antes a renda fixa que já pode ser resgatada. A conta olha só este contrato: o acerto dos outros
            sai do mesmo caixa.
          </InfoHint>
        </span>
      }
      value={move > BEARABLE_CEILING ? `mais de ${displayPercent(BEARABLE_CEILING, 0)}` : displayPercent(move, 1)}
      note="Além disso falta dinheiro para o acerto do dia. Sem repor até a abertura do pregão seguinte, o jogo fecha a posição."
      className={cn(move < BEARABLE_WARNING && "text-warning")}
      valueClassName="whitespace-nowrap"
    />
  );
}

/** O que a posição recebe ou paga se o preço andar 1% num sentido. */
function Movement({ title, result }: { title: string; result: string }) {
  const gain = Number(result) >= 0;
  return (
    <Card variant={gain ? "success-soft" : "destructive-soft"} size="sm">
      <CardContent>
        <div className="grid gap-0.5">
          <span className="text-xs text-muted-foreground">
            {title}: {gain ? "entra" : "sai"}
          </span>
          <b className={cn("font-mono text-base tabular-nums", gain ? "text-success" : "text-destructive")}>
            {displayResult(result, { whole: true })}
          </b>
        </div>
      </CardContent>
    </Card>
  );
}
