import { useState } from "react";
import { Button } from "@/shared/components/ui/button";
import { displayDayMonth, displayList } from "@/shared/lib/utils/display";
import type { ElectionPanel, ElectionRound } from "@/types";
import { stillCanDeclare } from "../../lib/result-edition";
import { EndorseDialog } from "../endorse-dialog";
import { PromiseBadges } from "../promise-badges";
import { EditionAgenda, type AgendaItem } from "./edition-agenda";
import { EditionSection } from "./edition-section";

type RoundAgendaProps = { result: ElectionRound; panel: ElectionPanel };

/** O que vem depois do turno: o 2º turno e o que dá para fazer até lá, ou a posse de quem venceu. */
export function RoundAgenda({ result, panel }: RoundAgendaProps) {
  const [endorsing, setEndorsing] = useState(false);
  const winner = result.parties.find((party) => party.party_id === result.winner);
  const race = panel.runoff_race;
  const myParty = panel.parties.find((party) => party.id === panel.my_party?.party_id);
  const items: AgendaItem[] = [];

  if (winner) {
    const name = winner.candidate?.name ?? "o candidato";
    items.push({
      key: displayDayMonth(panel.dates.inauguration),
      content: (
        <>
          <b>
            Posse de {name} ({winner.abbr})
          </b>
          {winner.vice ? `, com ${winner.vice.name} de vice` : ", sem vice"}. O mandato dura 4 anos.
        </>
      ),
    });
    if (winner.promises.length > 0) {
      items.push({
        key: "Promessas",
        content: (
          <span className="grid gap-1.5">
            As promessas são cobradas no fim do mandato, pelo que estiver em vigor.
            <PromiseBadges promises={winner.promises} computer={winner.is_computer} />
          </span>
        ),
      });
    }
  } else {
    const finalists = result.parties
      .filter((party) => result.finalists.includes(party.party_id))
      .sort((a, b) => Number(b.share) - Number(a.share) || a.party_id - b.party_id)
      .map((party) => `${party.candidate?.name ?? party.name} (${party.abbr})`);
    items.push({
      key: displayDayMonth(panel.dates.runoff),
      content: (
        <>
          <b>2º turno:</b> {finalists.join(" contra ")}.
        </>
      ),
    });

    const mine = race?.can_declare && myParty;
    const others = stillCanDeclare(panel).map((party) => `${party.founder} (${party.abbr})`);
    if (mine || others.length > 0) {
      items.push({
        key: "Apoio",
        content: (
          <>
            {mine && (
              <span className="block">
                Você pode declarar apoio a um dos dois.{" "}
                <Button variant="link" size="sm" className="h-auto align-baseline" onClick={() => setEndorsing(true)}>
                  Escolher
                </Button>
              </span>
            )}
            {others.length > 0 &&
              `${displayList(others)} ${others.length === 1 ? "pode declarar" : "podem declarar"} apoio a um dos dois.`}
          </>
        ),
      });
    }
    if (panel.can_donate && myParty) {
      items.push({
        key: `Até ${displayDayMonth(panel.dates.donation_deadline)}`,
        content: `Filiados do ${myParty.abbr} podem doar a um finalista. A doação é pública e sai do patrimônio de quem doa.`,
      });
    }
  }

  return (
    <EditionSection title={winner ? "O que vem agora" : "Até o 2º turno"}>
      <EditionAgenda items={items} />
      {race && myParty && (
        <EndorseDialog open={endorsing} onOpenChange={setEndorsing} panel={panel} race={race} party={myParty} />
      )}
    </EditionSection>
  );
}
