import { Badge } from "@/shared/components/ui/badge";
import { Figure } from "../figure/figure";
import { PHASES, summaryScore, type Vote } from "../lib/indicator-examples";
import type { IllustrationProps } from "../lib/topics";
import { PricePanel } from "./indicator-price";
import { closeMark } from "./indicator-marks";

// Passos do texto (índices de `steps` em topics.ts)
const SCORE = 1;
const HIT = 2;
const MISS = 3;

const RALLY_DAY = 50;
const BOTTOM_DAY = PHASES.bottom + 1;

const VOTE_LABEL = { buy: "Compra", neutral: "Neutro", sell: "Venda" } as const satisfies Record<Vote, string>;
const VOTE_BADGE = { buy: "success", neutral: "secondary", sell: "destructive" } as const satisfies Record<
  Vote,
  string
>;

const BANDS = [
  { label: "Venda forte", from: -100, to: -50, tone: "destructive" },
  { label: "Venda", from: -50, to: -20, tone: "warning" },
  { label: "Neutro", from: -20, to: 20, tone: "info" },
  { label: "Compra", from: 20, to: 50, tone: "success" },
  { label: "Compra forte", from: 50, to: 100, tone: "success" },
] as const;

const TICKS = [-100, -50, -20, 20, 50, 100].map((value) => ({ value, label: `${value}%` }));

const percent = (score: number) => `${Math.round(score * 100)}%`;

/** Os votos dos sete indicadores e a nota do Resumo técnico no meio da alta (Compra) e no fundo (Neutro). */
export default function TechnicalSummaryIllustration({ step }: IllustrationProps) {
  const day = step === MISS ? BOTTOM_DAY : RALLY_DAY;
  const { votes, buys, sells, counted, score } = summaryScore(day - 1);
  const pct = score * 100;

  return (
    <Figure.Frame>
      <Figure.Heading>
        Resumo técnico no fechamento do dia {day}: {buys} compras e {sells} vendas de {counted} votos
      </Figure.Heading>
      <div className="h-24 shrink-0">
        <PricePanel
          reveal={1}
          marks={[
            closeMark(RALLY_DAY, `dia ${RALLY_DAY}`, step !== MISS, { anchor: "end" }),
            closeMark(PHASES.top + 1, "R$ 38,50", step === HIT, { anchor: "end", lift: 4 }),
            closeMark(BOTTOM_DAY, `dia ${BOTTOM_DAY}`, step === MISS, { below: true }),
          ]}
        />
      </div>
      <div className="grid grid-cols-4 gap-1.5">
        {votes.map((vote) => (
          <Figure.Part
            key={vote.name}
            lit={step !== SCORE}
            className="flex items-center justify-between gap-2 rounded-md border bg-card px-2.5 py-1.5 text-xs"
          >
            <span className="font-medium">{vote.name}</span>
            {vote.vote === null ? (
              <span className="text-muted-foreground">sem pregões</span>
            ) : (
              <Badge variant={VOTE_BADGE[vote.vote]} size="sm">
                {VOTE_LABEL[vote.vote]}
              </Badge>
            )}
          </Figure.Part>
        ))}
        <Figure.Part
          lit={step !== SCORE}
          className="flex items-center justify-between gap-2 rounded-md border border-dashed px-2.5 py-1.5 text-xs text-muted-foreground"
        >
          <span>ATR</span>
          <span>sem lado</span>
        </Figure.Part>
      </div>
      <Figure.ScoreBar
        min={-100}
        max={100}
        ticks={TICKS}
        bands={BANDS.map((band) => ({ ...band, hit: pct >= band.from && pct < band.to }))}
        lit={step >= SCORE}
        markers={[
          {
            value: pct,
            label: `(${buys} − ${sells}) ÷ ${counted} = ${percent(score)}`,
            lit: step >= SCORE,
          },
        ]}
      />
    </Figure.Frame>
  );
}
