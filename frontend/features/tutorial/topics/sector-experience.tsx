import { displayMoneyCompact, displayMoneyWhole, displayNumber } from "@/shared/lib/utils/display";
import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { Figure } from "../figure/figure";
import { useTweenNumber } from "../figure/motion-core";
import { SWATCH, type Swatch } from "../figure/tones";
import { SECTOR_CAREER, SECTOR_TIMELINE, sectorCareerExample, type SectorMonthKind } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const MAX = 9_500;
const TICKS = [0, 3_000, 6_000, 9_000];
const TONES = { clt: "strong", move: "danger", bank: "market", study: "soft" } as const satisfies Record<
  SectorMonthKind,
  Swatch
>;
/** Meses com o número sob o eixo. */
const AXIS = [1, 12, 24, 36];

/** A carreira de um Administrador mês a mês, com a experiência guardada de cada setor embaixo. */
export default function SectorExperienceIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = SECTOR_TIMELINE[beat] ?? SECTOR_TIMELINE[0];
  const clock = useTweenNumber(now.month, now.move, "linear");
  const example = sectorCareerExample();
  const { salary, entry, fullAt, study, toBank, back, studyFrom, months } = SECTOR_CAREER;
  const month = Math.max(1, Math.ceil(clock));
  const current = example.career[month - 1]!;
  // O pico no banco e o meio do bloco de estudo levam o valor escrito sobre a coluna
  const read = [back - 1, studyFrom + Math.floor(study.months / 2)];

  const columns = example.career.map((item) => ({
    id: `m${item.month}`,
    label: AXIS.includes(item.month) ? (item.month === 1 ? "mês 1" : item.month) : " ",
    segments: [
      { value: item.month <= month && clock > 0 ? item.income : 0, tone: TONES[item.kind] },
      { value: item.kind === "study" && item.month <= month ? salary - item.income : 0, tone: "late" as const },
    ],
    ...(read.includes(item.month) && item.month <= clock && { cap: displayMoneyWhole(item.income) }),
  }));

  const events = [
    { at: toBank, text: `troca: ${displayMoneyWhole(example.moveToBank)}`, tone: "text-destructive" },
    { at: back, text: `volta: ${displayMoneyWhole(example.moveBack)}`, tone: "text-destructive" },
    { at: studyFrom + 2, text: "estudo", tone: "text-info" },
  ];
  const factor = (served: number) => `${displayNumber(entry + ((1 - entry) * served) / fullAt)}×`;
  // A experiência do mês em curso só conta quando ele termina
  const served = example.career[month - 2]?.served ?? { clt: 0, bank: 0 };
  const inBank = current.kind === "bank";
  const studying = current.kind === "study";
  const tracks = [
    {
      name: "CLT",
      filled: Math.min(fullAt, served.clt),
      size: fullAt,
      tone: "strong" as const,
      active: current.kind === "clt",
      status: `${factor(Math.min(fullAt, served.clt))}${month >= toBank && month <= back ? " guardado" : ""}`,
    },
    {
      name: "Bancário",
      filled: Math.min(fullAt, served.bank),
      size: fullAt,
      tone: "market" as const,
      active: inBank,
      status: `${factor(Math.min(fullAt, served.bank))}${month >= back ? " guardado" : ""}`,
    },
    {
      name: "Concurso",
      filled: Math.max(0, Math.min(study.months, month - studyFrom + 1)),
      size: fullAt,
      slots: study.months,
      tone: "soft" as const,
      active: studying,
      status: `passam ${study.pass * 100} em cada 100`,
    },
  ];

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-2">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <Figure.Heading>A carreira de um Administrador</Figure.Heading>
        <Badge variant="label" size="chip" numeric>
          Renda {displayMoneyWhole(current.income)}
        </Badge>
      </div>
      <div className="grid min-h-6.5 justify-items-end *:[grid-area:1/1]">
        <Figure.Seal show={now.seal === 1} variant="success">
          +{displayMoneyWhole(example.step)} por mês, por {fullAt} meses
        </Figure.Seal>
        <Figure.Seal show={now.seal === 2} variant="destructive">
          meio salário e volta a {displayNumber(entry)}×
        </Figure.Seal>
        <Figure.Seal show={now.seal === 3} variant="info">
          {example.payback} meses para a troca se pagar
        </Figure.Seal>
        <Figure.Seal show={now.seal === 4} variant="success">
          volta direto em {displayNumber(1)}×
        </Figure.Seal>
        <Figure.Seal show={now.seal === 5} variant="destructive">
          {study.months} meses de estudo: −{displayMoneyWhole(example.studyLoss)}
        </Figure.Seal>
      </div>

      <div className="flex flex-wrap items-center gap-x-4 text-xs text-muted-foreground">
        <span>Renda por mês</span>
        <Figure.Legend items={[{ swatch: "dash", label: `CLT com ${fullAt} meses: ${displayMoneyWhole(salary)}` }]} />
      </div>
      <div className="flex min-h-0 flex-1 flex-col">
        <Figure.Columns
          max={MAX}
          ticks={TICKS}
          format={displayMoneyCompact}
          columns={columns}
          guide={{ values: example.career.map(() => salary) }}
          below={
            <div className="relative h-4 text-xs font-semibold">
              {events.map((event) => (
                <span
                  key={event.at}
                  className={cn(
                    "absolute -translate-x-1/2 whitespace-nowrap",
                    event.tone,
                    month < event.at && "invisible",
                  )}
                  style={{ left: `${((event.at - 0.5) / months) * 100}%` }}
                >
                  {event.text}
                </span>
              ))}
            </div>
          }
        />
      </div>

      {/* Experiência em cada setor */}
      <div className="grid shrink-0 gap-1">
        {tracks.map((track) => (
          <div
            key={track.name}
            className={cn(
              "grid grid-cols-[5rem_minmax(0,1fr)_11rem] items-center gap-3 rounded-lg border px-3 py-0.5 text-xs",
              track.active ? "border-primary/50 bg-card" : "border-transparent",
            )}
          >
            <b className="font-semibold">{track.name}</b>
            <span className="grid grid-cols-12 gap-0.5">
              {Array.from({ length: track.slots ?? track.size }, (_, index) => (
                <span
                  key={index}
                  className={cn("h-2.5 rounded-[2px]", index < track.filled ? SWATCH[track.tone] : "bg-muted")}
                />
              ))}
            </span>
            <span className="text-right font-mono font-semibold">{track.status}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
