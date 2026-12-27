import { useId, useState } from "react";
import { Link } from "react-router-dom";
import { addDays, format } from "date-fns";
import { CircleCheck } from "lucide-react";
import { AccountOriginNotice } from "@/shared/components/account-origin-notice";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { useFixedIncomeLock } from "@/shared/hooks/useTradeLock";
import { TradeLockNotice } from "@/shared/components/trade-lock-notice";
import { cn } from "@/shared/lib/utils";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Button } from "@/shared/components/ui/button";
import { Field, FieldLabel } from "@/shared/components/ui/field";
import { Input } from "@/shared/components/ui/input";
import { Progress } from "@/shared/components/ui/progress";
import { Spinner } from "@/shared/components/ui/spinner";
import { DisabledHint } from "@/shared/components/disabled-hint";
import { AmountShortcuts } from "@/shared/components/amount-shortcuts";
import { normalizeNumberString } from "@/shared/lib/utils";
import { formatMoney } from "@/shared/lib/utils/format";
import {
  displayDate,
  displayDollars,
  displayMoney,
  displayMoneyWhole,
  displayRateLabel,
  parseLocalDate,
} from "@/shared/lib/utils/display";
import type { FixedIncomeOffer, FixedIncomeQuote } from "@/types";
import { guidedTransport } from "@/shared/lib/guided-transport";
import { useBuyFixedIncome } from "@/shared/hooks/mutations/useBuyFixedIncome";
import { dollarPurchase } from "../lib/carry";
import { issuanceRefusal, purchaseRoom } from "../lib/purchase-room";

type InvestmentTicketProps = {
  assetId: string;
  offer: FixedIncomeOffer;
  amountText: string;
  onAmountChange: (text: string) => void;
  quote: FixedIncomeQuote;
};

/** Aba "Investir" da boleta: valor, caixa antes e depois e o que o título devolve. */
export function InvestmentTicket({ assetId, offer, amountText, onAmountChange, quote }: InvestmentTicketProps) {
  const formId = useId();
  const [touched, setTouched] = useState(false);
  const amount = Number(normalizeNumberString(amountText)) || 0;
  const overCash = amount > Number(quote.cash_before);
  const zero = amount <= 0;
  const cap = offer.player_cap === null ? null : Number(offer.player_cap);
  const applied = Number(quote.cap_used ?? 0);
  // Quanto ainda cabe no teto da oferta e no que resta da emissão do banco; sem os dois, cabe tudo
  const { room, limitedBy } = purchaseRoom(offer, applied);
  const overCap = amount > room;
  // Só a conta em dólar converte: o IOF do câmbio sai do valor e o resto compra dólares ao dólar de hoje
  const dollarBuy =
    offer.fx_rate && offer.fx_iof_rate ? dollarPurchase(amount, Number(offer.fx_rate), offer.fx_iof_rate) : null;

  const invest = useBuyFixedIncome(assetId);
  // Com o automático ligado a boleta fica só para leitura
  const tradeLock = useFixedIncomeLock();
  const locked = tradeLock !== null;
  // Com uma gestora ativa a ordem sai do caixa dela
  const { fund } = useActiveAccount();
  const cashLabel = fund ? "Caixa da gestora" : "Caixa";

  if (invest.isSuccess) {
    return (
      <div className="grid gap-3">
        <Alert variant="success">
          <CircleCheck />
          <AlertTitle>{displayMoney(amount)} aplicados</AlertTitle>
          <AlertDescription>
            <Link to="/portfolio" className="font-medium text-primary hover:text-primary-hover">
              Ver na carteira →
            </Link>
          </AlertDescription>
        </Alert>
        <Button
          variant="outline"
          onClick={() => {
            invest.reset();
            onAmountChange(formatMoney("0"));
            setTouched(false);
          }}
        >
          Investir mais
        </Button>
      </div>
    );
  }

  const invalid = touched && (zero || overCap || overCash);
  const errorText = zero
    ? "Digite quanto quer investir."
    : overCap && limitedBy === "issuance"
      ? issuanceRefusal(room)
      : overCap
        ? `Seu teto nesta oferta é ${displayMoney(cap ?? 0)} e você já aplicou ${displayMoney(applied)}: cabem mais ${displayMoney(room)}.`
        : `Você tem ${displayMoney(quote.cash_before)} em caixa.`;
  // Sem limite na oferta, o atalho "Tudo" leva ao caixa; com ele, "Máx" leva ao que cabe
  const maxLabel = limitedBy === null ? "Tudo" : "Máx";
  const limit = { cap: "teto", issuance: "emissão" } as const;

  // No tutorial guiado o roteiro diz se este valor serve neste título
  const guidedRefusal =
    guidedTransport()?.check(`/api/fixed-income/${assetId}/buy`, {
      method: "POST",
      body: { quantity: normalizeNumberString(amountText) },
      account: fund?.fund_id ?? undefined,
    }) ?? null;

  const canSubmit = !locked && !zero && !overCash && !overCap && !invest.isPending && guidedRefusal === null;
  const submit = () => invest.mutate({ quantity: normalizeNumberString(amountText) });

  return (
    <>
      {tradeLock && <TradeLockNotice lock={tradeLock} />}
      <div inert={locked} className={cn("grid gap-4", locked && "opacity-55")}>
        {!locked && <AccountOriginNotice />}
        {offer.available !== null && (
          <p className="rounded-lg bg-subtle px-3 py-2.5 text-xs text-muted-foreground">
            Restam <b className="font-mono text-foreground">{displayMoney(offer.available)}</b> nesta emissão: o banco
            vende um volume por vez.
          </p>
        )}
        {cap !== null && offer.offered_until && (
          <RareOfferCap cap={cap} applied={applied} room={room} offeredUntil={offer.offered_until} />
        )}

        <form
          id={formId}
          onSubmit={(event) => {
            event.preventDefault();
            if (canSubmit) submit();
          }}
        >
          <Field data-invalid={invalid} data-guided-target="invest-amount">
            <FieldLabel htmlFor="invest-amount">Quanto investir</FieldLabel>
            <Input
              id="invest-amount"
              autoFocus
              fieldSize="xl"
              numeric
              inputMode="decimal"
              value={amountText}
              aria-invalid={invalid}
              onChange={(e) => {
                setTouched(true);
                onAmountChange(formatMoney(e.target.value));
              }}
            />
            {/* Atalhos: o máximo é o que cabe no caixa e no limite da oferta */}
            <AmountShortcuts
              kind="fixed-income-invest"
              defaultMode="money"
              value={amountText}
              onChange={(text) => {
                setTouched(true);
                onAmountChange(text);
              }}
              max={Number(quote.max_amount)}
              baseLabel={
                limitedBy === null ? "do caixa" : `do que cabe ${limitedBy === "cap" ? "no teto" : "na emissão"}`
              }
              limitLabel={limitedBy === null ? "caixa" : limit[limitedBy]}
              fixed={[1000, 5000, 10000]}
              maxLabel={maxLabel}
              disabled={locked}
              error={(invalid && errorText) || (!zero && guidedRefusal)}
            />
          </Field>
        </form>

        <dl className="grid gap-1.5 border-t border-muted pt-3 text-[13px]">
          <div className="flex justify-between">
            <dt className="text-muted-foreground">{cashLabel} agora</dt>
            <dd className="font-mono">{displayMoney(quote.cash_before)}</dd>
          </div>
          <div className="flex justify-between">
            <dt className="text-muted-foreground">{cashLabel} depois</dt>
            <dd className="font-mono">{overCash || overCap ? "—" : displayMoney(quote.cash_after)}</dd>
          </div>
          {offer.fx_rate && dollarBuy && (
            <div className="flex justify-between gap-3">
              <dt className="text-muted-foreground">Você compra</dt>
              <dd className="text-right font-mono">
                {zero || overCash || overCap
                  ? "—"
                  : `${displayDollars(dollarBuy.dollars)} a ${displayMoney(offer.fx_rate)}`}
                {!zero && (
                  <span className="block text-xs text-muted-foreground">
                    IOF de câmbio de {displayMoney(dollarBuy.iof)}
                  </span>
                )}
              </dd>
            </div>
          )}
          {offer.daily_liquidity ? (
            <div className="flex justify-between gap-3">
              <dt className="text-muted-foreground">Rende</dt>
              <dd className="text-right font-mono">
                {displayRateLabel(offer.rate_index, offer.interest_rate)} até você resgatar
              </dd>
            </div>
          ) : (
            quote.net_amount !== null && (
              <div className="flex justify-between">
                <dt className="text-muted-foreground">
                  Resgate líquido em {displayDate(parseLocalDate(quote.redemption_date))}
                </dt>
                <dd className="font-mono font-semibold">{zero ? "—" : displayMoney(quote.net_amount)}</dd>
              </div>
            )
          )}
        </dl>

        {quote.bank_guarantee && <BankGuarantee guarantee={quote.bank_guarantee} />}

        <DisabledHint
          reason={canSubmit || locked || invest.isPending ? null : (guidedRefusal ?? errorText)}
          className="flex *:flex-1"
        >
          <Button
            type="submit"
            form={formId}
            data-guided-target="invest-submit"
            size="lg"
            variant={fund ? "fund" : "success"}
            disabled={!canSubmit}
          >
            {invest.isPending && <Spinner />}
            {invest.isPending ? "Investindo…" : invalid && !zero ? "Investir" : `Investir ${displayMoney(amount)}`}
          </Button>
        </DisabledHint>
      </div>
    </>
  );
}

/** O que acontece com o dinheiro se o banco do título quebrar. */
function BankGuarantee({ guarantee }: { guarantee: NonNullable<FixedIncomeQuote["bank_guarantee"]> }) {
  const limit = displayMoneyWhole(guarantee.limit);
  const over = Number(guarantee.excess) > 0;
  return (
    <Alert variant={guarantee.at_risk || guarantee.owner || over ? "warning" : "muted"} size="sm">
      {guarantee.at_risk && <AlertTitle>Este banco está abaixo da Basileia mínima e pode quebrar</AlertTitle>}
      <AlertDescription>
        {guarantee.owner ? (
          "Este banco é seu, e o FGC não cobre o dono: se ele quebrar, o que você aplicar aqui depende só do que sobrar."
        ) : (
          <>
            Se o banco quebrar, o FGC cobre até {limit} por conta neste banco.
            {over && ` ${displayMoney(guarantee.excess)} deste valor passam disso e dependem do que sobrar do banco.`}
          </>
        )}
      </AlertDescription>
    </Alert>
  );
}

/** Teto por jogador da oferta rara: quanto já foi aplicado, quanto cabe e até quando fica no catálogo. */
function RareOfferCap({
  cap,
  applied,
  room,
  offeredUntil,
}: {
  cap: number;
  applied: number;
  room: number;
  offeredUntil: string;
}) {
  const until = parseLocalDate(offeredUntil);
  return (
    <div className="grid gap-2 rounded-lg border border-warning/30 bg-warning-soft/40 px-3 py-2.5 text-xs">
      <div className="flex items-baseline justify-between gap-3">
        <b className="font-semibold text-warning">Oferta rara · teto por jogador</b>
        <span className="font-mono font-medium text-warning">até {displayDate(until)}</span>
      </div>
      <Progress
        value={cap > 0 ? Math.min(applied / cap, 1) * 100 : 0}
        size="sm"
        indicatorTone="warning"
        aria-label="Quanto do teto da oferta você já aplicou"
      />
      <span>
        Você já aplicou <b className="font-mono">{displayMoneyWhole(applied)}</b> do seu teto de{" "}
        <b className="font-mono">{displayMoneyWhole(cap)}</b>: dá pra aplicar mais{" "}
        <b className="font-mono">{displayMoneyWhole(room)}</b>. Some quando o catálogo virar, em{" "}
        {format(addDays(until, 1), "dd/MM")}.
      </span>
    </div>
  );
}
