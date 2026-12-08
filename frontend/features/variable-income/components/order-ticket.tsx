import { useState } from "react";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Spinner } from "@/shared/components/ui/spinner";
import { DisabledHint } from "@/shared/components/disabled-hint";
import { PersonalAccountNotice } from "@/shared/components/personal-account-notice";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { accountTone, isManagedFundAccount, isSovereignAccount } from "@/shared/lib/active-account";
import { useTradeLock } from "@/shared/hooks/useTradeLock";
import { TradeLockNotice } from "@/shared/components/trade-lock-notice";
import { ErrorState } from "@/shared/components/error-state";
import { cn } from "@/shared/lib/utils";
import { isLeverageable } from "@/shared/lib/asset-class";
import { displayMoney } from "@/shared/lib/utils/display";
import { closePositionOf } from "@/shared/lib/close-position";
import type { AssetClass, FundDetails } from "@/types";
import { useOrderPreview } from "../hooks/queries/useOrderPreview";
import { usePortfolioPosition } from "../hooks/queries/usePortfolioPosition";
import { useOrderTicketState } from "../hooks/useOrderTicketState";
import {
  closeShortcutOf,
  MANAGED_FUND_QUOTA_REFUSAL,
  readOrderTicket,
  ticketBadgesOf,
} from "../lib/order-ticket-reading";
import { orderBodyOf, shortcutEventOf, type OrderPrefill } from "../lib/order-ticket-state";
import { orderFieldId } from "../lib/order-field-id";
import { ticketAccountHeading, ticketAccountSubmitLabel } from "../lib/order-ticket-account";
import { FundQuotaBlock } from "./fund-quota-block";
import { LeverageConfirmDialog } from "./leverage-confirm-dialog";
import {
  OrderActionToggle,
  OrderExecutionToggle,
  OrderLimitField,
  OrderMarginField,
  OrderSizeField,
  OrderTriggerField,
  OrderTriggerSwitch,
} from "./order-ticket-fields";
import { OrderSummary, SummarySkeleton } from "./order-summary";
import { TaxEstimate } from "./order-tax-estimate";
import { SovereignCashNotice } from "./sovereign-cash-notice";
import { SovereignStake } from "./sovereign-stake";
import { TicketAccountBand } from "./ticket-account-band";
import { TicketBadges } from "./ticket-badges";
import { useSubmitOrder } from "@/features/variable-income/hooks/mutations/useSubmitOrder";

type OrderTicketProps = {
  ticker: string;
  assetClass: AssetClass;
  /** Último fechamento: a referência de hoje sob o preço limite */
  todayPrice: number;
  prefill?: OrderPrefill | undefined;
  /** A gestora dona da cota; só existe quando o ativo é cota de gestora */
  fund?: FundDetails | undefined;
  /** Boleta estreita do diálogo do gráfico: mais densa e com ids próprios */
  compact?: boolean;
};

const PERSONAL_QUOTA_NOTICE = "Cota de gestora se compra na sua carteira pessoal.";

/** Boleta: escolhe a ordem e mostra, antes de enviar, o que ela faz com o caixa e o IR. */
export function OrderTicket({
  ticker,
  assetClass,
  todayPrice,
  prefill,
  fund: quotaFund,
  compact = false,
}: OrderTicketProps) {
  // Só a conta pessoal vende a descoberto e compra com margem
  const { fund } = useActiveAccount();
  const canLeverage = fund === null && isLeverageable(assetClass);
  const { ticket, request, dispatch } = useOrderTicketState(assetClass, prefill, canLeverage);
  const { action, execution, triggered, pickSource, limitPrice, triggerPrice, byAmount, fractional, margin } = ticket;
  const [confirming, setConfirming] = useState(false);
  // O atalho de encerrar nasce da posição alavancada aberta, no lado da ordem que a desfaz
  const { data: position } = usePortfolioPosition(canLeverage ? ticker : undefined);
  const closeShortcut = closeShortcutOf(action, closePositionOf(position));

  const { preview, refused, error, isLoading, refetch } = useOrderPreview(ticker, request);
  const previewFailed = !!error || refused !== null;

  const submit = useSubmitOrder(ticker);
  // Com o automático ligado a boleta fica só para leitura
  const tradeLock = useTradeLock();
  const locked = tradeLock !== null;
  // Com uma gestora ou o Fundo Soberano ativo a ordem sai do caixa dele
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
    leverage,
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

  const badges = <TicketBadges badges={ticketBadgesOf(ticket)} />;

  const fillShortcut = (share: number) => {
    if (preview && ticket.requestMatches)
      dispatch(shortcutEventOf(share, { byAmount, fractional, cash, maxQuantity, margin }));
  };

  const sendOrder = (quantityOverride?: string, leveraged = false) =>
    submit.mutate(orderBodyOf(ticket, quantityOverride, leveraged), {
      onSuccess: () => dispatch({ type: "sent" }),
      onSettled: () => setConfirming(false),
    });

  // A ordem que abre venda a descoberto ou compra com margem sai só depois da confirmação
  const submitForm = () => {
    if (leverage) setConfirming(true);
    else sendOrder();
  };

  // A boleta da tela cheia é um painel chapado: campos no meio, resumo e botão presos ao pé
  const pane = compact;
  const gap = compact ? "gap-3" : "gap-4";

  const quotaNotice = !locked && quotaOnFundAccount && (
    <PersonalAccountNotice>
      {managedFundBuysQuota ? `${MANAGED_FUND_QUOTA_REFUSAL} ${PERSONAL_QUOTA_NOTICE}` : PERSONAL_QUOTA_NOTICE}
    </PersonalAccountNotice>
  );

  const fields = (
    <>
      <OrderActionToggle action={action} compact={compact} dispatch={dispatch} />
      <OrderExecutionToggle execution={execution} compact={compact} dispatch={dispatch} />

      {/* Quantidade ou valor */}
      <form
        id={orderFieldId("form", compact)}
        className={cn("grid", gap)}
        onSubmit={(event) => {
          event.preventDefault();
          if (canSubmit && !submit.isPending) submitForm();
        }}
      >
        <OrderSizeField
          ticket={ticket}
          value={byAmount ? amountShown : quantityShown}
          invalid={invalidSize}
          error={byAmount ? amountError : quantityError}
          hint={byAmount ? amountHint : quantityHint}
          compact={compact}
          dispatch={dispatch}
          onPick={fillShortcut}
          close={
            closeShortcut && {
              label: closeShortcut.label,
              onPick: () => dispatch({ type: "fillClose", quantity: closeShortcut.quantity }),
            }
          }
        />
        {execution === "limit" && !triggered && (
          <OrderLimitField
            value={ticket.limitText}
            limitPrice={limitPrice}
            selling={selling}
            todayPrice={todayPrice}
            pickSource={pickSource}
            afterTrigger={false}
            compact={compact}
            dispatch={dispatch}
          />
        )}
        <OrderTriggerSwitch triggered={triggered} compact={compact} dispatch={dispatch} />
        {triggered && (
          <div className={cn("grid border-l-2 border-border pl-3", gap)}>
            <OrderTriggerField
              execution={execution}
              action={action}
              value={ticket.triggerText}
              triggerPrice={triggerPrice}
              direction={triggerDirection}
              todayPrice={todayPrice}
              compact={compact}
              dispatch={dispatch}
            />
            {execution === "limit" && (
              <OrderLimitField
                value={ticket.limitText}
                limitPrice={limitPrice}
                selling={selling}
                todayPrice={todayPrice}
                pickSource={pickSource}
                afterTrigger
                compact={compact}
                dispatch={dispatch}
              />
            )}
          </div>
        )}
        {canLeverage && !selling && <OrderMarginField margin={margin} compact={compact} dispatch={dispatch} />}
      </form>
    </>
  );

  // Resumo da ordem e o estado da prévia que o alimenta
  const summary = (
    <>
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
      {preview ? (
        <OrderSummary
          preview={preview}
          selling={selling}
          execution={execution}
          triggered={triggered}
          byAmount={byAmount}
          overCash={overCash}
          quantityNumber={quantityNumber}
          ticker={ticker}
          cashLabel={cashLabel}
          showFundShare={!!fund && !sovereign}
          leverage={leverage}
          flush={pane}
        />
      ) : (
        !previewFailed && <SummarySkeleton rows={selling ? 2 : pane ? 3 : 4} flush={pane} />
      )}
    </>
  );

  const extras = (
    <>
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
    </>
  );

  const tax = selling && preview?.tax !== null && preview?.tax !== undefined && quantityNumber > 0 && (
    <TaxEstimate preview={preview} assetClass={assetClass} />
  );

  const sendButton = (
    <DisabledHint reason={submit.isPending ? null : blockedReason} className="flex *:flex-1">
      <Button
        type="submit"
        form={orderFieldId("form", compact)}
        size={pane ? "default" : "lg-wrap"}
        variant={tone === "personal" ? (selling ? "destructive" : "success") : tone}
        disabled={!canSubmit || submit.isPending}
      >
        {submit.isPending && <Spinner />}
        {fund ? ticketAccountSubmitLabel(fund, action, ticker) : submitLabel}
      </Button>
    </DisabledHint>
  );

  const notices = (
    <>
      {tradeLock && <TradeLockNotice lock={tradeLock} />}
      {sovereign && fund && <SovereignCashNotice account={fund} />}
    </>
  );

  return (
    <Card size={compact ? "sm" : "default"} variant={pane ? "pane" : tone === "personal" ? "default" : tone}>
      {/* Cabeçalho: a conta que opera ou o título da boleta pessoal */}
      {fund && tone !== "personal" && (
        <TicketAccountBand tone={tone} badges={pane ? null : badges}>
          {ticketAccountHeading(fund)}
        </TicketAccountBand>
      )}
      {(pane || !fund || tone === "personal") && (
        <CardHeader>
          <div className="flex flex-wrap items-center justify-between gap-x-3 gap-y-1">
            <div className="flex flex-wrap items-center gap-2">
              <CardTitle>Nova ordem</CardTitle>
              {badges}
            </div>
            {pane && preview && (
              <span className="text-[13px] text-muted-foreground">
                {cashLabel} <b className="font-mono font-semibold text-foreground">{displayMoney(cash)}</b>
              </span>
            )}
          </div>
        </CardHeader>
      )}

      {pane ? (
        <>
          <CardContent className="min-h-0 flex-1 overflow-y-auto">
            {notices}
            <div inert={locked} className={cn("grid", gap, locked && "mt-4 opacity-55")}>
              {quotaNotice}
              {fields}
              {extras}
            </div>
          </CardContent>
          <CardFooter inert={locked}>
            <div className={cn("grid w-full", gap, locked && "opacity-55")}>
              {summary}
              {tax}
              {sendButton}
            </div>
          </CardFooter>
        </>
      ) : (
        <CardContent>
          {notices}
          <div inert={locked} className={cn("grid", gap, locked && "mt-4 opacity-55")}>
            {quotaNotice}
            {fields}
            {summary}
            {extras}
            {tax}
            {sendButton}
          </div>
        </CardContent>
      )}

      {/* Confirmação da operação alavancada */}
      <LeverageConfirmDialog
        ticker={ticker}
        leverage={confirming ? leverage : null}
        pending={submit.isPending}
        onCancel={() => setConfirming(false)}
        onConfirm={() => sendOrder(undefined, true)}
      />
    </Card>
  );
}
