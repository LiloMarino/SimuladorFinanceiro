import { Figure } from "../figure/figure";
import type { Person } from "../figure/people";
import { useTweenNumber } from "../figure/motion-core";
import { POLLS, POLLS_TIMELINE, pollsExample } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";
import { cn } from "@/shared/lib/utils";

const PARTIES = {
  upr: { name: "UPR", person: "fill-primary", bar: "bg-primary", band: "border-primary bg-primary/25" },
  fds: { name: "FDS", person: "fill-chart-4", bar: "bg-chart-4", band: "border-chart-4 bg-chart-4/25" },
  prl: { name: "PRL", person: "fill-chart-2", bar: "bg-chart-2", band: "border-chart-2 bg-chart-2/25" },
} as const;

const NOBODY = "fill-muted-foreground/25";
const TOP = 50;
const at = (value: number) => `${(value / TOP) * 100}%`;
const decimal = (value: number) => `${value.toFixed(1).replace(".", ",")}%`;

/** Uma pesquisa desenhada pessoa a pessoa, com a mesma conta em barras embaixo. */
export default function PollsIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

type Frame = (typeof POLLS_TIMELINE)[number];

interface Row {
  key: string;
  party: keyof typeof PARTIES;
  value: number;
  label: string;
  range?: readonly [number, number] | undefined;
}

function view(now: Frame) {
  const data = pollsExample();
  const { shares, undecided, tie, transfer, found, margin } = POLLS;
  const group = (count: number, className: string): Person[] => Array.from({ length: count }, () => ({ className }));
  const party = (key: keyof typeof PARTIES, count: number) => group(count, PARTIES[key].person);
  const counts = (items: [keyof typeof PARTIES | null, string, string][]) =>
    items.map(([key, label, value]) => ({ key, label, value }));

  if (now.step === 2) {
    const [low, high] = data.found;
    return {
      chip: "de cada 100",
      title: `Margem de erro de ${margin} pontos`,
      people: [
        ...party("upr", now.band ? low : found),
        ...(now.band ? group(found - low, "fill-primary/55") : []),
        ...(now.band ? group(high - found, "fill-primary/10 stroke-primary [stroke-dasharray:3_2]") : []),
        ...group(100 - (now.band ? high : found), NOBODY),
      ],
      legend: counts([
        ["upr", "um partido", String(found)],
        [null, "os outros", String(100 - found)],
      ]),
      note: now.band ? `claros e tracejados: de ${low} a ${high} cabem` : "",
      rows: [
        {
          key: "one",
          party: "upr",
          value: found,
          label: now.band ? `${low} a ${high}` : String(found),
          range: now.band ? data.found : undefined,
        },
      ] satisfies Row[],
    };
  }

  if (now.step === 3) {
    const rows: Row[] = (["upr", "fds"] as const).map((key) => ({
      key,
      party: key,
      value: tie[key],
      label: `${data.tie[key][0]} a ${data.tie[key][1]}`,
      range: data.tie[key],
    }));
    return {
      chip: "1º turno",
      title: "Dois partidos lado a lado",
      people: [...party("upr", tie.upr), ...party("fds", tie.fds), ...group(100 - tie.upr - tie.fds, NOBODY)],
      legend: counts([
        ["upr", "UPR", String(tie.upr)],
        ["fds", "FDS", String(tie.fds)],
        [null, "os demais", String(100 - tie.upr - tie.fds)],
      ]),
      note: "",
      rows,
    };
  }

  if (now.step === 4) {
    const { second } = data;
    const rows: Row[] = (["upr", "fds"] as const).map((key) => {
      const value = now.split ? second[key] : shares[key];
      return {
        key,
        party: key,
        value,
        label: `${value - margin} a ${value + margin}`,
        range: [value - margin, value + margin] as const,
      };
    });
    const sum = (base: number, extra: number) => (now.split ? `${base} + ${extra} = ${base + extra}` : String(base));
    return {
      chip: "2º turno",
      title: "2º turno: a PRL saiu",
      people: [
        ...party("upr", shares.upr),
        ...(now.split ? party("upr", transfer.upr) : party("prl", transfer.upr)),
        ...party("fds", shares.fds),
        ...(now.split ? party("fds", transfer.fds) : party("prl", transfer.fds)),
        ...group(undecided, NOBODY),
        ...(now.split ? group(transfer.undecided, NOBODY) : party("prl", transfer.undecided)),
      ],
      legend: counts([
        ["upr", "UPR", sum(shares.upr, transfer.upr)],
        ["fds", "FDS", sum(shares.fds, transfer.fds)],
        [null, "indecisos", sum(undecided, transfer.undecided)],
      ]),
      note: "",
      rows,
    };
  }

  const valid = now.valid;
  const rows: Row[] = (["upr", "fds", "prl"] as const).map((key) => ({
    key,
    party: key,
    value: valid ? data.valid[key] : shares[key],
    label: valid ? decimal(data.valid[key]) : String(shares[key]),
  }));
  const of = (count: number) => (valid ? `${count} de ${data.decided}` : String(count));
  return {
    chip: valid ? "só quem escolheu" : "de cada 100 entrevistados",
    title: valid ? `Votos válidos: só os ${data.decided} que escolheram` : "Intenção: de cada 100 entrevistados",
    people: [
      ...party("upr", shares.upr),
      ...party("fds", shares.fds),
      ...party("prl", shares.prl),
      ...group(undecided, valid ? "fill-muted-foreground/10" : NOBODY),
    ],
    legend: counts([
      ["upr", "UPR", of(shares.upr)],
      ["fds", "FDS", of(shares.fds)],
      ["prl", "PRL", of(shares.prl)],
      [null, "indecisos", valid ? "fora" : String(undecided)],
    ]),
    note: "",
    rows,
  };
}

function Scene({ beat }: { beat: number }) {
  const now = POLLS_TIMELINE[beat] ?? POLLS_TIMELINE[0];
  const shown = Math.round(useTweenNumber(now.shown, now.move, "linear"));
  const { chip, title, people, legend, note, rows } = view(now);
  const [first, second] = rows;
  const overlap =
    first?.range && second?.range
      ? ([Math.max(first.range[0], second.range[0]), Math.min(first.range[1], second.range[1])] as const)
      : null;

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-2.5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <Figure.Heading>Pesquisa de intenção de voto</Figure.Heading>
        <Figure.DateChip>{chip}</Figure.DateChip>
      </div>

      {/* Os entrevistados */}
      <div className="flex min-h-0 flex-1 gap-4">
        <div className="min-h-0 flex-1">
          <Figure.People people={people.slice(0, shown)} rows={10} />
        </div>
        <div className="flex w-36 shrink-0 flex-col gap-2">
          {legend.map((item) => (
            <div key={item.label}>
              <span className="flex items-center gap-1.5 text-xs font-medium text-secondary-foreground">
                <span
                  className={cn("size-2.5 rounded-full", item.key ? PARTIES[item.key].bar : "bg-muted-foreground/30")}
                />
                {item.label}
              </span>
              <b className="pl-4 font-mono text-[15px] font-semibold">{item.value}</b>
            </div>
          ))}
          {note && <p className="mt-auto text-xs text-muted-foreground">{note}</p>}
          <Figure.Seal show={now.seal} variant="warning" className="mt-auto">
            empate técnico
          </Figure.Seal>
          {now.seal && <p className="text-xs text-secondary-foreground">as faixas se cobrem</p>}
        </div>
      </div>

      {/* A mesma conta em barras */}
      <div className="flex h-36 shrink-0 flex-col rounded-lg border bg-card px-3 py-2">
        <p className="text-xs font-semibold text-secondary-foreground">{title}</p>
        <div className="flex min-h-0 flex-1 gap-2">
          <div className="flex w-8 shrink-0 flex-col justify-around pb-4">
            {rows.map((row) => (
              <span key={row.key} className="text-xs text-muted-foreground">
                {PARTIES[row.party].name}
              </span>
            ))}
          </div>
          <div className="mr-16 flex min-w-0 flex-1 flex-col">
            <div className="relative flex min-h-0 flex-1 flex-col justify-around">
              {overlap && overlap[1] > overlap[0] && (
                <span
                  className="absolute inset-y-0 border-x border-warning bg-warning/15"
                  style={{ left: at(overlap[0]), width: at(overlap[1] - overlap[0]) }}
                />
              )}
              {rows.map((row) => (
                <div key={row.key} className="relative h-3">
                  <span
                    className={cn(
                      "absolute inset-y-0 left-0 rounded-[2px] transition-[width] duration-700 motion-reduce:transition-none",
                      PARTIES[row.party].bar,
                    )}
                    style={{ width: at(row.range ? row.range[0] : row.value) }}
                  />
                  {row.range && (
                    <span
                      className={cn("absolute inset-y-0 border border-dashed", PARTIES[row.party].band)}
                      style={{ left: at(row.range[0]), width: at(row.range[1] - row.range[0]) }}
                    />
                  )}
                  <span
                    className="absolute -top-0.5 pl-1.5 font-mono text-xs font-semibold whitespace-nowrap"
                    style={{ left: at(row.range ? row.range[1] : row.value) }}
                  >
                    {row.label}
                  </span>
                </div>
              ))}
            </div>
            <div className="relative h-4">
              {[0, 10, 20, 30, 40, 50].map((tick) => (
                <span
                  key={tick}
                  className="absolute -translate-x-1/2 font-mono text-xs text-muted-foreground"
                  style={{ left: at(tick) }}
                >
                  {tick}
                </span>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
