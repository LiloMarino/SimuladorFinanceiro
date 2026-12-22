import type { ReactNode } from "react";
import { partyColor } from "@/shared/lib/party-colors";
import { cn } from "@/shared/lib/utils";
import { Figure } from "../figure/figure";
import type { Person } from "../figure/people";
import { HATCH_DANGER } from "../figure/tones";
import { VOTER_AFFINITY, VOTER_AFFINITY_TIMELINE, voterAffinityShares } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const RIVAL = partyColor({ abbr: "MNV", color: null });
/** A escala das colunas vai do saldo negativo do último trecho ao maior apoio. */
const BELOW = 8;
const ABOVE = 50;
const level = (value: number) => `${((value + BELOW) / (ABOVE + BELOW)) * 100}%`;
const height = (points: number) => `${(points / (ABOVE + BELOW)) * 100}%`;
const points = (value: number) => value.toLocaleString("pt-BR");
const move = "transition-all duration-700 motion-reduce:transition-none";

/** O saldo de cada partido em coluna e os 100 eleitores que se repartem pelo tamanho delas. */
export default function VoterAffinityIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Column({
  bottom,
  size,
  className,
  color,
}: {
  bottom: number;
  size: number;
  className: string;
  color?: string;
}) {
  return (
    <span
      className={cn("absolute left-0 w-9 border-t border-background", move, className)}
      style={{ bottom: level(bottom), height: height(size), background: color }}
    />
  );
}

function Note({ at, className, children }: { at: number; className?: string; children: ReactNode }) {
  return (
    <span
      className={cn("absolute left-11 translate-y-1/2 text-xs whitespace-nowrap", move, className)}
      style={{ bottom: level(at) }}
    >
      {children}
    </span>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = VOTER_AFFINITY_TIMELINE[beat] ?? VOTER_AFFINITY_TIMELINE[0];
  const { start, undecided, rival, flags, campaign } = VOTER_AFFINITY;
  const result = voterAffinityShares(now.flags, now.rejection, now.campaign);
  const before = voterAffinityShares(now.flags, 0, now.campaign);
  // Os votos que o trecho tirou (rejeição) ou devolveu (verba)
  const baseline = voterAffinityShares(now.flags, now.campaign > 0 ? now.rejection : 0, 0);
  const swing = result.voters.own - baseline.voters.own;
  const parts = [
    { label: "Início", points: start },
    ...flags.slice(0, now.flags),
    ...campaign.slice(0, now.campaign).map((value) => ({ label: "Verba", points: value })),
  ];
  const flagged = flags.slice(0, now.flags).reduce<number>((sum, flag) => sum + flag.points, start);
  const bases = parts.map((_, index) => parts.slice(0, index).reduce((sum, part) => sum + part.points, 0));
  const crowd = (count: number, color?: string): Person[] =>
    Array.from({ length: now.shown ? count : 0 }, () =>
      color ? { className: "", color } : { className: "fill-muted-foreground/50" },
    );
  const groups = [
    { label: "votam em você", count: result.voters.own, people: crowd(result.voters.own, "var(--primary)") },
    { label: "indecisos", count: result.voters.undecided, people: crowd(result.voters.undecided) },
    { label: "votam no MNV", count: result.voters.rival, people: crowd(result.voters.rival, RIVAL) },
  ];

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-2">
      <Figure.Heading>100 investidores escolhem em quem votar</Figure.Heading>
      <div className="grid grid-cols-3 gap-2 text-xs font-semibold">
        <span>Seu partido</span>
        <span>Indecisos</span>
        <span>MNV, o rival</span>
      </div>

      {/* As colunas de saldo */}
      <div className="relative grid min-h-0 flex-[1.2] grid-cols-3 gap-2">
        <span className="absolute inset-x-0 border-t border-foreground" style={{ bottom: level(0) }} />
        <div className="relative">
          {now.shown &&
            parts.map((part, index) => (
              <Column
                key={index}
                bottom={bases[index]!}
                size={part.points}
                className={part.label === "Verba" ? "bg-success" : "bg-primary"}
              />
            ))}
          {/* A rejeição come o topo das bandeiras; com saldo negativo, desce até ele */}
          {now.rejection > 0 && (
            <Column
              bottom={result.own < 0 ? result.own : flagged - now.rejection}
              size={now.rejection}
              className={cn("border border-destructive bg-card", HATCH_DANGER)}
            />
          )}
          {now.shown && (
            <>
              <Note at={before.support + 3} className="left-0 font-semibold">
                {points(Math.round(before.support))} de apoio
              </Note>
              {now.rejection > 0 ? (
                <>
                  <Note at={before.support - Math.min(now.rejection, 30) / 2} className="text-destructive">
                    {now.rejection} de rejeição
                  </Note>
                  <Note
                    at={Math.max(result.own, 0) / 2 + (result.own < 0 ? 12 : 0)}
                    className="font-mono font-semibold"
                  >
                    {result.own < 0
                      ? `${points(Math.round(-result.own))} abaixo de zero`
                      : `${points(Math.round(result.own))} de saldo`}
                  </Note>
                </>
              ) : (
                bases.map((base, index) => (
                  <Note key={index} at={base + parts[index]!.points / 2} className="text-secondary-foreground">
                    {parts[index]!.label}{" "}
                    <b className="font-mono text-primary">
                      {index > 0 && "+"}
                      {parts[index]!.points}
                    </b>
                  </Note>
                ))
              )}
            </>
          )}
        </div>
        <div className="relative">
          <Column
            bottom={0}
            size={undecided}
            className="border border-dashed border-muted-foreground bg-muted-foreground/25"
          />
          <Note at={undecided / 2}>
            <b className="font-mono">{undecided}</b>, valor fixo
          </Note>
        </div>
        <div className="relative">
          <Column bottom={0} size={rival.support - rival.rejection} className="" color={RIVAL} />
          <Column
            bottom={rival.support - rival.rejection}
            size={rival.rejection}
            className={cn("border border-destructive", HATCH_DANGER)}
          />
          <Note at={rival.support + 1} className="text-destructive">
            {rival.rejection} de rejeição
          </Note>
          <Note at={(rival.support - rival.rejection) / 2} className="font-mono font-semibold">
            {rival.support - rival.rejection} de saldo
          </Note>
        </div>
        <Figure.Seal
          show={now.step > 0 && now.rejection > 0}
          variant={now.campaign > 0 && result.voters.own > 0 ? "success" : "destructive"}
          className="absolute bottom-[18%] left-12"
        >
          {result.voters.own === 0 ? "Nenhum voto" : `${swing > 0 ? "+" : ""}${swing} votos`}
        </Figure.Seal>
      </div>

      {/* Os eleitores */}
      <div className="grid min-h-0 flex-1 grid-cols-3 gap-4">
        {groups.map((group) => (
          <div key={group.label} className="flex min-h-0 flex-col gap-1">
            <span className="flex items-baseline gap-1.5">
              <b className="font-mono text-[17px] font-semibold">{now.shown ? group.count : 0}</b>
              <span className="text-xs text-muted-foreground">{group.label}</span>
            </span>
            <div className="min-h-0 flex-1">
              <Figure.People people={group.people} rows={8} />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
