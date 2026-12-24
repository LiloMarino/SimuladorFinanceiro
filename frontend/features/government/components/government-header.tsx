import { ExpansionEmblem } from "@/shared/components/expansion-emblem";
import { Badge } from "@/shared/components/ui/badge";
import { Card, CardContent } from "@/shared/components/ui/card";
import { useElection } from "@/shared/hooks/queries/useElection";
import type { GovernmentPanel } from "@/types";
import { displayMonthYear } from "@/shared/lib/utils/display";
import { useToday } from "@/shared/hooks/useToday";
import { countdownLabel } from "../lib/election";
import { isComputerGovernment } from "../lib/government";
import { CountryStrip } from "./country-strip";
import { PartyMark, PersonMark } from "@/shared/components/party-mark";
import { ValueChips } from "@/shared/components/value-chip";

type GovernmentHeaderProps = { panel: GovernmentPanel };

/** Quem governa, por quanto tempo, e as bandeiras do partido no governo. */
export function GovernmentHeader({ panel }: GovernmentHeaderProps) {
  const { data: election } = useElection();
  const today = useToday(panel);
  const term = panel.term;
  if (!term) return null;

  const party = election?.parties.find((candidate) => candidate.id === term.party_id);
  const president = term.president;

  return (
    <Card>
      <CardContent>
        <div className="flex flex-wrap items-center gap-4">
          <ExpansionEmblem expansion="government" size="lg" />
          <div className="grid min-w-0 flex-1 gap-1">
            <div className="flex flex-wrap items-center gap-2.5">
              <b className="text-xl">{president ? `Governo ${president.name}` : "Governo neutro do computador"}</b>
              {president &&
                (isComputerGovernment(president) ? (
                  <Badge variant="secondary">computador</Badge>
                ) : (
                  <Badge variant="info">{term.consecutive}º mandato</Badge>
                ))}
              {party && <PartyMark abbr={party.abbr} color={party.color} />}
              {term.vice && (
                <Badge variant="secondary">
                  <PersonMark person={term.vice} />
                  vice: {term.vice.name}
                </Badge>
              )}
              {term.succession && <Badge variant="warning">Assumiu por impeachment</Badge>}
            </div>
            <span className="text-[13px] text-muted-foreground">
              {displayMonthYear(term.start)}
              {panel.term_end && ` a ${displayMonthYear(panel.term_end)}`} · próxima eleição em{" "}
              {displayMonthYear(panel.next_election)}, faltam {countdownLabel(today, panel.next_election)} ·{" "}
              {panel.monetary?.by_government ? "Selic com o governo, no Copom" : "Selic com o Banco Central"}
            </span>
          </div>
          {party && (
            <div className="grid gap-1">
              <span className="text-xs font-semibold tracking-[.06em] text-faint-foreground uppercase">
                Bandeiras do {party.abbr}
              </span>
              <ValueChips values={party.flags} />
            </div>
          )}
        </div>
        <CountryStrip />
      </CardContent>
    </Card>
  );
}
