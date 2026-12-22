import { ArrowRight } from "lucide-react";
import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole, displayNumber, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import type { SeatTone } from "../figure/hemicycle";
import { controlQuotas, FUND_CONTROL, FUND_CONTROL_TIMELINE, fundControlExample } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { quotas, merger, votes } = FUND_CONTROL;
const CONTROL = fundControlExample();
const PER_SEAT = 100;
const COINS = 3;

type Beat = (typeof FUND_CONTROL_TIMELINE)[number];

/** O plenário das cotas, a troca de cotas na fusão e a votação que a decide. */
export default function FundControlIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = FUND_CONTROL_TIMELINE[beat] ?? FUND_CONTROL_TIMELINE[0];
  if (now.view === "swap") return <Swap swapped={now.swapped} />;
  if (now.view === "vote") return <Vote now={now} />;
  return <Plenary now={now} />;
}

function Plenary({ now }: { now: Beat }) {
  const { yours, total } = now;
  const control = controlQuotas(total);
  const owned = Math.round(yours / PER_SEAT);
  const seats = Array.from({ length: total / PER_SEAT }, (_, index): SeatTone =>
    index < owned ? "yours" : index < quotas / PER_SEAT ? "others" : "fresh",
  );
  const slack = yours - control;
  const safe = slack >= 0;
  const stamp =
    total > quotas
      ? "sem controle, e você não vendeu nada"
      : safe
        ? "ninguém tira você da gestão"
        : "mais uma cota vendida e o controle acaba";

  return (
    <>
      <Figure.Heading>A gestora tem {displayNumber(total, 0)} cotas: cada cadeira são 100</Figure.Heading>

      <div className="flex min-h-0 flex-1 flex-col items-center gap-2">
        <span className="text-xs text-secondary-foreground">metade das cotas: {displayNumber(total / 2, 0)}</span>
        <Figure.Hemicycle seats={seats} />
        <div className="flex shrink-0 flex-wrap justify-center gap-x-4 text-xs text-secondary-foreground">
          <span className="text-primary">suas</span>
          <span>outros</span>
          {total > quotas && <span className="text-warning">{displayNumber(total - quotas, 0)} novas</span>}
        </div>

        {/* A folga acima do controle */}
        <div className="grid w-full shrink-0 gap-1">
          <div className="flex justify-between text-xs">
            <span className="text-secondary-foreground">
              {safe ? "Folga" : slack === -1 ? "Falta" : "Faltam"} · controle: {displayNumber(control, 0)} cotas
            </span>
            <b className={cn("font-mono font-semibold", safe ? "text-success" : "text-destructive")}>
              {displayNumber(Math.abs(slack), 0)} {Math.abs(slack) === 1 ? "cota" : "cotas"}
            </b>
          </div>
          <div className="h-3 overflow-hidden rounded-full bg-muted">
            <i
              className={cn(
                "block h-full rounded-full transition-[width] duration-700 ease-out motion-reduce:transition-none",
                safe ? "bg-success" : "bg-destructive",
              )}
              style={{ width: `${Math.min(100, (Math.abs(slack) / CONTROL.slack) * 100)}%` }}
            />
          </div>
        </div>
        <Figure.Reveal show={yours > 0} enter="pop" className="shrink-0">
          <Badge variant={safe ? "success" : "destructive"} size="chip">
            {stamp}
          </Badge>
        </Figure.Reveal>
      </div>

      <Figure.Readout
        items={[
          { label: "Suas cotas", value: <Figure.Counting value={yours} format={(v) => displayNumber(v, 0)} /> },
          { label: "Cotas da gestora", value: <Figure.Counting value={total} format={(v) => displayNumber(v, 0)} /> },
          {
            label: "Sua parte",
            value: displayPercent(yours / total, 1, { trim: true }),
            tone: yours > 0 && !safe ? "danger" : "default",
          },
        ]}
      />
    </>
  );
}

function Coin({ price, className }: { price: number; className?: string }) {
  return (
    <span
      className={cn(
        "grid shrink-0 place-items-center rounded-full font-mono text-xs font-semibold text-primary-foreground",
        className,
      )}
    >
      {displayMoneyWhole(price)}
    </span>
  );
}

function Swap({ swapped }: { swapped: boolean }) {
  return (
    <>
      <Figure.Heading>Fusão: as suas {merger.quotas} cotas trocam de gestora</Figure.Heading>

      <div className="grid min-h-0 flex-1 content-center gap-2">
        <div className="grid grid-cols-[1fr_auto_1fr] text-center text-xs font-semibold text-secondary-foreground">
          <span>gestora que some</span>
          <span className="w-10" />
          <span>gestora que fica</span>
        </div>
        {Array.from({ length: COINS }, (_, index) => (
          <div key={index} className="grid grid-cols-[1fr_auto_1fr] items-center">
            <span className="flex justify-center gap-2">
              <Coin price={merger.price} className="size-11 bg-muted-foreground" />
              <Coin price={merger.price} className="size-11 bg-muted-foreground" />
            </span>
            <ArrowRight className="mx-3 size-4 text-muted-foreground" />
            <Figure.Reveal show={swapped} enter="pop" className="flex justify-center">
              <Coin price={merger.survivorPrice} className="size-13 bg-primary" />
            </Figure.Reveal>
          </div>
        ))}
        <span className="text-center text-xs text-secondary-foreground">
          2 cotas viram 1, pelo valor justo de cada uma
        </span>
        <Figure.Reveal show={swapped} enter="pop" className="flex justify-center">
          <Badge variant="success" size="chip">
            o valor não muda na troca
          </Badge>
        </Figure.Reveal>
      </div>

      <Figure.Readout
        items={[
          {
            label: "Suas cotas",
            value: displayNumber(swapped ? CONTROL.swapped : merger.quotas, 0),
          },
          { label: "Valor de cada uma", value: displayMoneyWhole(swapped ? merger.survivorPrice : merger.price) },
          { label: "Suas cotas valem", value: displayMoneyWhole(CONTROL.value) },
        ]}
      />
    </>
  );
}

function Tally({ name, share, voted }: { name: string; share: number; voted: boolean }) {
  return (
    <div className="grid gap-1">
      <div className="flex justify-between text-xs">
        <span className="font-semibold">{name}</span>
        <Figure.Reveal show={voted} className="font-mono font-semibold text-success">
          {displayPercent(share, 0)} a favor: aprovada
        </Figure.Reveal>
      </div>
      <div className="relative h-4 overflow-hidden rounded-full bg-muted">
        <i
          className="block h-full bg-success transition-[width] duration-700 ease-out motion-reduce:transition-none"
          style={{ width: voted ? `${share * 100}%` : 0 }}
        />
        <i className="absolute inset-y-0 left-1/2 w-0.5 bg-foreground" />
      </div>
    </div>
  );
}

function Outcome({ title, children }: { title: string; children: string }) {
  return (
    <div className="grid content-start gap-1 rounded-lg border bg-card px-3 py-2">
      <b className="text-xs font-semibold text-secondary-foreground">{title}</b>
      <span className="text-[13px]">{children}</span>
    </div>
  );
}

function Vote({ now }: { now: Beat }) {
  return (
    <>
      <Figure.Heading>Quem decide a fusão, e o que acontece com você</Figure.Heading>

      <div className="grid min-h-0 flex-1 content-center gap-5">
        <Tally name="Gestora que some" share={votes.absorbed} voted={now.voted} />
        <Tally name="Gestora que fica" share={votes.survivor} voted={now.voted} />
        <span className="text-xs text-secondary-foreground">Na que some, o seu voto muda o que você leva:</span>
        <Figure.Reveal show={now.fork} className="grid grid-cols-2 gap-2">
          <Outcome title="A favor ou não votou">
            {`${CONTROL.swapped} cotas da gestora que fica: ${displayMoneyWhole(CONTROL.value)}`}
          </Outcome>
          <Outcome title="Votou contra">{`${displayMoneyWhole(CONTROL.value)} em dinheiro, e você sai`}</Outcome>
        </Figure.Reveal>
        <Figure.Reveal show={now.covered} enter="pop" className="flex justify-center">
          <Badge variant="success" size="chip">
            o caixa cobre as saídas
          </Badge>
        </Figure.Reveal>
      </div>
    </>
  );
}
