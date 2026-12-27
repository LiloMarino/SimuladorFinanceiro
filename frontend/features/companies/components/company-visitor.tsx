import { TriangleAlert } from "lucide-react";
import { Link } from "react-router-dom";
import { Kpi } from "@/shared/components/kpi";
import { MetricLabel } from "@/shared/components/metric-hint";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import { Badge } from "@/shared/components/ui/badge";
import { Card } from "@/shared/components/ui/card";
import usePageLabel from "@/shared/hooks/usePageLabel";
import { displayIsoDate } from "@/shared/lib/utils/display";
import type { CompanySectorInfo, CompanySummary } from "@/types";
import { SECTORS } from "../lib/company-labels";
import { MARKET_SHARE } from "../lib/company-metrics";
import { SectorCard } from "./sector-card";

const CELL = "px-4 py-3.5 nth-[2n]:border-l xl:not-first:border-l";

type CompanyVisitorProps = {
  company: CompanySummary;
  /** O mercado do setor da empresa hoje */
  sector: CompanySectorInfo | null;
};

/** A empresa de outro jogador: o que a sala vê dela, sem as decisões do dono. */
export function CompanyVisitor({ company, sector }: CompanyVisitorProps) {
  usePageLabel(company.name);
  const broken = company.broken_on !== null;

  return (
    <div className="grid gap-5">
      {/* Cabeçalho */}
      <header className="grid gap-1">
        <h1 className="flex flex-wrap items-center gap-2 text-2xl font-bold">
          {company.name}
          <Badge variant="company">{company.ticker}</Badge>
        </h1>
        <p className="text-[13px] text-muted-foreground">
          Empresa de {company.owner_nickname}, no setor {SECTORS[company.sector].label.toLowerCase()}. O preço, a
          produção e as fábricas são decisões do dono.
        </p>
      </header>

      {broken && company.broken_on && (
        <Alert variant="destructive">
          <TriangleAlert />
          <AlertDescription>
            <b className="font-semibold">A empresa quebrou em {displayIsoDate(company.broken_on)}.</b> Ela saiu do
            mercado do setor.
          </AlertDescription>
        </Alert>
      )}

      <Card size="flush">
        <div className="grid grid-cols-2 xl:grid-cols-4">
          <Kpi
            className={CELL}
            label={<MetricLabel metric={MARKET_SHARE} />}
            value={broken ? "—" : MARKET_SHARE.format(company.market_share)}
            note={`do que o setor ${SECTORS[company.sector].label.toLowerCase()} vendeu no último mês`}
          />
          <Kpi
            className={CELL}
            label="Nota de risco"
            value={company.grade ?? "—"}
            note={
              company.grade === null ? "ainda sem histórico para dar nota" : "quanto mais perto de AAA, mais segura"
            }
          />
          <Kpi className={CELL} label="Fundada em" value={displayIsoDate(company.founded_on)} />
          <Kpi
            className={CELL}
            label="Ações"
            value={company.listed ? "Na bolsa" : "Fechada"}
            note={
              company.listed ? (
                <Link className="font-semibold text-primary" to={`/variable-income/${company.ticker}`}>
                  ver na renda variável
                </Link>
              ) : (
                "o dono ainda não abriu o capital"
              )
            }
          />
        </div>
      </Card>

      {sector && <SectorCard sector={sector} />}
    </div>
  );
}
