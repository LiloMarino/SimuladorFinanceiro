import type { ReactNode, Ref } from "react";
import { useNavigate } from "react-router-dom";
import { AssetOriginFlag } from "@/shared/components/asset-origin-flag";
import { Badge } from "@/shared/components/ui/badge";
import { Table, TableBody, TableCell, TableEmptyRow, TableHeader, TableRow } from "@/shared/components/ui/table";
import {
  displayCompactNumber,
  displayPrice,
  displayPriceShort,
  displayQuantity,
  displaySignedPercent,
} from "@/shared/lib/utils/display";
import type { HousePick, MarketQuote } from "@/types";
import { SortableTableHead } from "@/shared/components/sortable-table-head";
import { useTableSort } from "@/shared/hooks/useTableSort";
import { useVirtualRows } from "../hooks/useVirtualRows";
import { HousePickBadge } from "./house-pick-badge";

const COLUMNS = 7;

// Base de ações a partir da qual só as linhas visíveis ficam no DOM
const VIRTUALIZE_FROM = 100;

// Larguras fixas (soma 100% com e sem a Faixa do dia): com parte das linhas no DOM, a largura automática mudaria ao rolar
const COLUMN_WIDTHS = {
  ticker: "w-[27%] 2xl:w-[22%]",
  price: "w-[14%] 2xl:w-[11.5%]",
  day: "w-[14%] 2xl:w-[11.5%]",
  range: "hidden 2xl:table-column 2xl:w-[18%]",
  month: "w-[16.5%] 2xl:w-[13.5%]",
  volume: "w-[14%] 2xl:w-[11.5%]",
  held: "w-[14.5%] 2xl:w-[12%]",
};

// A Faixa do dia só aparece a partir de 1536 px de janela (o 2xl); abaixo disso as outras colunas dividem a largura
const RANGE_CELL = "hidden 2xl:table-cell";

const CLASS_LABELS: Record<MarketQuote["asset_class"], string | null> = {
  STOCK: null,
  FII: "FII",
  ETF: "ETF",
  BDR: "BDR",
  CRYPTO: "Cripto",
  FUND: null,
  BANK: "Banco",
  COMPANY: "Empresa",
};

/** Onde o fechamento ficou entre a mínima e a máxima do dia. */
function DayRange({ quote }: { quote: MarketQuote }) {
  const span = quote.high - quote.low;
  const position = span > 0 ? ((quote.close - quote.low) / span) * 100 : 50;
  return (
    <div className="grid min-w-32 gap-1">
      <div className="relative h-1.5 rounded-full bg-muted">
        <span className="absolute -top-0.5 h-2.5 w-0.5 rounded-full bg-foreground" style={{ left: `${position}%` }} />
      </div>
      <div className="flex justify-between gap-2 font-mono text-xs whitespace-nowrap text-faint-foreground">
        <span>{displayPriceShort(quote.low)}</span>
        <span>{displayPriceShort(quote.high)}</span>
      </div>
    </div>
  );
}

/** Mini gráfico dos últimos 30 fechamentos; a cor diz se subiu ou caiu no período. */
function Sparkline({ values }: { values: number[] }) {
  const first = values[0];
  const last = values.at(-1);
  if (first === undefined || last === undefined || values.length < 2) {
    return <span className="text-faint-foreground">—</span>;
  }
  const min = Math.min(...values);
  const max = Math.max(...values);
  const span = max - min || 1;
  const points = values
    .map((v, i) => `${((i / (values.length - 1)) * 96).toFixed(1)},${(24 - ((v - min) / span) * 22).toFixed(1)}`)
    .join(" ");
  const up = last >= first;
  return (
    <svg
      viewBox="0 0 96 26"
      className="h-[26px] w-24"
      role="img"
      aria-label={up ? "Subiu em 30 dias" : "Caiu em 30 dias"}
    >
      <polyline points={points} fill="none" stroke={up ? "var(--success)" : "var(--destructive)"} strokeWidth="1.5" />
    </svg>
  );
}

/** Linha sem conteúdo que ocupa a altura das linhas que ficaram fora da janela. */
function VirtualSpacer({ height, ref }: { height: number; ref?: Ref<HTMLTableRowElement> | undefined }) {
  return (
    <tr ref={ref} aria-hidden="true">
      {/* oxlint-disable-next-line jsx-a11y/control-has-associated-label */}
      <td colSpan={COLUMNS} className="p-0" style={{ height }} />
    </tr>
  );
}

type MarketTableProps = {
  quotes: MarketQuote[];
  holdings: Map<string, string>;
  /** O lado de cada ação do relatório da casa; vazio para quem não é Corretor */
  housePicks: ReadonlyMap<string, HousePick["side"]>;
  /** Erro, base vazia ou filtro sem resultado: ocupa uma linha, com o cabeçalho mantido */
  message: ReactNode;
  /** Sem a barra de rolagem horizontal: a tabela fica na largura do pai (a cena do Como jogar). */
  scrollable?: boolean;
};

export function MarketTable({ quotes, holdings, housePicks, message, scrollable = true }: MarketTableProps) {
  const navigate = useNavigate();
  const sorting = useTableSort(quotes, {
    ticker: (q) => q.ticker,
    price: (q) => q.close,
    day: (q) => q.change_pct,
    range: (q) => q.high - q.low,
    month: (q) => {
      const first = q.sparkline[0];
      const last = q.sparkline.at(-1);
      return q.sparkline.length > 1 && first && last !== undefined ? last / first - 1 : null;
    },
    volume: (q) => q.volume,
    held: (q) => Number(holdings.get(q.ticker) ?? 0),
  });

  // O modo vem do tamanho da base inteira: filtrar e ordenar não trocam o layout da tabela
  const virtualized = quotes.length > VIRTUALIZE_FROM;
  const { markStart, items, spaceBefore, spaceAfter, measureRow } = useVirtualRows(
    sorting.rows,
    (q) => q.ticker,
    virtualized,
  );

  return (
    <Table
      density="compact"
      scrollable={scrollable}
      className={virtualized ? "min-w-[700px] table-fixed 2xl:min-w-[860px]" : undefined}
    >
      {virtualized && (
        <colgroup>
          {Object.entries(COLUMN_WIDTHS).map(([column, width]) => (
            <col key={column} className={width} />
          ))}
        </colgroup>
      )}
      <TableHeader>
        <TableRow>
          <SortableTableHead {...sorting.header("ticker")} label="Ativo" />
          <SortableTableHead {...sorting.header("price")} label="Preço" numeric />
          <SortableTableHead {...sorting.header("day")} label="Dia" numeric />
          <SortableTableHead
            {...sorting.header("range")}
            className={RANGE_CELL}
            label="Faixa do dia"
            hint={<span className="sr-only">Amplitude entre mínima e máxima</span>}
          />
          <SortableTableHead {...sorting.header("month")} label="30 dias" />
          <SortableTableHead {...sorting.header("volume")} label="Volume" numeric />
          <SortableTableHead {...sorting.header("held")} label="Você tem" numeric />
        </TableRow>
      </TableHeader>
      <TableBody>
        {message && <TableEmptyRow colSpan={COLUMNS}>{message}</TableEmptyRow>}
        {virtualized && <VirtualSpacer ref={markStart} height={spaceBefore} />}
        {items.map(({ row: q, index }) => {
          const held = holdings.get(q.ticker);
          const classLabel = CLASS_LABELS[q.asset_class];
          const housePick = housePicks.get(q.ticker);
          return (
            <TableRow
              key={q.ticker}
              ref={measureRow}
              data-index={index}
              data-guided-target={`row:${q.ticker}`}
              onActivate={() => void navigate(`/variable-income/${q.ticker}`)}
            >
              <TableCell>
                <div className="grid">
                  <span className="flex items-center gap-2">
                    <span className="font-mono font-semibold">{q.ticker}</span>
                    {q.origin === "FOREIGN" && <AssetOriginFlag origin={q.origin} size={14} />}
                    {classLabel && (
                      <Badge variant="secondary" size="sm">
                        {classLabel}
                      </Badge>
                    )}
                    {q.fund && (
                      <Badge variant="fund" size="sm">
                        Cota
                      </Badge>
                    )}
                    {q.state_owned && (
                      <Badge variant="state" size="sm">
                        Estatal
                      </Badge>
                    )}
                    {housePick && <HousePickBadge side={housePick} />}
                  </span>
                  <span className="max-w-56 truncate text-xs text-muted-foreground">{q.name}</span>
                </div>
              </TableCell>
              <TableCell numeric>
                <span className="font-semibold">{displayPrice(q.close)}</span>
              </TableCell>
              <TableCell numeric>
                <Badge variant={q.change_pct >= 0 ? "success" : "destructive"}>
                  {displaySignedPercent(q.change_pct)}
                </Badge>
              </TableCell>
              <TableCell className={RANGE_CELL}>
                <DayRange quote={q} />
              </TableCell>
              <TableCell>
                <Sparkline values={q.sparkline} />
              </TableCell>
              <TableCell numeric>{displayCompactNumber(q.volume)}</TableCell>
              <TableCell numeric>
                {held ? (
                  <Badge variant="info">
                    {displayQuantity(held)}
                    {q.asset_class !== "CRYPTO" && (Number(held) === 1 ? " ação" : " ações")}
                  </Badge>
                ) : (
                  <span className="text-faint-foreground">—</span>
                )}
              </TableCell>
            </TableRow>
          );
        })}
        {virtualized && spaceAfter > 0 && <VirtualSpacer height={spaceAfter} />}
      </TableBody>
    </Table>
  );
}
