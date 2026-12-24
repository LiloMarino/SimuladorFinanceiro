import type { GovernmentNotice } from "@/types";
import type { MeasureToast } from "./measure-toast";

/** A declaração de apoio do partido eliminado, para toda a sala. */
export function endorsementToast(event: GovernmentNotice): MeasureToast {
  const abbr = event.party_abbr ?? "partido";
  const who = event.actor ? `${event.actor} (${abbr})` : `O ${abbr}`;
  if (event.rival_abbr) {
    return {
      tone: "info",
      title: `${who} declarou apoio ao ${event.rival_abbr}`,
      description: "O efeito nos indecisos aparece na próxima pesquisa.",
    };
  }
  return {
    tone: "info",
    title: `${who} declarou neutralidade`,
    description: `Os indecisos do ${abbr} ficam para as campanhas disputarem.`,
  };
}
