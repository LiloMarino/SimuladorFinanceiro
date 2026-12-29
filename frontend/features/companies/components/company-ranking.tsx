import { useNavigate } from "react-router-dom";
import { MetricLabel } from "@/shared/components/metric-hint";
import { Badge } from "@/shared/components/ui/badge";
import { Card } from "@/shared/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import type { CompanyRanking as CompanyRankingData, CompanySectorRanking } from "@/types";
import { SECTORS } from "@/shared/lib/company-sectors";
import { MARKET_SHARE } from "../lib/company-metrics";

/** O ranking de um setor: as empresas da sala no meio dos concorrentes do computador. */
function SectorRanking({ ranking }: { ranking: CompanySectorRanking }) {
  const navigate = useNavigate();
  return (
    <Card size="flush">
      <Table>
        <TableHeader>
          <TableRow>
            <TableHead numeric>Posição</TableHead>
            <TableHead>{SECTORS[ranking.sector].label}</TableHead>
            <TableHead numeric>
              <MetricLabel metric={MARKET_SHARE} />
            </TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {ranking.rows.map((row) => {
            const companyId = row.company_id;
            return (
              <TableRow
                key={companyId ?? row.name}
                variant={row.is_mine ? "current" : "default"}
                {...(companyId !== null && { onActivate: () => void navigate(`/companies/${companyId}`) })}
              >
                <TableCell numeric>{row.position}º</TableCell>
                <TableCell wrap>
                  <span className="flex flex-wrap items-center gap-2">
                    {row.is_mine ? `${row.name} (sua)` : row.name}
                    {companyId === null && (
                      <Badge variant="secondary" size="sm">
                        Computador
                      </Badge>
                    )}
                  </span>
                </TableCell>
                <TableCell numeric>{MARKET_SHARE.format(row.share)}</TableCell>
              </TableRow>
            );
          })}
        </TableBody>
      </Table>
    </Card>
  );
}

/** O ranking de cada setor, pela fatia do mercado no último mês fechado. */
export function CompanyRanking({ ranking }: { ranking: CompanyRankingData }) {
  return (
    <section className="grid gap-3">
      {/* Cabeçalho do ranking */}
      <div className="grid gap-1">
        <h2 className="text-lg font-bold">Ranking dos setores</h2>
        <p className="text-[13px] text-muted-foreground">
          Quem vendeu a maior fatia de cada setor no último mês. Os concorrentes do computador dividem o que as empresas
          da sala não venderam.
        </p>
      </div>

      {/* Um quadro por setor */}
      <div className="grid gap-4 lg:grid-cols-2">
        {ranking.sectors.map((sector) => (
          <SectorRanking key={sector.sector} ranking={sector} />
        ))}
      </div>
    </section>
  );
}
