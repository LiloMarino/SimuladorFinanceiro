import type { ComponentProps } from "react";
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from "@/shared/components/ui/alert-dialog";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { MetricHint } from "@/shared/components/metric-hint";
import { Spinner } from "@/shared/components/ui/spinner";
import { CALL_PRICE_METRIC } from "@/shared/lib/leverage-metrics";
import { displayMoney, displayPercent, displayQuantity } from "@/shared/lib/utils/display";
import type { LeveragePreview } from "@/types";
import { shortGuaranteeRow, trailingDividendRow } from "../lib/leverage-text";

/** O quanto o preço anda no exemplo de risco que a confirmação mostra. */
const RISK_MOVE = 0.2;

type LeverageConfirmDialogProps = {
  ticker: string;
  /** A operação que a ordem abre; nulo com o diálogo fechado */
  leverage: LeveragePreview | null;
  /** A ordem sai da conta de uma gestora: o texto fala dela, e não do jogador */
  byFund?: boolean;
  pending: boolean;
  onCancel: () => void;
  onConfirm: () => void;
  /** Onde o diálogo é montado; sem ele, o corpo da página */
  container?: ComponentProps<typeof AlertDialogContent>["container"];
};

/** O que a venda a descoberto ou a compra com margem pede do jogador, e o risco dela, antes de a ordem sair. */
export function LeverageConfirmDialog({
  ticker,
  leverage,
  pending,
  onCancel,
  onConfirm,
  container,
  byFund = false,
}: LeverageConfirmDialogProps) {
  return (
    <AlertDialog open={leverage !== null} onOpenChange={(open) => !open && !pending && onCancel()}>
      <AlertDialogContent container={container}>
        {leverage && (
          <Body ticker={ticker} leverage={leverage} byFund={byFund} pending={pending} onConfirm={onConfirm} />
        )}
      </AlertDialogContent>
    </AlertDialog>
  );
}

function Body({
  ticker,
  leverage,
  pending,
  onConfirm,
  byFund,
}: Pick<LeverageConfirmDialogProps, "ticker" | "pending" | "onConfirm"> & {
  leverage: LeveragePreview;
  byFund: boolean;
}) {
  const short = leverage.side === "short";
  const quantity = displayQuantity(leverage.quantity);
  const value = Number(leverage.value);
  const price = value / Number(leverage.quantity);
  const own = Number(leverage.own_cash) + Number(leverage.own_fi);
  const loss = value * RISK_MOVE;
  const guarantee = short ? shortGuaranteeRow(leverage, byFund) : null;
  const dividends = short ? trailingDividendRow(leverage, byFund) : null;
  // Quem opera e de quem é a parte posta na operação
  const who = byFund ? "a gestora" : "você";
  const Who = byFund ? "A gestora" : "Você";
  const share = byFund ? "parte da gestora" : "sua parte";
  const Share = byFund ? "Parte da gestora" : "Sua parte";

  // O exemplo de risco: a alta que machuca quem vendeu, a queda que machuca quem comprou
  const risk = short
    ? `Se ${ticker} subir ${displayPercent(RISK_MOVE, 0)}, de ${displayMoney(price)} para ${displayMoney(price * (1 + RISK_MOVE))}, ${who} perde ${displayMoney(loss)}. A alta não tem teto, e a perda pode passar da garantia.`
    : `Se ${ticker} cair ${displayPercent(RISK_MOVE, 0)}, de ${displayMoney(price)} para ${displayMoney(price * (1 - RISK_MOVE))}, ${who} perde ${displayMoney(loss)}${own > 0 ? `, ${displayPercent(loss / own, 0)} da ${share} de ${displayMoney(own)}` : ""}. O empréstimo segue a pagar por inteiro.`;

  return (
    <>
      <AlertDialogHeader>
        <AlertDialogTitle>
          {short ? `Vender ${quantity} ${ticker} a descoberto?` : `Comprar ${quantity} ${ticker} com margem?`}
        </AlertDialogTitle>
        <AlertDialogDescription>
          {Who}{" "}
          {short
            ? "vende ações emprestadas de outros jogadores e precisa recomprá-las depois. Ganha se o preço cair e perde se subir."
            : "paga uma parte e toma o resto emprestado, com juros. Ganha mais se o preço subir e perde mais se cair."}
        </AlertDialogDescription>
      </AlertDialogHeader>

      <div>
        <KeyValueRow label={short ? "Valor vendido" : "Valor da compra"} value={displayMoney(leverage.value)} />
        {!short && <KeyValueRow label="Empréstimo" value={displayMoney(leverage.loan)} />}
        <KeyValueRow
          label={short ? "Aluguel por mês" : "Juros por mês"}
          value={displayMoney(leverage.monthly_cost)}
          note={short ? "Cobrado a cada pregão, sobre o valor vendido." : "Cobrado a cada pregão, sobre o empréstimo."}
        />
        {guarantee && <KeyValueRow label="Garantia" value={guarantee.value} note={guarantee.note} />}
        {!short && (
          <KeyValueRow
            label={`${Share}: do ${byFund ? "caixa dela" : "seu caixa"}`}
            value={displayMoney(leverage.own_cash)}
          />
        )}
        {!short && Number(leverage.own_fi) > 0 && (
          <KeyValueRow
            label={`${Share}: renda fixa bloqueada`}
            value={displayMoney(leverage.own_fi)}
            note="Continua rendendo, mas não dá para resgatar enquanto durar a operação."
          />
        )}
        {dividends && <KeyValueRow label={`${Who} paga os proventos`} value={dividends.value} note={dividends.note} />}
        {leverage.call_price !== null && (
          <KeyValueRow
            label={
              <span className="inline-flex items-center gap-1">
                Chamada de margem {short ? "acima de" : "abaixo de"}
                <MetricHint metric={CALL_PRICE_METRIC} />
              </span>
            }
            value={displayMoney(leverage.call_price)}
          />
        )}
      </div>

      <p className="text-[13px] text-warning">{risk}</p>
      {leverage.note !== null && <p className="text-[13px] text-warning">{leverage.note}</p>}

      <AlertDialogFooter>
        <AlertDialogCancel size="sm" disabled={pending}>
          Cancelar
        </AlertDialogCancel>
        <AlertDialogAction size="sm" disabled={pending} onClick={onConfirm}>
          {pending && <Spinner />}
          {short ? "Vender a descoberto" : "Comprar com margem"}
        </AlertDialogAction>
      </AlertDialogFooter>
    </>
  );
}
