import { useState } from "react";
import { RefreshCw } from "lucide-react";
import { PartyMark } from "@/shared/components/party-mark";
import { Button } from "@/shared/components/ui/button";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { partyColor } from "@/shared/lib/party-colors";
import { cn } from "@/shared/lib/utils";
import { useGovernment } from "../../hooks/queries/useGovernment";
import { partySeats, seatChange, type House } from "../../lib/house";
import { belowBarrierSentence } from "../../lib/result-edition";
import { ElectedHouseDialog } from "../elected-house-dialog";
import { Hemicycle } from "../hemicycle";
import { EditionSection } from "./edition-section";

/** A casa eleita no 1º turno, em resumo; a tabela de votos e cadeiras abre por cima. */
export function CongressSummary({ date }: { date: string }) {
  const [showTable, setShowTable] = useState(false);
  const { data: government, isFetching, refetch } = useGovernment();
  const elected = government?.congress.elected;
  const house = elected?.elected === date ? elected : null;

  return (
    <EditionSection
      title={house ? `Congresso eleito, ${house.seats} cadeiras` : "Congresso eleito"}
      action={
        house ? (
          <Button variant="link" size="sm" className="-my-1.5" onClick={() => setShowTable(true)}>
            Votos e cadeiras
          </Button>
        ) : null
      }
    >
      {house ? (
        <>
          <Seats house={house} />
          <ElectedHouseDialog open={showTable} onOpenChange={setShowTable} house={house} />
        </>
      ) : isFetching ? (
        <Skeleton className="h-[90px]" />
      ) : (
        <div className="flex items-center gap-3 text-xs text-muted-foreground">
          O Congresso não carregou.
          <Button variant="outline" size="sm" onClick={() => void refetch()}>
            <RefreshCw />
            Tentar de novo
          </Button>
        </div>
      )}
    </EditionSection>
  );
}

function Seats({ house }: { house: House }) {
  const seated = house.blocs.filter((bloc) => bloc.seats > 0).sort((a, b) => b.seats - a.seats || a.key - b.key);
  const sentence = belowBarrierSentence(
    house.blocs.filter((bloc) => house.below.includes(bloc.abbr)),
    house.barrier,
  );

  return (
    <div className="grid grid-cols-[128px_minmax(0,1fr)] items-start gap-4">
      <Hemicycle
        seats={partySeats(house.blocs)}
        width={128}
        label={`Hemiciclo da casa eleita: ${seated.map((bloc) => `${bloc.abbr} ${bloc.seats}`).join(", ")}`}
      />
      <div className="grid gap-2">
        <ul className="flex flex-wrap gap-x-3.5 gap-y-1.5 text-[13px]">
          {seated.map((bloc) => {
            const change = seatChange(bloc);
            return (
              <li key={bloc.key} className="flex items-center gap-1.5">
                <PartyMark abbr={bloc.abbr} color={partyColor(bloc)} />
                <b className="font-mono">{bloc.seats}</b>
                {change !== null && (
                  <span
                    className={cn(
                      "font-mono",
                      change === "0"
                        ? "text-faint-foreground"
                        : change.startsWith("+")
                          ? "text-success"
                          : "text-destructive",
                    )}
                  >
                    {change === "0" ? "=" : change.replace("-", "−")}
                  </span>
                )}
              </li>
            );
          })}
        </ul>
        {sentence && <p className="text-[13px] text-muted-foreground">{sentence}</p>}
      </div>
    </div>
  );
}
