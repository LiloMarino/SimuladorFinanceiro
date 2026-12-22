import { Armchair } from "lucide-react";
import { Badge } from "@/shared/components/ui/badge";
import { partyColor } from "@/shared/lib/party-colors";
import { Figure } from "../figure/figure";
import { useTweenNumber } from "../figure/motion-core";
import { SEATS, SEATS_TIMELINE, seatOrder, votesPerSeat, type SeatParty } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const PARTIES: Record<SeatParty, { name: string; color: string }> = {
  own: { name: "Seu partido", color: "var(--primary)" },
  mnv: { name: "MNV", color: partyColor({ abbr: "MNV", color: null }) },
  aci: { name: "ACI", color: partyColor({ abbr: "ACI", color: null }) },
  upr: { name: "UPR", color: partyColor({ abbr: "UPR", color: null }) },
};
const KEYS = Object.keys(PARTIES) as SeatParty[];
const ORDER = seatOrder();
const FINAL = count(SEATS.chairs);
const SCALE = Math.max(...Object.values(SEATS.votes));
/** Acima disso as fatias ficam finas demais para levar texto. */
const LABELED = 2;

function count(given: number) {
  const won: Record<SeatParty, number> = { own: 0, mnv: 0, aci: 0, upr: 0 };
  for (const party of ORDER.slice(0, given)) won[party] += 1;
  return won;
}

const slice = (value: number, digits = 1) => value.toLocaleString("pt-BR", { maximumFractionDigits: digits });
const tint = (color: string) => `color-mix(in srgb, ${color} 16%, transparent)`;

/** A barra de votos de cada partido cortada em fatias iguais, e o plenário que as cadeiras vão enchendo. */
export default function SeatsIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = SEATS_TIMELINE[beat] ?? SEATS_TIMELINE[0];
  const given = Math.round(useTweenNumber(now.given, now.move, "linear"));
  const won = count(given);
  const colors = KEYS.flatMap((party) =>
    Array.from({ length: FINAL[party] }, (_, index) => (index < won[party] ? PARTIES[party].color : undefined)),
  );

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-2.5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <Figure.Heading>Votos cortados em fatias iguais</Figure.Heading>
        <div className="flex gap-3 text-xs text-secondary-foreground">
          <span className="inline-flex items-center gap-1.5">
            <span className="size-3 rounded-[3px] border border-primary bg-primary/15" />
            próxima cadeira
          </span>
          <span className="inline-flex items-center gap-1.5">
            <span className="size-3 rounded-[3px] bg-primary" />
            cadeira ganha
          </span>
        </div>
      </div>

      {/* Recado do trecho */}
      <div className="flex h-6.5 items-center justify-center">
        {now.ask > 0 ? (
          <Badge variant="info" size="chip">
            E a {now.ask}ª cadeira, vai para quem?
          </Badge>
        ) : given === SEATS.chairs ? (
          <Badge variant="label" size="chip">
            No fim, as fatias quase se igualam: {slice(votesPerSeat(), 2)} voto por cadeira
          </Badge>
        ) : (
          now.step === 0 &&
          now.barrier && (
            <Badge variant="destructive" size="chip">
              Barreira: {SEATS.barrier} de cada 100
            </Badge>
          )
        )}
      </div>

      {/* As barras de votos */}
      <div className="grid gap-2">
        {KEYS.map((party) => {
          const { name, color } = PARTIES[party];
          const votes = SEATS.votes[party];
          const out = votes < SEATS.barrier;
          const seats = won[party];
          return (
            <div key={party} className="flex items-center gap-2">
              <div className="w-32 shrink-0 text-xs">
                <span className="flex items-center gap-1.5 font-semibold">
                  <span className="size-2.5 rounded-full" style={{ background: color }} />
                  {name}
                </span>
                <span className="text-muted-foreground">
                  {votes} votos, {out ? "fora" : `${seats} ${seats === 1 ? "cadeira" : "cadeiras"}`}
                </span>
              </div>
              <div className="relative h-7 min-w-0 flex-1">
                {now.barrier && now.step === 0 && (
                  <span
                    className="absolute -inset-y-1 z-10 border-l-2 border-destructive"
                    style={{ left: `${(SEATS.barrier / SCALE) * 100}%` }}
                  />
                )}
                <div className="flex h-full" style={{ width: `${(votes / SCALE) * 100}%` }}>
                  <span
                    className="flex min-w-0 flex-1 items-center justify-end gap-1 overflow-hidden rounded-[3px] border px-1.5 whitespace-nowrap"
                    style={{
                      borderColor: color,
                      background: out
                        ? `repeating-linear-gradient(135deg, ${tint(color)} 0 4px, transparent 4px 8px)`
                        : tint(color),
                    }}
                  >
                    {!out && seats <= LABELED && (
                      <>
                        <b className="font-mono text-[13px] font-semibold">{slice(votes / (seats + 1))}</b>
                        <span className="text-xs text-secondary-foreground">por cadeira</span>
                      </>
                    )}
                  </span>
                  {Array.from({ length: seats }, (_, index) => (
                    <span
                      key={index}
                      className="ml-px flex min-w-0 flex-1 items-center justify-center gap-1 overflow-hidden rounded-[2px] text-xs font-semibold text-white"
                      style={{ background: color }}
                    >
                      {seats <= LABELED && (
                        <>
                          <Armchair className="size-3.5" />
                          {
                            ORDER.flatMap((owner, position) => (owner === party ? [position + 1] : []))[
                              seats - 1 - index
                            ]
                          }
                          ª
                        </>
                      )}
                    </span>
                  ))}
                </div>
                {out && (
                  <Figure.Seal show={now.barrier} variant="destructive" className="absolute top-0.5 left-[16%]">
                    {votes} votos não chegam à barreira
                  </Figure.Seal>
                )}
              </div>
            </div>
          );
        })}
      </div>

      {/* O plenário */}
      <div className="relative min-h-0 flex-1">
        <Figure.Hemicycle seats={colors.map(() => "empty")} colors={colors} divider={false} />
        <div className="absolute inset-x-0 bottom-0 grid justify-items-center">
          <b className="font-mono text-[17px] font-semibold">{given}</b>
          <span className="text-xs text-muted-foreground">de {SEATS.chairs} cadeiras</span>
        </div>
      </div>
    </div>
  );
}
