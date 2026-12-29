import { InfoHint } from "@/shared/components/info-hint";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { displayMoney, displayNumber, displayPercent } from "@/shared/lib/utils/display";
import type { CompanySectorInfo } from "@/types";
import { SECTORS } from "@/shared/lib/company-sectors";

/** O mercado do setor hoje: o indicador que move a procura, os preços e a fábrica. */
export function SectorCard({ sector }: { sector: CompanySectorInfo }) {
  const info = SECTORS[sector.sector];

  return (
    <Card>
      <CardHeader>
        <CardTitle>Como está o setor {info.label.toLowerCase()} hoje</CardTitle>
      </CardHeader>
      <CardContent>
        <p className="pb-2 text-[13px] text-muted-foreground">{info.moves}</p>
        <KeyValueRow label={info.driver} value={info.formatDriver(sector.driver_value)} />
        <KeyValueRow
          label="Procura contra a normal"
          value={displayPercent(sector.demand_factor, 0)}
          valueClassName={Number(sector.demand_factor) < 1 ? "font-mono text-destructive" : "font-mono"}
        />
        <KeyValueRow label="O setor vende por mês" value={`${displayNumber(sector.market_units, 0)} unidades`} />
        <KeyValueRow label="Preço médio" value={displayMoney(sector.average_price)} />
        <KeyValueRow label="Material de uma unidade" value={displayMoney(sector.material_price)} />
        <KeyValueRow
          label="Uma fábrica"
          value={`${displayMoney(sector.factory_cost)} · ${displayNumber(sector.factory_capacity, 0)} un./mês`}
        />
        <KeyValueRow label="Folha de uma fábrica" value={`${displayMoney(sector.factory_wages)} por mês`} />
        <KeyValueRow label="Fatia dos concorrentes do computador" value={displayPercent(sector.computer_share, 1)} />
        <KeyValueRow
          label={
            <span className="inline-flex items-center gap-1">
              Imposto sobre o lucro
              <InfoHint label="Como o imposto da empresa é definido" topic="taxes-spending">
                <p>
                  A parte do lucro de cada mês que vai para o governo. Quando há governo na partida, ela acompanha o
                  imposto das empresas e o imposto ou a isenção do setor {sector.tax_sector}
                  {sector.tax_segment && ` (segmento ${sector.tax_segment})`} da bolsa.
                </p>
              </InfoHint>
            </span>
          }
          value={displayPercent(sector.tax_rate, 1, { trim: true })}
        />
      </CardContent>
    </Card>
  );
}
