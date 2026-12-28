import { displayPercent, displayQuantity } from "@/shared/lib/utils/display";
import type { BankShares } from "@/types";

/** Uma votação em andamento no que toda entidade tem: placar, votantes e prazos. */
type AssemblyCurrent = BankShares["assembly"]["current"][number];

export type VentureAssemblyStatus = AssemblyCurrent;

/** O placar em cotas ou ações: a favor, contra e abstenção. */
export type AssemblyTally = NonNullable<AssemblyCurrent["tally"]>;

export type AssemblyVoter = AssemblyCurrent["voters"][number];

/** O selo de cada posição no placar. */
export const STANCE_BADGE = {
  favor: { variant: "success", label: "A favor" },
  against: { variant: "destructive", label: "Contra" },
  abstain: { variant: "secondary", label: "Não votou" },
} as const;

/** O peso de cada lado entre os votos dados (frações de 0 a 1). */
export function voteShares(tally: AssemblyTally) {
  const voted = Number(tally.in_favor) + Number(tally.against);
  return voted > 0
    ? { favor: Number(tally.in_favor) / voted, against: Number(tally.against) / voted }
    : { favor: 0, against: 0 };
}

/** O que votou e o que pode votar (o total menos quem nunca vota). */
export function participation(tally: AssemblyTally, nonVoting: string) {
  const voted = Number(tally.in_favor) + Number(tally.against);
  const eligible = Number(tally.total) - Number(nonVoting);
  return { voted, eligible, share: eligible > 0 ? voted / eligible : 0 };
}

/** O placar de uma votação concluída em uma frase: "18,2% a favor". */
export function scoreText(tally: AssemblyTally): string {
  const voted = Number(tally.in_favor) + Number(tally.against);
  return voted > 0 ? `${displayPercent(voteShares(tally).favor, 1)} a favor` : "sem votos";
}

type MissingWords = {
  unit: string;
  units: string;
  /** O que acontece se a proposta vencer: "a gestão trocar" */
  outcome: string;
  /** A regra do empate */
  tie: string;
};

/** "Faltam N cotas a favor" ou o aviso de que a pauta já vence. */
export function missingVotesText(tally: AssemblyTally, { unit, units, outcome, tie }: MissingWords): string {
  const missing = Number(tally.missing_to_win);
  if (missing <= 0) return `A favor já supera os contra: se nada mudar, ${outcome}.`;
  return `Faltam ${displayQuantity(tally.missing_to_win)} ${missing === 1 ? unit : units} a favor para ${outcome}. ${tie}`;
}
