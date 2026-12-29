import { useNavigate } from "react-router-dom";
import { ChevronRight } from "lucide-react";
import { Badge } from "@/shared/components/ui/badge";
import { TableCell, TableRow } from "@/shared/components/ui/table";
import { CreditGradeMark } from "@/shared/components/credit-grade-mark";
import { InfoHint } from "@/shared/components/info-hint";
import { MetricHint } from "@/shared/components/metric-hint";
import { useEconomicIndicators } from "@/shared/hooks/queries/useEconomicIndicators";
import { displayTaxRange } from "@/shared/lib/income-tax";
import {
  displayDate,
  displayMoney,
  displayMonthName,
  displayPercent,
  parseLocalDate,
  timeToMaturity,
} from "@/shared/lib/utils/display";
import type { FixedIncomeListing } from "@/types";
import { breakEvenDollarRise } from "../lib/carry";
import { displayCap, isDollarAccount, isPermanentCdb, isRareOffer } from "../lib/daily-liquidity";
import { BREAK_EVEN, DOLLAR_ACCOUNT_TAX, FED_RATE } from "../lib/dollar-account-metrics";
import { INVESTMENT_TYPE_LABELS } from "../lib/labels";
import { assetRateLabel, isDebenture } from "@/shared/lib/fixed-income-rate";
import { offerTitle } from "../lib/offer-filters";

type OfferRowProps = {
  offer: FixedIncomeListing;
  /** Com a taxa equivalente escondida (modo Especialista) a coluna "Equivale hoje" não existe */
  showRate: boolean;
  /** Com o filtro "Na carteira" ligado a lista ganha o valor de hoje */
  showHeld: boolean;
  today: string | undefined;
};

/** Um título na lista de renda fixa; a linha inteira abre a página dele. */
export function OfferRow({ offer, showRate, showHeld, today }: OfferRowProps) {
  const navigate = useNavigate();
  const dollar = isDollarAccount(offer);

  return (
    <TableRow
      data-guided-target={`row:${offer.asset_uuid}`}
      onActivate={() => void navigate(`/fixed-income/${offer.asset_uuid}`)}
    >
      {/* Título */}
      <TableCell wrap>
        <TitleBlock offer={offer} showHeld={showHeld} />
      </TableCell>

      {/* Rentabilidade */}
      <TableCell wrap={dollar}>
        {dollar ? (
          <DollarRate offer={offer} showPrice={!showRate} />
        ) : (
          <span className="font-mono">{assetRateLabel(offer)}</span>
        )}
      </TableCell>

      {/* Equivale hoje */}
      {showRate && (
        <TableCell numeric wrap>
          {dollar ? (
            <DollarPrice offer={offer} />
          ) : (
            <span className="font-semibold">
              {offer.effective_annual_rate === null ? "—" : displayPercent(offer.effective_annual_rate)}
            </span>
          )}
        </TableCell>
      )}

      {/* Vencimento */}
      <TableCell wrap>
        {dollar ? (
          <div className="grid">
            <span>Sem vencimento</span>
            <span className="text-xs text-success">resgate a qualquer dia</span>
          </div>
        ) : (
          <div className="grid">
            <span className="font-mono">{displayDate(parseLocalDate(offer.maturity_date))}</span>
            {offer.daily_liquidity ? (
              <span className="text-xs text-success">resgate a qualquer dia</span>
            ) : (
              today && (
                <span className="text-xs text-muted-foreground">{timeToMaturity(offer.maturity_date, today)}</span>
              )
            )}
          </div>
        )}
      </TableCell>

      {/* Proteção */}
      <TableCell>
        {offer.credit_grade ? (
          <CreditGradeMark grade={offer.credit_grade} size="sm" />
        ) : offer.fgc_covered ? (
          <Badge variant="info">FGC</Badge>
        ) : (
          <span className="text-muted-foreground">—</span>
        )}
      </TableCell>

      {/* IR */}
      <TableCell>
        {offer.tax_exempt ? (
          <Badge variant="success">Isento</Badge>
        ) : dollar ? (
          <span className="inline-flex items-center gap-1 text-[13px] text-muted-foreground">
            {displayPercent(offer.income_tax_rate_at_maturity, 1, { trim: true })} do ganho
            <MetricHint metric={DOLLAR_ACCOUNT_TAX} />
          </span>
        ) : (
          <span className="text-[13px] text-muted-foreground">
            {displayTaxRange(offer.income_tax_rate_at_start, offer.income_tax_rate_at_maturity)}
          </span>
        )}
      </TableCell>

      {/* Vale hoje */}
      {showHeld && <TableCell numeric>{offer.held_value === null ? "—" : displayMoney(offer.held_value)}</TableCell>}

      <TableCell trailing>
        <ChevronRight className="size-4 text-muted-foreground" aria-hidden="true" />
      </TableCell>
    </TableRow>
  );
}

/** Quem emitiu, o tipo do título e o que o distingue dos outros. */
function TitleBlock({ offer, showHeld }: { offer: FixedIncomeListing; showHeld: boolean }) {
  const dollar = isDollarAccount(offer);

  return (
    <div className="grid">
      <span className="flex flex-wrap items-center gap-x-2 gap-y-1 font-semibold">
        <span className="line-clamp-2 max-w-[300px]">{offerTitle(offer)}</span>
        {dollar && (
          <InfoHint label="Como funciona a conta em dólar">
            Rende o juro americano todo dia útil e volta ao caixa em qualquer pregão, pelo dólar do dia.
          </InfoHint>
        )}
        {offer.profession_offer && (
          <Badge variant="profession" size="sm">
            Da sua profissão
          </Badge>
        )}
        {offer.held_value !== null && !showHeld && (
          <Badge variant="info" size="sm">
            Na carteira
          </Badge>
        )}
      </span>
      <span className="text-xs text-muted-foreground">
        {dollar
          ? "Dólar · juro americano"
          : isDebenture(offer)
            ? "Debênture"
            : INVESTMENT_TYPE_LABELS[offer.investment_type]}
        {offer.ticker && (
          <>
            {" · "}
            <span className="font-mono">{offer.ticker}</span>
          </>
        )}
        {offer.investment_type === "Debênture incentivada" && (
          <>
            {" · Incentivada "}
            <InfoHint label="O que é debênture incentivada">
              É a dívida de empresa de energia, saneamento ou transporte, que financia infraestrutura. Quem compra não
              paga imposto de renda, e por isso ela paga uma taxa menor.
            </InfoHint>
          </>
        )}
        {isPermanentCdb(offer) && " · sempre disponível"}
        {!offer.in_catalog && " · saiu do catálogo"}
      </span>
      {isRareOffer(offer) && offer.offered_until && offer.player_cap && (
        <span className="max-w-[300px] text-xs font-medium text-warning">
          oferta do catálogo de {displayMonthName(offer.offered_until)} · até {displayCap(offer.player_cap)} por jogador
        </span>
      )}
    </div>
  );
}

/** A conta em dólar rende o juro do Fed; sem a coluna "Equivale hoje", o preço do dólar fica aqui. */
function DollarRate({ offer, showPrice }: { offer: FixedIncomeListing; showPrice: boolean }) {
  const { data: indicators } = useEconomicIndicators();

  return (
    <div className="grid">
      <span className="font-mono">{indicators ? `${displayPercent(indicators.fed)} a.a.` : assetRateLabel(offer)}</span>
      <span className="flex items-center gap-1 text-xs text-muted-foreground">
        juro do Fed + dólar
        <MetricHint metric={FED_RATE} />
      </span>
      {showPrice && <DollarPrice offer={offer} />}
    </div>
  );
}

/** O dólar de hoje e quanto ele precisa subir para a conta empatar com o CDI. */
function DollarPrice({ offer }: { offer: FixedIncomeListing }) {
  const { data: indicators } = useEconomicIndicators();

  return (
    <div className="grid">
      <span className="font-mono font-semibold">{offer.fx_rate ? `US$ 1 = ${displayMoney(offer.fx_rate)}` : "—"}</span>
      {indicators && (
        <span className="font-sans text-xs text-muted-foreground">
          empata se o dólar subir {displayPercent(breakEvenDollarRise(indicators.cdi, indicators.fed), 1)}{" "}
          <MetricHint metric={BREAK_EVEN} />
        </span>
      )}
    </div>
  );
}
