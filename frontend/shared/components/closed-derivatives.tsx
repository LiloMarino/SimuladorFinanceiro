import { ChevronRight } from "lucide-react";
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from "@/shared/components/ui/collapsible";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { closedSentence, closedTitle } from "@/shared/lib/derivative-text";
import { cn } from "@/shared/lib/utils";
import { displayResult, displayShortDate } from "@/shared/lib/utils/display";
import type { DerivativePositions } from "@/types";

/** As opções e os futuros encerrados, cada um com a conta dele, recolhidos até o jogador abrir. */
export function ClosedDerivatives({ closed }: { closed: DerivativePositions["closed"] }) {
  return (
    <Collapsible>
      <div className="px-4">
        <CollapsibleTrigger variant="row">
          <ChevronRight />
          Encerradas · {closed.length}
        </CollapsibleTrigger>
      </div>
      <CollapsibleContent>
        <Table density="compact">
          <TableHeader className="sr-only">
            <TableRow>
              <TableHead>Posição e conta</TableHead>
              <TableHead>Dia</TableHead>
              <TableHead numeric>Resultado</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {closed.map((item, index) => (
              <TableRow key={`${item.code}-${item.closed_on}-${index}`}>
                <TableCell wrap>
                  <span className="grid">
                    <span className="flex flex-wrap items-baseline gap-x-2">
                      <span className="font-semibold">{closedTitle(item)}</span>
                      <span className="font-mono text-xs text-muted-foreground">{item.code}</span>
                    </span>
                    <span className="text-xs text-muted-foreground">{closedSentence(item)}</span>
                  </span>
                </TableCell>
                <TableCell>{displayShortDate(item.closed_on)}</TableCell>
                <TableCell numeric>
                  <span
                    className={cn(
                      Number(item.result) > 0 && "text-success",
                      Number(item.result) < 0 && "text-destructive",
                    )}
                  >
                    {displayResult(item.result)}
                  </span>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </CollapsibleContent>
    </Collapsible>
  );
}
