import { useState } from "react";
import { InfoHint } from "@/shared/components/info-hint";
import { PartyMark } from "@/shared/components/party-mark";
import { TruncatedText } from "@/shared/components/truncated-text";
import { Button } from "@/shared/components/ui/button";
import { partyColor } from "@/shared/lib/party-colors";
import type { CongressBase } from "@/types";
import { MINISTRY, ministryProposes, shareOfPoints } from "../lib/ministry";
import { MinistryExitDialog } from "./ministry-exit-dialog";

type Exit = { ministry: CongressBase["ministries"][number]["ministry"]; side: "government" | "ally" };

/** As quatro pastas e quem comanda cada uma, com demitir para o presidente e entregar o cargo para o ministro. */
export function MinistriesSection({ base }: { base: CongressBase }) {
  const [exit, setExit] = useState<Exit | null>(null);
  const exiting = base.deals.find((deal) => deal.status === "ACTIVE" && deal.ministry === exit?.ministry);

  return (
    <div className="grid gap-2.5">
      <div className="flex items-center gap-1.5">
        <h3 className="text-[13px] font-semibold">Ministérios</h3>
        <InfoHint label="Ministérios">
          O acordo de base com um partido de jogador pode levar uma pasta. O líder vira ministro, só ele propõe as
          medidas dela e o partido dele leva {shareOfPoints(base.ministry_share)} dos pontos de capital político que a
          presidência soma no mês. No máximo duas pastas, uma por partido.
        </InfoHint>
      </div>

      <ul className="grid gap-2.5 sm:grid-cols-2 lg:grid-cols-4">
        {base.ministries.map((entry) => {
          const offered = base.deals.find((deal) => deal.status === "PENDING" && deal.ministry === entry.ministry);
          const mine = base.my_deal?.status === "ACTIVE" && base.my_deal.ministry === entry.ministry;
          return (
            <li key={entry.ministry} className="grid content-start gap-2 rounded-lg border p-3">
              <span className="grid">
                <b className="text-[13px]">{MINISTRY[entry.ministry].name}</b>
                <span className="text-xs text-muted-foreground">propõe {ministryProposes(entry.ministry)}</span>
              </span>
              {entry.minister !== null && entry.abbr !== null ? (
                <span className="flex min-w-0 items-center gap-2 text-[13px]">
                  <PartyMark abbr={entry.abbr} color={partyColor({ abbr: entry.abbr, color: entry.color })} />
                  <TruncatedText>{entry.minister}</TruncatedText>
                </span>
              ) : (
                <span className="text-[13px] text-muted-foreground">
                  {offered ? `Oferecido ao ${offered.abbr}, sem resposta` : "Com o presidente"}
                </span>
              )}
              {entry.minister !== null && (base.is_president || mine) && (
                <Button
                  size="xs"
                  variant="outline-destructive"
                  className="justify-self-start"
                  onClick={() => setExit({ ministry: entry.ministry, side: mine ? "ally" : "government" })}
                >
                  {mine ? "Entregar o cargo" : "Demitir"}
                </Button>
              )}
            </li>
          );
        })}
      </ul>

      {exit && exiting && (
        <MinistryExitDialog
          open
          onOpenChange={(open) => !open && setExit(null)}
          base={base}
          deal={exiting}
          ministry={exit.ministry}
          side={exit.side}
        />
      )}
    </div>
  );
}
