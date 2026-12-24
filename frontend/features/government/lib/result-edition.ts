import { displayPercent } from "@/shared/lib/utils/display";
import type { ElectionMap, ElectionPanel, ElectionRound, SimulationState } from "@/types";
import { extremes, formatPercent, placeByCode, placesOf, pointsOf, standings } from "./map-lenses";

/** As pausas por notícia grande, cada uma com a sua edição extra. */
export type EditionReason = Extract<
  NonNullable<SimulationState["pause_reason"]>,
  "FIRST_ROUND_RESULT" | "RUNOFF_RESULT" | "IMPEACHMENT"
>;

export type EditionState = {
  /** A notícia que a pausa de agora espera o jogador ver */
  seen: EditionReason | null;
  /** A edição na tela */
  open: EditionReason | null;
};

export const INITIAL_EDITION: EditionState = { seen: null, open: null };

function editionReason(pauseReason: SimulationState["pause_reason"] | undefined): EditionReason | null {
  switch (pauseReason) {
    case "FIRST_ROUND_RESULT":
    case "RUNOFF_RESULT":
    case "IMPEACHMENT":
      return pauseReason;
    default:
      return null;
  }
}

/**
 * A edição abre quando a partida pausa por uma notícia e fica até o jogador fechar, mesmo que a partida volte a correr
 * ou pause por outra razão. Devolve o próprio estado quando nada muda.
 */
export function editionState(state: EditionState, pauseReason: SimulationState["pause_reason"] | undefined) {
  const awaited = editionReason(pauseReason);
  if (awaited === state.seen) return state;
  return { seen: awaited, open: awaited ?? state.open };
}

/** Fechada, a edição só volta com a próxima pausa por notícia. */
export function closeEdition(state: EditionState): EditionState {
  return { ...state, open: null };
}

/**
 * Os partidos de jogador fora do 2º turno que ainda não declararam apoio. O de quem vê, enquanto pode declarar, tem a
 * linha própria e fica fora desta lista.
 */
export function stillCanDeclare(panel: Pick<ElectionPanel, "runoff_race" | "parties" | "my_party">) {
  const race = panel.runoff_race;
  if (!race) return [];
  const mine = race.can_declare ? panel.my_party?.party_id : undefined;
  return race.transfers
    .filter((transfer) => !transfer.declared && transfer.party_id !== mine)
    .flatMap((transfer) => panel.parties.filter((party) => party.id === transfer.party_id && party.founder !== null));
}

/** O melhor e o pior estado do partido, pela fatia dos votos válidos da apuração. */
export function partyStates(map: ElectionMap, partyId: number) {
  const shares = Object.fromEntries(
    placesOf(map, "state").map((place) => {
      const ranked = standings(map, place.code, "result");
      const total = ranked.reduce((sum, row) => sum + row.points, 0);
      return [place.code, total > 0 ? (pointsOf(ranked, partyId) / total) * 100 : null];
    }),
  );
  const found = extremes(shares);
  if (!found) return null;
  const named = ({ code, value }: { code: string; value: number }) => ({
    name: placeByCode(map, code)?.name ?? code,
    value,
  });
  return { best: named(found.max), worst: named(found.min) };
}

/** O título de um turno cuja manchete não vem no painel, tirado do resultado. */
export function roundFallbackHeadline(result: ElectionRound) {
  const winner = result.parties.find((party) => party.party_id === result.winner);
  if (winner) return `${winner.candidate?.name ?? winner.abbr} (${winner.abbr}) vence o ${result.round}º turno`;
  const finalists = result.parties.filter((party) => result.finalists.includes(party.party_id));
  return `${finalists.map((party) => party.abbr).join(" e ")} vão ao 2º turno`;
}

/** O título de um impeachment cuja manchete não vem no painel. */
export function impeachmentFallbackHeadline({ yes, no }: { yes: number; no: number }) {
  return `A casa aprovou o impeachment por ${yes} a ${no}`;
}

/** "8,9 milhões"; abaixo de 2, "milhão". */
function millionsLabel(millions: number) {
  return `${millions.toLocaleString("pt-BR", { maximumFractionDigits: 1 })} ${millions < 2 ? "milhão" : "milhões"}`;
}

type PlaceShare = { name: string; value: number };

/** A linha do 1º turno sobre o partido de quem vê: a abertura em destaque e o resto da frase. */
export function firstRoundLine({
  share,
  millions,
  out,
  best,
  worst,
}: {
  share: string;
  /** Votos do partido em milhões; nulo enquanto o mapa não chega */
  millions: number | null;
  /** O partido ficou fora do 2º turno */
  out: boolean;
  best: PlaceShare | null;
  worst: PlaceShare | null;
}) {
  const votes = millions === null ? "" : `, ou ${millionsLabel(millions)} de votos`;
  const fate = out ? `${votes ? "," : ""} e ficou fora do 2º turno` : "";
  const places =
    best && worst
      ? ` Foi melhor em ${best.name} (${formatPercent(best.value, 1)}) e pior em ${worst.name} (${formatPercent(worst.value, 1)}).`
      : "";
  return { lead: `Seu partido teve ${displayPercent(share, 1)}`, rest: `${votes}${fate}.${places}` };
}

/** A linha do 2º turno sobre o partido de quem vê; nula para quem não disputou o 1º. */
export function runoffLine({
  result,
  first,
  partyId,
  isFounder,
  nickname,
  millions,
}: {
  result: ElectionRound;
  /** O 1º turno que levou a este 2º */
  first: ElectionRound | undefined;
  partyId: number;
  isFounder: boolean;
  nickname: string | undefined;
  millions: number | null;
}) {
  const own = result.parties.find((party) => party.party_id === partyId);
  if (result.finalists.includes(partyId) && own) {
    const share = displayPercent(own.share, 1);
    if (result.winner === partyId) {
      const votes = millions === null ? "" : `, ou ${millionsLabel(millions)}`;
      return `Seu partido venceu o 2º turno com ${share} dos votos válidos${votes}.`;
    }
    const votes = millions === null ? "" : `, ou ${millionsLabel(millions)} de votos,`;
    return `Seu partido teve ${share}${votes} e perdeu o 2º turno.`;
  }

  const eliminated = first?.parties.find((party) => party.party_id === partyId);
  if (!eliminated) return null;
  const out = "Seu partido ficou fora do 2º turno.";
  const declaration = result.declarations.find((entry) => entry.party_id === partyId);
  if (!declaration) {
    const who = isFounder ? "Você" : `O ${eliminated.abbr}`;
    return `${out} ${who} não declarou apoio, e os eleitores dele se dividiram.`;
  }
  const who = declaration.nickname === nickname ? "Você" : `O ${eliminated.abbr}`;
  const endorsed = result.parties.find((party) => party.party_id === declaration.endorsed_party_id);
  if (!endorsed) return `${out} ${who} declarou neutralidade, e os eleitores dele se dividiram.`;
  return `${out} ${who} declarou apoio a ${endorsed.candidate?.name ?? endorsed.abbr} (${endorsed.abbr}).`;
}

/** "O ACI teve menos de 5% dos votos e perdeu as 6 cadeiras.", para os partidos abaixo da cláusula de barreira. */
export function belowBarrierSentence(
  below: { abbr: string; previous_seats: number | null }[],
  /** A cláusula como fração dos votos válidos */
  barrier: string,
) {
  if (below.length === 0) return null;
  const names = below.map((bloc) => bloc.abbr);
  const single = names.length === 1;
  const subject = single ? `O ${names[0]}` : `${names.slice(0, -1).join(", ")} e ${names.at(-1)}`;
  const lost = below.reduce((sum, bloc) => sum + (bloc.previous_seats ?? 0), 0);
  const seats =
    lost === 0
      ? `${single ? "ficou" : "ficaram"} fora da casa`
      : `${single ? "perdeu" : "perderam"} ${lost === 1 ? "a cadeira" : `as ${lost} cadeiras`}`;
  return `${subject} ${single ? "teve" : "tiveram"} menos de ${Math.round(Number(barrier) * 100)}% dos votos e ${seats}.`;
}
