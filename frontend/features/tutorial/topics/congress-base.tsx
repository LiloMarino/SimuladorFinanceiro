import { X } from "lucide-react";
import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { Figure } from "../figure/figure";
import type { SeatTone } from "../figure/hemicycle";
import { useTweenNumber } from "../figure/motion-core";
import { CONGRESS, CONGRESS_TIMELINE, congressExample } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const OWN = "var(--chart-1)";
const ALLY = "var(--chart-2)";
const BASE = CONGRESS.own + CONGRESS.ally;
const OPPOSITION = CONGRESS.seats - BASE;
const at = (votes: number) => `${(votes / CONGRESS.seats) * 100}%`;

/** O plenário de 101 deputados, o placar dos votos Sim e, no fim, 100 votações iguais. */
export default function CongressBaseIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = CONGRESS_TIMELINE[beat] ?? CONGRESS_TIMELINE[0];
  const example = congressExample();
  const out = Math.round(useTweenNumber(now.out, now.move, "linear"));
  const tally = Math.floor(useTweenNumber(now.tally, now.move, "linear"));
  const defectors = new Set<number>(CONGRESS.defectors.slice(0, out));
  const yes = BASE - out;
  const lost = yes < CONGRESS.majority;
  const lit = now.lit === 2 ? BASE : now.lit === 1 ? CONGRESS.own : 0;

  const seats: SeatTone[] = [];
  const colors: (string | undefined)[] = [];
  for (let index = 0; index < CONGRESS.seats; index++) {
    const own = index < CONGRESS.own;
    const defects = defectors.has(index);
    const opposes = now.vote && index >= BASE;
    seats.push(defects ? "defector" : opposes ? "against" : "others");
    colors.push(!defects && index < lit ? (own ? OWN : ALLY) : undefined);
  }

  const [big, under] = now.forecast
    ? [`${example.low} a ${example.base}`, "Sim no placar previsto"]
    : now.vote
      ? [String(yes), "votos Sim"]
      : now.lit > 0
        ? [String(lit), "na base do governo"]
        : [String(CONGRESS.seats), "deputados"];
  const solid = now.forecast ? example.low : now.vote ? yes : lit;
  const ownNo = CONGRESS.defectors.slice(0, out).filter((index) => index < CONGRESS.own).length;
  const rows = [
    { name: "Seu partido", color: OWN, size: CONGRESS.own, no: ownNo, shown: now.lit > 0 },
    { name: "Aliados", color: ALLY, size: CONGRESS.ally, no: out - ownNo, shown: now.lit > 1 },
    { name: "Oposição", color: "var(--muted-foreground)", size: OPPOSITION, no: OPPOSITION, shown: true },
  ];
  const outcomes = [
    { count: example.inRange, className: "bg-success", label: `${example.low} a ${example.base} Sim`, note: "passam" },
    { count: example.narrow, className: "bg-chart-4", label: `${CONGRESS.majority} Sim`, note: "passam por um voto" },
    { count: example.failed, className: "bg-destructive", label: `${CONGRESS.majority - 1} ou menos`, note: "caem" },
  ];

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-2">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <Figure.Heading>Votação de uma medida do governo</Figure.Heading>
        {/* O recado do trecho */}
        <div className="flex min-h-6.5 flex-wrap items-center justify-end gap-2">
          {now.step === 2 && out === example.expected && (
            <Badge variant="label" size="chip">
              {ownNo} do seu partido e {out - ownNo} aliados devem desobedecer
            </Badge>
          )}
          {now.vote && lost && (
            <Badge variant="destructive" size="chip">
              <X />
              {yes} Sim: rejeitada
            </Badge>
          )}
          {(now.forecast || now.grid) && (
            <Badge variant="info" size="chip">
              Passa em {example.passed} de cada 100
            </Badge>
          )}
        </div>
      </div>

      {/* O plenário */}
      <div className="relative min-h-0 flex-1">
        <Figure.Hemicycle seats={seats} colors={colors} divider={false} />
        <div className="absolute inset-x-0 bottom-0 grid justify-items-center">
          <b className={cn("font-mono text-2xl font-semibold", now.vote && lost && "text-destructive")}>{big}</b>
          <span className="text-xs text-muted-foreground">{under}</span>
        </div>
      </div>

      {/* O placar */}
      <div className="shrink-0">
        <div className="relative h-4 rounded-[4px] border bg-card">
          <span className="absolute inset-y-0 left-0 flex w-full">
            <span
              className={lost && now.vote ? "bg-destructive" : "bg-chart-1"}
              style={{ width: at(Math.min(solid, CONGRESS.own)) }}
            />
            <span
              className={lost && now.vote ? "bg-destructive" : "bg-chart-2"}
              style={{ width: at(Math.max(0, solid - CONGRESS.own)) }}
            />
            {now.forecast && (
              <span className="border border-chart-2 bg-chart-2/30" style={{ width: at(example.expected) }} />
            )}
          </span>
          <span
            className="absolute -inset-y-1 border-l-2 border-foreground"
            style={{ left: at(CONGRESS.majority - 0.5) }}
          />
          {now.step === 0 && (
            <span
              className="absolute -inset-y-1 border-l-2 border-destructive"
              style={{ left: at(CONGRESS.impeachment - 0.5) }}
            />
          )}
        </div>
        <div className="relative h-5 text-xs text-secondary-foreground">
          <span
            className="absolute top-0.5 -translate-x-full whitespace-nowrap"
            style={{ left: at(CONGRESS.majority) }}
          >
            {CONGRESS.majority} passa
          </span>
          {now.step === 0 && (
            <span className="absolute top-0.5 whitespace-nowrap" style={{ left: at(CONGRESS.impeachment - 1) }}>
              {CONGRESS.impeachment} derruba o presidente
            </span>
          )}
          {now.slack && (
            <span className="absolute top-0.5 whitespace-nowrap" style={{ left: at(BASE + 1) }}>
              {example.slack} de folga
            </span>
          )}
        </div>
      </div>

      {/* A chamada por bancada e, no fim, as 100 votações */}
      <div className="flex h-27 shrink-0 flex-col justify-center rounded-lg border bg-card px-3 py-1.5">
        {now.grid ? (
          <div className="flex items-center gap-4">
            <div className="grid flex-1 grid-cols-20 gap-0.5">
              {Array.from({ length: 100 }, (_, index) => (
                <span
                  key={index}
                  className={cn(
                    "aspect-square rounded-[2px]",
                    index >= tally
                      ? "bg-secondary"
                      : index < example.inRange
                        ? "bg-success"
                        : index < example.passed
                          ? "bg-chart-4"
                          : "bg-destructive",
                  )}
                />
              ))}
            </div>
            <div className="grid shrink-0 gap-1 text-xs">
              {outcomes.map((outcome) => (
                <span key={outcome.note} className="flex items-center gap-1.5">
                  <span className={cn("size-2.5 rounded-[2px]", outcome.className)} />
                  <b className="font-mono font-semibold">{outcome.count}</b>
                  <span>
                    com {outcome.label}: {outcome.note}
                  </span>
                </span>
              ))}
            </div>
          </div>
        ) : (
          <div className="grid grid-cols-[1fr_auto_auto_auto] gap-x-4 text-xs">
            <span />
            {["deputados", "votam Sim", "votam Não"].map((head) => (
              <span key={head} className="text-right text-muted-foreground">
                {head}
              </span>
            ))}
            {rows.map((row, index) => (
              <div
                key={row.name}
                className={cn("col-span-4 grid grid-cols-subgrid border-t py-1", !row.shown && "opacity-35")}
              >
                <span className="flex items-center gap-1.5 font-semibold">
                  <span className="size-2.5 rounded-full" style={{ background: row.color }} />
                  {row.name}
                </span>
                <b className="text-right font-mono">{row.shown ? row.size : "?"}</b>
                <b className="text-right font-mono">{now.vote ? row.size - row.no : "·"}</b>
                <b className={cn("text-right font-mono", now.vote && index < 2 && row.no > 0 && "text-destructive")}>
                  {now.vote ? row.no : "·"}
                </b>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
