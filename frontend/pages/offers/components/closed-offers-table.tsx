import { Link } from "react-router-dom";
import { ExpansionEmblem } from "@/shared/components/expansion-emblem";
import { Button } from "@/shared/components/ui/button";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { displayIsoDate, displayMoney, displayQuantity } from "@/shared/lib/utils/display";
import type { VentureOffers } from "@/types";
import { ISSUERS } from "../lib/issuers";
import { closedKindLabel, marketGapLabel } from "../lib/offers";

type ClosedOffersTableProps = { offers: VentureOffers["closed"] };

/** As vendas encerradas, cada uma com o preço que se pagou na oferta e o de hoje no mercado. */
export function ClosedOffersTable({ offers }: ClosedOffersTableProps) {
  return (
    <Table>
      <TableHeader>
        <TableRow>
          <TableHead>Emissor</TableHead>
          <TableHead>Tipo</TableHead>
          <TableHead numeric>Preço da oferta</TableHead>
          <TableHead numeric>Vendidas</TableHead>
          <TableHead numeric>Encerrada em</TableHead>
          <TableHead numeric>Preço no mercado hoje</TableHead>
          <TableHead />
        </TableRow>
      </TableHeader>
      <TableBody>
        {offers.map((offer) => {
          const gap = marketGapLabel(offer);
          const { words, expansion, noun, path } = ISSUERS[offer.issuer_kind];
          return (
            <TableRow key={`${offer.issuer_kind}-${offer.issuer_id}-${offer.kind}-${offer.closed_on}`}>
              {/* Emissor */}
              <TableCell>
                <Link to={`${path}/${offer.issuer_id}`} className="flex items-center gap-2.5 hover:text-primary">
                  <ExpansionEmblem expansion={expansion} />
                  <span className="grid min-w-0">
                    <b className="font-semibold">{offer.name}</b>
                    <span className="text-xs text-muted-foreground">
                      {offer.ticker} · {noun}
                    </span>
                  </span>
                </Link>
              </TableCell>
              <TableCell>{closedKindLabel(offer)}</TableCell>
              <TableCell numeric>{displayMoney(offer.price)}</TableCell>
              <TableCell numeric>
                {displayQuantity(offer.sold)} de {displayQuantity(offer.quotas)}
              </TableCell>
              <TableCell numeric>{displayIsoDate(offer.closed_on)}</TableCell>
              <TableCell numeric>
                {offer.market_price === null ? "—" : displayMoney(offer.market_price)}
                {gap !== null && <span className="block font-sans text-xs text-muted-foreground">{gap}</span>}
              </TableCell>
              <TableCell>
                <Button
                  variant="outline"
                  size="sm"
                  nativeButton={false}
                  render={<Link to={`/variable-income/${offer.ticker}`} />}
                >
                  Ver {words.unit}
                </Button>
              </TableCell>
            </TableRow>
          );
        })}
      </TableBody>
    </Table>
  );
}
