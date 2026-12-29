import { CircleCheck, Info, TriangleAlert } from "lucide-react";
import { useState } from "react";
import { AmountShortcuts } from "@/shared/components/amount-shortcuts";
import { CreditGradeMark } from "@/shared/components/credit-grade-mark";
import { Kpi } from "@/shared/components/kpi";
import { MarkedSlider } from "@/shared/components/marked-slider";
import { MetricHint } from "@/shared/components/metric-hint";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Field, FieldLabel } from "@/shared/components/ui/field";
import { Input } from "@/shared/components/ui/input";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import { useSettledValue } from "@/shared/hooks/useSettledValue";
import { displaySelicSpread, monthlyEquivalent } from "@/shared/lib/credit";
import { PRICE_TABLE, SPREAD } from "@/shared/lib/credit-metrics";
import { normalizeNumberString } from "@/shared/lib/utils";
import { formatMoney } from "@/shared/lib/utils/format";
import { displayMoney, displayPercent, toCentsString } from "@/shared/lib/utils/display";
import type { CreditOverview } from "@/types";
import { useLoanQuote } from "../hooks/queries/useLoanQuote";
import { suggestLender, type LenderSuggestion } from "../lib/loan-offers";
import { InstallmentsDialog } from "./installments-dialog";
import { LenderOptions } from "./lender-options";
import { PayrollOffer } from "./payroll-offer";
import { ReviewLoanDialog } from "./review-loan-dialog";
import { SignImpact } from "./sign-impact";

const MIN_TERM = 6;
const MAX_TERM = 60;
const DEFAULT_TERM = 24;
const DEFAULT_AMOUNT = 50_000;
const TERM_MARKS = [6, 12, 24, 36, 48, 60].map((months) => ({ value: months, label: String(months) }));

type LoanOfferCardProps = {
  overview: CreditOverview;
  /** A oferta só chega aqui com crédito disponível: spread e juro anual definidos (frações do ano) */
  spread: string;
  annualRate: string;
  /** O campo de valor recebe o foco quando a tela pede "Simular um empréstimo" */
  amountInputRef?: React.Ref<HTMLInputElement>;
  /** O Servidor ganha a aba "Consignado", exclusiva da profissão */
  payroll: boolean;
};

type OfferMode = "common" | "payroll";

/** "Novo empréstimo": valor, prazo, juro da nota e o que a parcela pede da carteira. */
export function LoanOfferCard({
  overview,
  spread,
  annualRate: annualRateText,
  amountInputRef,
  payroll,
}: LoanOfferCardProps) {
  const { offer } = overview;
  const [amountText, setAmountText] = useState(() =>
    formatMoney(toCentsString(String(Math.min(DEFAULT_AMOUNT, Math.floor(Number(offer.max_amount)))))),
  );
  // O credor que o jogador escolheu (nulo no crédito comum); sem escolha, vale o sugerido
  const [picked, setPicked] = useState<{ bankId: number | null }>();
  const [held, setHeld] = useState<LenderSuggestion>();
  const [termMonths, setTermMonths] = useState(DEFAULT_TERM);
  const [touched, setTouched] = useState(false);
  const [reviewing, setReviewing] = useState(false);
  const [listing, setListing] = useState(false);
  const [mode, setMode] = useState<OfferMode>("common");

  const amount = Number(normalizeNumberString(amountText)) || 0;

  // A consulta sai quando a digitação para
  const settledAmount = useSettledValue(amount, 300);
  const enabled = settledAmount > 0;
  // A primeira simulação traz as ofertas; a segunda detalha a do credor escolhido
  const market = useLoanQuote(String(settledAmount), termMonths, { enabled });
  const offers = market.preview?.offers ?? [];
  // O sugerido só se resolve com as ofertas do pedido que está na tela
  const suggestion = market.isPlaceholderData ? held : suggestLender(offers, `${settledAmount}/${termMonths}`, held);
  if (suggestion !== held) setHeld(suggestion);
  // O banco que sai da lista devolve a escolha ao sugerido
  const chosen =
    offers.find((item) => item.bank_id === picked?.bankId) ??
    offers.find((item) => item.bank_id === suggestion?.bankId);
  const selected = chosen?.bank_id ?? null;
  const detail = useLoanQuote(String(settledAmount), termMonths, {
    enabled: enabled && market.preview !== undefined,
    bankId: selected,
  });
  const quote = detail.preview;
  const quoteReady =
    quote !== undefined &&
    !detail.isPlaceholderData &&
    settledAmount === amount &&
    Number(quote.amount) === amount &&
    quote.term_months === termMonths &&
    quote.bank_id === selected;
  // O motivo do servidor vale para o que está na tela: enquanto a consulta nova não volta, ele sai
  const refusalOf = (read: typeof market) => (read.isPlaceholderData || settledAmount !== amount ? null : read.refused);
  const refusal = refusalOf(market) ?? refusalOf(detail);

  // O limite é o da simulação do credor escolhido, que não depende do valor nem do prazo
  const maxAmount = Number(quote?.bank_id === selected ? quote.max_amount : (chosen ?? offer).max_amount);
  // O excesso da simulação é o do limite de hoje
  const excess = quoteReady ? Number(quote.excess) : Math.max(amount - maxAmount, 0);
  const overLimit = excess > 0;
  // O credor que não empresta a esta conta, ou não tem com o que emprestar, diz por quê
  const closed = chosen !== undefined && maxAmount <= 0;
  const invalid = refusal !== null || closed || (touched && (amount <= 0 || overLimit));
  const amountError =
    refusal ??
    (closed
      ? `${chosen.unavailable}.`
      : overLimit
        ? chosen?.unavailable
          ? `${chosen.unavailable}.`
          : `Passa do seu limite em ${displayMoney(excess)}.`
        : amount <= 0 && touched
          ? "Digite quanto quer pegar."
          : null);

  const annualRate = Number(chosen?.annual_rate ?? annualRateText);
  const portfolioReturn = overview.portfolio_return_12m;
  const returnAlert =
    portfolioReturn === null
      ? ({ variant: "muted", Icon: Info } as const)
      : Number(portfolioReturn) >= annualRate
        ? ({ variant: "success", Icon: CircleCheck } as const)
        : ({ variant: "warning", Icon: TriangleAlert } as const);

  const setAmount = (text: string) => {
    setTouched(true);
    setAmountText(text);
  };

  return (
    <Card>
      <CardHeader className="grid-cols-[1fr_auto]">
        <CardTitle>Novo empréstimo</CardTitle>
        {payroll ? (
          <ToggleGroup
            variant="segmented"
            aria-label="Tipo de empréstimo"
            value={[mode]}
            onValueChange={(values) => values[0] && setMode(values[0] as OfferMode)}
          >
            <ToggleGroupItem value="common">Comum · {displaySelicSpread(spread)}</ToggleGroupItem>
            <ToggleGroupItem value="payroll">
              Consignado
              <Badge variant="profession" size="tag">
                Da sua profissão
              </Badge>
            </ToggleGroupItem>
          </ToggleGroup>
        ) : (
          <span className="flex items-center gap-2" data-loan-grade>
            <CreditGradeMark grade={overview.rating.grade} size="sm" />
            <Badge variant="secondary">{displaySelicSpread(spread)}</Badge>
          </span>
        )}
      </CardHeader>

      <CardContent>
        {payroll && mode === "payroll" ? (
          <PayrollOffer overview={overview} />
        ) : (
          <div className="grid gap-4">
            {/* Quem empresta */}
            {chosen && offers.length > 1 && (
              <LenderOptions offers={offers} chosen={chosen} onSelect={(bankId) => setPicked({ bankId })} />
            )}

            {/* Valor */}
            <Field data-invalid={invalid}>
              <FieldLabel htmlFor="loan-amount">Quanto você quer</FieldLabel>
              <Input
                id="loan-amount"
                ref={amountInputRef}
                fieldSize="xl"
                numeric
                inputMode="decimal"
                value={amountText}
                aria-invalid={invalid}
                onChange={(event) => setAmount(formatMoney(event.target.value))}
              />
              <AmountShortcuts
                kind="credit-loan"
                defaultMode="money"
                value={amountText}
                onChange={setAmount}
                max={maxAmount}
                baseLabel="do limite aqui"
                limitLabel="limite aqui"
                fixed={[1000, 5000, 10000]}
                moneyEnd="max"
                maxLabel="Máx"
                error={amountError}
              />
            </Field>

            {/* Prazo */}
            <div className="grid gap-2">
              <span className="flex justify-between text-sm font-medium">
                Prazo
                <span className="font-mono">{termMonths} meses</span>
              </span>
              <MarkedSlider
                aria-label="Prazo em meses"
                value={termMonths}
                onValueChange={setTermMonths}
                min={MIN_TERM}
                max={MAX_TERM}
                step={1}
                marks={TERM_MARKS}
              />
            </div>

            {/* Juro */}
            <div
              data-loan-rate
              className="flex flex-wrap items-center gap-2 rounded-lg bg-subtle px-3 py-2.5 text-[13px]"
            >
              <span className="inline-flex items-center gap-1">
                Juro <MetricHint metric={SPREAD} />
              </span>
              <b className="font-mono">{displayPercent(annualRate)} ao ano</b>
              <span className="text-muted-foreground">({displayPercent(monthlyEquivalent(annualRate))} ao mês)</span>
            </div>

            {/* O custo */}
            <div data-loan-cost className="grid gap-4 sm:grid-cols-2">
              <Kpi
                label={
                  <>
                    Parcela mensal <MetricHint metric={PRICE_TABLE} />
                  </>
                }
                value={quoteReady ? displayMoney(quote.installment) : "—"}
                note={
                  quoteReady
                    ? `${quote.term_months} vezes, todo dia ${quote.due_day}`
                    : refusal === null
                      ? "Calculando…"
                      : undefined
                }
              />
              <Kpi
                label="Juro no prazo todo"
                value={quoteReady ? displayMoney(quote.total_interest) : "—"}
                note={quoteReady ? `Você devolve ${displayMoney(quote.total_paid)}` : undefined}
              />
            </div>

            {/* A carteira contra o juro */}
            <Alert variant={returnAlert.variant}>
              <returnAlert.Icon />
              <AlertTitle>A carteira precisa render mais de {displayPercent(annualRate)} ao ano</AlertTitle>
              <AlertDescription>
                {portfolioReturn === null
                  ? "Menos de 12 meses de histórico para comparar."
                  : `Sua carteira rendeu ${displayPercent(portfolioReturn, 1)} em 12 meses.`}
              </AlertDescription>
            </Alert>

            {/* O que a assinatura muda */}
            <SignImpact overview={overview} amount={amount} quote={quoteReady ? quote : undefined} />

            {/* Ações */}
            <div className="flex justify-end gap-2">
              <Button variant="outline" disabled={!quoteReady} onClick={() => setListing(true)}>
                Ver as {termMonths} parcelas
              </Button>
              <Button disabled={!quoteReady || overLimit || amount <= 0} onClick={() => setReviewing(true)}>
                Revisar e assinar
              </Button>
            </div>
          </div>
        )}
      </CardContent>

      {quoteReady && (
        <>
          <InstallmentsDialog open={listing} onOpenChange={setListing} quote={quote} />
          <ReviewLoanDialog open={reviewing} onOpenChange={setReviewing} quote={quote} rating={overview.rating} />
        </>
      )}
    </Card>
  );
}
