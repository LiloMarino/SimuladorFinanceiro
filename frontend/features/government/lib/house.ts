import type { GovernmentPanel } from "@/types";
import { partyColor } from "@/shared/lib/party-colors";
import { GROUP_INFO } from "@/shared/lib/voter-groups";

type Congress = GovernmentPanel["congress"];
export type House = Congress["house"];
export type Bloc = House["blocs"][number];
export type Vote = NonNullable<GovernmentPanel["queue"][number]["vote"]>;
export type BlocVote = Vote["blocs"][number];

/** Uma cadeira do hemiciclo: a cor (do partido; nula é a cor do texto), o tom e o anel de quem deve desobedecer. */
export type HemicycleSeat = {
  color: string | null;
  tone: "solid" | "light" | "empty";
  ring?: boolean;
  /** A bancada da cadeira, quando o hemiciclo deixa escolhê-la, e o texto de quem passa o mouse */
  blocKey?: number;
  title?: string;
};

/** "Sim" ou "Não" */
export const orientationLabel = (yes: boolean) => (yes ? "Sim" : "Não");

/** O placar previsto em faixa: "53 a 60", ou "55" quando a faixa fecha em um número. */
export function rangeLabel(low: number | null, high: number | null): string {
  if (low === null || high === null) return "—";
  return low === high ? `${low}` : `${low} a ${high}`;
}

/** A leitura da chance de passar: 90 em cada 100 ou mais passa, 10 ou menos cai, o resto está em aberto. */
export function outlook(vote: Pick<Vote, "pass_chance">): "passes" | "falls" | "open" {
  if (vote.pass_chance === null) return "open";
  const inHundred = Math.round(vote.pass_chance * 100);
  if (inHundred >= 90) return "passes";
  return inHundred <= 10 ? "falls" : "open";
}

/** "Passa em 80 de cada 100"; "Passa" e "Cai" ficam para a chance exata de 1 e de 0. */
export function chanceLabel(chance: number): string {
  if (chance === 1) return "Passa";
  if (chance === 0) return "Cai";
  return `Passa em ${inHundred(chance)} de cada 100`;
}

/** A chance em cada 100; perto das pontas, sem arredondar para o certo. */
export function inHundred(chance: number): string {
  if (chance === 1 || chance === 0) return `${chance * 100}`;
  if (chance > 0.99) return "mais de 99";
  return chance < 0.01 ? "menos de 1" : `${Math.round(chance * 100)}`;
}

/** A chance da votação na fila; votada, "—". */
export function outlookLabel(vote: Pick<Vote, "pass_chance">): string {
  return vote.pass_chance === null ? "—" : chanceLabel(vote.pass_chance);
}

/** O resultado de uma votação feita: "Aprovada por 54 a 47". */
export function resultLabel(vote: Pick<Vote, "yes" | "no">, approved: boolean): string {
  return `${approved ? "Aprovada" : "Rejeitada"} por ${approved ? vote.yes : vote.no} a ${approved ? vote.no : vote.yes}`;
}

/** Por que a bancada deve desobedecer: "aposentados, 18% dos eleitores do FDS, perdem com a medida". */
export function causeLabel(bloc: Pick<BlocVote, "abbr" | "cause" | "cause_share" | "orientation">, subject: string) {
  if (!bloc.cause || bloc.cause_share === null) return null;
  const group = GROUP_INFO[bloc.cause].short.toLowerCase();
  const share = Math.round(Number(bloc.cause_share) * 100);
  return `${group}, ${share}% dos eleitores do ${bloc.abbr}, ${bloc.orientation ? "rejeitam" : "querem"} ${subject}`;
}

/**
 * As bancadas com cadeira em ordem de tamanho. Os dois partidos de uma federação formam uma lista só: ficam lado a
 * lado, e a lista se ordena pela soma das cadeiras.
 */
export function bySeats(blocs: Bloc[]): Bloc[] {
  const seated = blocs.filter((bloc) => bloc.seats > 0);
  const listOf = (bloc: Bloc) =>
    bloc.federation_id === null ? `bloc-${bloc.key}` : `federation-${bloc.federation_id}`;
  const listSeats = new Map<string, number>();
  for (const bloc of seated) listSeats.set(listOf(bloc), (listSeats.get(listOf(bloc)) ?? 0) + bloc.seats);
  return seated.sort(
    (a, b) =>
      (listSeats.get(listOf(b)) ?? 0) - (listSeats.get(listOf(a)) ?? 0) ||
      listOf(a).localeCompare(listOf(b)) ||
      b.seats - a.seats ||
      a.key - b.key,
  );
}

/** Os dois partidos de uma federação são desta bancada para aquele que orienta a lista. */
export function followsPartner(bloc: Pick<Bloc, "party_id" | "orienting_party_id" | "federation_id">) {
  return bloc.federation_id !== null && bloc.orienting_party_id !== bloc.party_id;
}

/** A mudança de cadeiras desde a casa anterior: "+6", "-3" ou "0". */
export function seatChange(bloc: Pick<Bloc, "seats" | "previous_seats">): string | null {
  if (bloc.previous_seats === null) return null;
  const change = bloc.seats - bloc.previous_seats;
  return change > 0 ? `+${change}` : `${change}`;
}

export const SEAT_TOTAL = 101;

/** Onde um número de votos Sim cai na barra do placar, em % das cadeiras (0 a 100). */
export function seatShare(votes: number): number {
  return Math.min(100, Math.max(0, (votes / SEAT_TOTAL) * 100));
}

/** O hemiciclo por partido: cada bancada ocupa uma cunha, em ordem de tamanho. */
export function partySeats(blocs: Bloc[]): HemicycleSeat[] {
  const seats = bySeats(blocs).flatMap((bloc) =>
    Array.from({ length: bloc.seats }, (): HemicycleSeat => ({ color: partyColor(bloc), tone: "solid" })),
  );
  return pad(seats);
}

/**
 * O hemiciclo de uma votação. Antes de votar: cheia a bancada orientada a Sim, clara a que vota Não, com anel em quantos
 * devem desobedecer. Depois: cheio quem votou Sim, claro quem votou Não, com anel em quem votou contra o líder.
 */
export function voteSeats(vote: Vote): HemicycleSeat[] {
  const seats = [...vote.blocs]
    .sort((a, b) => b.seats - a.seats || a.key - b.key)
    .flatMap((bloc) => {
      const voted = bloc.yes !== null && bloc.defected !== null;
      const yes = voted ? bloc.yes! : bloc.orientation ? bloc.seats : 0;
      const rebels = voted ? bloc.defected! : bloc.expected_defectors;
      return Array.from({ length: bloc.seats }, (_, index): HemicycleSeat => ({
        color: null,
        tone: index < yes ? "solid" : "light",
        // Quem vota contra: os últimos da bancada orientada a Sim, os primeiros da orientada a Não
        ring: bloc.orientation ? index >= bloc.seats - rebels : index < rebels,
      }));
    });
  return pad(seats);
}

export function pad(seats: HemicycleSeat[]): HemicycleSeat[] {
  const missing = Math.max(0, SEAT_TOTAL - seats.length);
  return [...seats, ...Array.from({ length: missing }, (): HemicycleSeat => ({ color: null, tone: "empty" }))];
}

/** A votação em que o líder de quem vê ainda não orientou a bancada. */
function isUnguided(vote: Vote | null | undefined): boolean {
  const guide = vote?.guide && !vote.guide.led_by ? vote.guide : undefined;
  const mine = guide ? vote?.blocs.find((bloc) => bloc.key === guide.bloc_key) : undefined;
  return mine !== undefined && !mine.guided;
}

/** Votações em que o líder de quem vê ainda não orientou: o selo da aba Congresso. */
export function unguidedCount(congress: GovernmentPanel["congress"], queue: GovernmentPanel["queue"]): number {
  const votes = [...queue.map((measure) => measure.vote), congress.impeachment_request?.vote ?? null];
  return votes.filter(isUnguided).length;
}

/** O dia da próxima votação sem orientação na fila de medidas; sem nenhuma, nulo. */
export function unguidedDeadline(queue: GovernmentPanel["queue"]): string | null {
  const dates = queue.flatMap((measure) => (isUnguided(measure.vote) && measure.vote_date ? [measure.vote_date] : []));
  return dates.sort()[0] ?? null;
}

/** "75% de 8 votações"; sem votação ainda, "—". */
export function shareOfVotes(share: string | number | null, votes: number): string {
  return share === null || votes === 0 ? "—" : `${Math.round(Number(share))}% de ${votes}`;
}
