import { useState } from "react";
import { Link } from "react-router-dom";
import { ArrowLeft, ShieldOff, TriangleAlert } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { CreditGradeMark } from "@/shared/components/credit-grade-mark";
import { InfoHint } from "@/shared/components/info-hint";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { usePortfolio } from "@/shared/hooks/queries/usePortfolio";
import { displayTaxRange } from "@/shared/lib/income-tax";
import { displayDate, displayMoney, displayPercent, parseLocalDate, timeToMaturity } from "@/shared/lib/utils/display";
import type { CreditGrade, DebentureHolding, FixedIncomeOffer } from "@/types";
import { useDebentureMarket } from "../hooks/queries/useDebentureMarket";
import { defaultRiskSentence } from "../lib/debentures";
import { assetRateLabel } from "@/shared/lib/fixed-income-rate";
import { DebentureBuyCard } from "./debenture-buy-card";
import { DebentureSellDialog } from "./debenture-sell-dialog";

type DebentureDetailProps = {
  offer: FixedIncomeOffer & { credit_grade: CreditGrade };
  today: string;
};

/** A página de uma debênture: a ficha, o risco de calote, o que o jogador tem e a compra ao lado. */
export function DebentureDetail({ offer, today }: DebentureDetailProps) {
  const { data: market } = useDebentureMarket();
  const { data: portfolio } = usePortfolio({ activeAccount: true });
  const holding = market?.holdings.find((item) => item.asset_uuid === offer.asset_uuid);
  const forSale = offer.in_catalog && offer.defaulted_on === null;
  // Depois do calote o título vira crédito, e o cartão só tem o que dizer com a posição ainda aberta
  const holdingCard = market && (holding || !offer.defaulted_on) && <HoldingCard holding={holding} />;

  return (
    <>
      {/* Cabeçalho */}
      <header className="grid gap-1.5">
        <Button
          variant="link"
          size="sm"
          nativeButton={false}
          render={<Link to="/fixed-income" />}
          className="justify-self-start"
        >
          <ArrowLeft />
          Renda fixa
        </Button>
        <h1 className="text-[26px] font-bold">{offer.issuer}</h1>
        <div className="flex flex-wrap items-center gap-2">
          <Badge variant="secondary">Debênture</Badge>
          {offer.ticker && <Badge variant="info">{offer.ticker}</Badge>}
          <Badge variant="warning">Sem FGC</Badge>
          {offer.investment_type === "Debênture incentivada" && (
            <span className="flex items-center gap-1">
              <Badge variant="success">Incentivada</Badge>
              <InfoHint label="O que é debênture incentivada">
                É a dívida de empresa de energia, saneamento ou transporte, que financia infraestrutura. Quem compra não
                paga imposto de renda, e por isso ela paga uma taxa menor.
              </InfoHint>
            </span>
          )}
        </div>
      </header>

      {/* Calote: a emissão acabou */}
      {offer.defaulted_on && (
        <Alert variant="destructive">
          <TriangleAlert />
          <AlertTitle>A empresa deu calote em {displayDate(parseLocalDate(offer.defaulted_on))}</AlertTitle>
          <AlertDescription>
            Ninguém compra mais esta debênture. Quem a tinha recebe o que o acordo com os credores pagar, e a escolha
            aparece no topo da Renda fixa.
          </AlertDescription>
        </Alert>
      )}

      <div className="grid items-start gap-5 lg:grid-cols-[minmax(0,1fr)_360px]">
        <div className="grid gap-5">
          <TitleCard offer={offer} today={today} />

          {/* Risco de calote */}
          {offer.defaulted_on === null && (
            <Card>
              <CardHeader>
                <CardTitle>Se a empresa não pagar</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid gap-3">
                  <div className="flex items-center gap-3 text-[13px]">
                    <CreditGradeMark grade={offer.credit_grade} size="sm" />
                    <span>{defaultRiskSentence(offer)}</span>
                  </div>
                  <Alert variant="warning" size="sm">
                    <ShieldOff />
                    <AlertDescription>
                      Sem FGC: num calote, você recebe o que o acordo com os credores pagar.
                    </AlertDescription>
                  </Alert>
                </div>
              </CardContent>
            </Card>
          )}

          {forSale && holdingCard}
        </div>

        {/* Ao lado: a compra; fora de venda, o que o jogador tem */}
        {forSale ? <DebentureBuyCard offer={offer} cash={portfolio?.cash} /> : holdingCard}
      </div>
    </>
  );
}

/** A ficha do título. */
function TitleCard({ offer, today }: DebentureDetailProps) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>O título</CardTitle>
      </CardHeader>
      <CardContent>
        <div>
          <KeyValueRow label="Rende" value={`${assetRateLabel(offer)} ao ano`} />
          {offer.effective_annual_rate !== null && (
            <KeyValueRow label="Equivale hoje a" value={`${displayPercent(offer.effective_annual_rate)} ao ano`} />
          )}
          <KeyValueRow
            label="Vencimento"
            value={`${displayDate(parseLocalDate(offer.maturity_date))}, ${timeToMaturity(offer.maturity_date, today)}`}
          />
          <KeyValueRow label="Resgate" value="só no vencimento, ou vendendo pelo preço do dia" />
          <KeyValueRow
            label="Imposto de renda"
            value={
              offer.tax_exempt
                ? "Isento"
                : `${displayTaxRange(offer.income_tax_rate_at_start, offer.income_tax_rate_at_maturity)} do ganho`
            }
          />
          {offer.offered_until && (
            <KeyValueRow
              label="À venda até"
              value={offer.in_catalog ? displayDate(parseLocalDate(offer.offered_until)) : "encerrada"}
            />
          )}
        </div>
      </CardContent>
    </Card>
  );
}

/** O que o jogador tem nesta debênture, com a venda pelo preço do dia. */
function HoldingCard({ holding }: { holding: DebentureHolding | undefined }) {
  const [selling, setSelling] = useState(false);

  return (
    <Card>
      <CardHeader>
        <CardTitle>O que você tem</CardTitle>
      </CardHeader>
      <CardContent>
        {holding ? (
          <div className="grid gap-3">
            <div>
              <KeyValueRow label="Aplicado" value={displayMoney(holding.invested)} />
              <KeyValueRow label="Vale hoje" value={displayMoney(holding.market_value)} />
              <KeyValueRow
                label="Nota na compra"
                value={<CreditGradeMark grade={holding.grade_at_purchase} size="sm" />}
              />
            </div>
            <Button variant="outline" className="justify-self-start" onClick={() => setSelling(true)}>
              Vender
            </Button>
          </div>
        ) : (
          <span className="text-[13px] text-muted-foreground">Você não tem esta debênture.</span>
        )}
        {selling && holding && <DebentureSellDialog holding={holding} onClose={() => setSelling(false)} />}
      </CardContent>
    </Card>
  );
}
