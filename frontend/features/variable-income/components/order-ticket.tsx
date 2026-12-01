import { Button } from "@/shared/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Spinner } from "@/shared/components/ui/spinner";
import { DisabledHint } from "@/shared/components/disabled-hint";
import { PersonalAccountNotice } from "@/shared/components/personal-account-notice";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { accountTone, isManagedFundAccount, isSovereignAccount } from "@/shared/lib/active-account";
import { useTradeLock } from "@/shared/hooks/useTradeLock";
import { TradeLockNotice } from "@/shared/components/trade-lock-notice";
import { ErrorState } from "@/shared/components/error-state";
import { cn } from "@/shared/lib/utils";
import type { AssetClass, FundDetails } from "@/types";
import { useOrderPreview } from "../hooks/queries/useOrderPreview";
import { useOrderTicketState } from "../hooks/useOrderTicketState";
import { MANAGED_FUND_QUOTA_REFUSAL, readOrderTicket } from "../lib/order-ticket-reading";
import { orderBodyOf, shortcutEventOf, type OrderPrefill } from "../lib/order-ticket-state";
import { hasLimit, hasTrigger } from "@/shared/lib/order-kind";
import { ticketAccountHeading, ticketAccountSubmitLabel } from "../lib/order-ticket-account";
import { FundQuotaBlock } from "./fund-quota-block";
import {
  NoPositionNotice,
  OrderActionToggle,
  OrderAdvanced,
  OrderKindToggle,
  OrderLimitField,
  OrderSizeField,
  OrderTriggerField,
} from "./order-ticket-fields";
import { OrderSummary, SummarySkeleton } from "./order-summary";
import { TaxEstimate } from "./order-tax-estimate";
import { SovereignCashNotice } from "./sovereign-cash-notice";
import { SovereignStake } from "./sovereign-stake";
import { TicketAccountBand } from "./ticket-account-band";
import { useSubmitOrder } from "@/features/variable-income/hooks/mutations/useSubmitOrder";

type OrderTicketProps = {
  ticker: string;
  assetClass: AssetClass;
  /** Último fechamento: a referência de hoje sob o preço limite */
  todayPrice: number;
  prefill?: OrderPrefill | undefined;
  /** A gestora dona da cota; só existe quando o ativo é cota de gestora */
  fund?: FundDetails | undefined;
};

const PERSONAL_QUOTA_NOTICE = "Cota de gestora se compra na sua carteira pessoal.";

/** Boleta: escolhe a ordem e mostra, antes de enviar, o que ela faz com o caixa e o IR. */
export function OrderTicket({ ticker, assetClass, todayPrice, prefill, fund: quotaFund }: OrderTicketProps) {
  const { ticket, request, dispatch } = useOrderTicketState(assetClass, prefill);
  const { action, kind, pickSource, limitPrice, triggerPrice, validity, byAmount, fractional } = ticket;

  const { preview, refused, error, isLoading, refetch } = useOrderPreview(ticker, request);
  const previewFailed = !!error || refused !== null;

  const submit = useSubmitOrder(ticker);
  // Com o automático ligado a boleta fica só para leitura
  const tradeLock = useTradeLock();
  const locked = tradeLock !== null;
  // Com uma gestora ou o Fundo Soberano ativo a ordem sai do caixa dele
  const { fund } = useActiveAccount();
  const sovereign = isSovereignAccount(fund);
  const tone = accountTone(fund);
  const cashLabel = sovereign ? "Caixa do fundo" : fund ? "Caixa da gestora" : "Caixa";
  const quotaOnFundAccount = quotaFund !== undefined && fund !== null;
  const managedFundBuysQuota = quotaOnFundAccount && isManagedFundAccount(fund);

  const {
    selling,
    submitLabel,
    sovereignNote,
    sovereignStake,
    maxQuantity,
    cash,
    quantityNumber,
    quantityShown,
    amountShown,
    overCash,
    invalidSize,
    noPosition,
    canSubmit,
    quantityHint,
    amountHint,
    quantityError,
    amountError,
    blockedReason,
    triggerDirection,
  } = readOrderTicket({
    ticket,
    ticker,
    preview,
    previewFailed,
    locked,
    sovereign,
    quotaOnFundAccount,
    managedFundBuysQuota,
    todayPrice,
  });

  const fillShortcut = (share: number) => {
    if (preview) dispatch(shortcutEventOf(share, { byAmount, fractional, cash, maxQuantity }));
  };

  const sendOrder = (quantityOverride?: string) =>
    submit.mutate(orderBodyOf(ticket, quantityOverride), { onSuccess: () => dispatch({ type: "sent" }) });

  return (
    <Card variant={tone === "personal" ? "default" : tone}>
      {/* Cabeçalho: a conta que opera ou o título da boleta pessoal */}
      {fund && tone !== "personal" ? (
        <TicketAccountBand tone={tone}>{ticketAccountHeading(fund)}</TicketAccountBand>
      ) : (
        <CardHeader>
          <CardTitle>Nova ordem</CardTitle>
        </CardHeader>
      )}
      <CardContent>
        {tradeLock && <TradeLockNotice lock={tradeLock} />}
        {sovereign && fund && <SovereignCashNotice account={fund} />}
        <div inert={locked} className={cn("grid gap-4", locked && "mt-4 opacity-55")}>
          {!locked && quotaOnFundAccount && (
            <PersonalAccountNotice>
              {managedFundBuysQuota ? `${MANAGED_FUND_QUOTA_REFUSAL} ${PERSONAL_QUOTA_NOTICE}` : PERSONAL_QUOTA_NOTICE}
            </PersonalAccountNotice>
          )}
          <OrderActionToggle action={action} dispatch={dispatch} />

          {noPosition ? (
            <NoPositionNotice ticker={ticker} />
          ) : (
            <>
              <OrderKindToggle kind={kind} dispatch={dispatch} />

              {/* Quantidade ou valor */}
              <form
                id="order-form"
                className="grid gap-4"
                onSubmit={(event) => {
                  event.preventDefault();
                  if (canSubmit && !submit.isPending) sendOrder();
                }}
              >
                <OrderSizeField
                  ticket={ticket}
                  value={byAmount ? amountShown : quantityShown}
                  invalid={invalidSize}
                  error={byAmount ? amountError : quantityError}
                  hint={byAmount ? amountHint : quantityHint}
                  dispatch={dispatch}
                  onPick={fillShortcut}
                />
                {hasTrigger(kind) && (
                  <OrderTriggerField
                    kind={kind}
                    action={action}
                    value={ticket.triggerText}
                    triggerPrice={triggerPrice}
                    direction={triggerDirection}
                    todayPrice={todayPrice}
                    dispatch={dispatch}
                  />
                )}
                {hasLimit(kind) && (
                  <OrderLimitField
                    value={ticket.limitText}
                    limitPrice={limitPrice}
                    selling={selling}
                    todayPrice={todayPrice}
                    pickSource={pickSource}
                    dispatch={dispatch}
                  />
                )}
              </form>

              {/* Ordem stop e validade */}
              <OrderAdvanced kind={kind} validity={validity} dispatch={dispatch} />

              {previewFailed && (
                <ErrorState
                  title="Não deu para conferir a ordem"
                  description={refused ?? "Atualize a prévia antes de enviar."}
                  error={error}
                  onRetry={() => void refetch()}
                />
              )}
              {(isLoading || !ticket.requestMatches) && (
                <p role="status" className="text-sm text-muted-foreground">
                  Conferindo a ordem…
                </p>
              )}

              {/* Resumo da ordem */}
              {preview ? (
                <OrderSummary
                  preview={preview}
                  selling={selling}
                  kind={kind}
                  byAmount={byAmount}
                  overCash={overCash}
                  quantityNumber={quantityNumber}
                  ticker={ticker}
                  cashLabel={cashLabel}
                  showFundShare={!!fund && !sovereign}
                />
              ) : (
                !previewFailed && <SummarySkeleton rows={selling ? 2 : 4} />
              )}

              {sovereignStake && <SovereignStake data={sovereignStake} />}

              {/* Cota da gestora */}
              {quotaFund && !quotaOnFundAccount && (
                <FundQuotaBlock
                  fund={quotaFund}
                  action={action}
                  price={ticket.requestMatches ? Number(preview?.price ?? 0) : 0}
                  quantity={byAmount ? Number(preview?.quantity ?? 0) : quantityNumber}
                  disabled={locked || submit.isPending || !ticket.requestMatches}
                  onSell={(size) => sendOrder(String(size))}
                />
              )}

              {/* Destino do que o fundo negocia */}
              {sovereignNote && <p className="text-xs text-muted-foreground">{sovereignNote}</p>}

              {selling && preview?.tax !== null && preview?.tax !== undefined && quantityNumber > 0 && (
                <TaxEstimate preview={preview} assetClass={assetClass} />
              )}

              <DisabledHint reason={submit.isPending ? null : blockedReason} className="flex *:flex-1">
                <Button
                  type="submit"
                  form="order-form"
                  size="lg"
                  variant={tone === "personal" ? (selling ? "destructive" : "success") : tone}
                  disabled={!canSubmit || submit.isPending}
                >
                  {submit.isPending && <Spinner />}
                  {fund ? ticketAccountSubmitLabel(fund, action, ticker) : submitLabel}
                </Button>
              </DisabledHint>
            </>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
