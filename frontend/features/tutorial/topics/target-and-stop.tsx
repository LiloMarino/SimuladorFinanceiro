import { useTransform } from "motion/react";
import { Target } from "lucide-react";
import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { displayMoney, displayMoneyWhole, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useTween } from "../figure/motion-core";
import { valueAtIndex, type Point } from "../figure/plot";
import {
  exitPrice,
  TARGET_EXAMPLE,
  TARGET_FALL,
  TARGET_HISTORY,
  TARGET_RISE,
  TARGET_TIMELINE,
  tradingDayLabels,
} from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { size: SIZE, average: AVERAGE, today: TODAY, target, protection } = TARGET_EXAMPLE;
const TARGET = exitPrice(target);
const STOP = exitPrice(-protection);
const ON_TODAY = exitPrice(target, TODAY);
const TOP = 23.3;
const BOTTOM = 18.3;
const TICKS = [19, 20, 21, 22, 23];
const NOW = TARGET_HISTORY.length - 1;
const SLOTS = NOW + TARGET_RISE.length - 1;
const DAYS = tradingDayLabels("2026-05-04", SLOTS + 1);
const GAIN = Math.round((TARGET - AVERAGE) * SIZE);
const LOSS = Math.round((AVERAGE - STOP) * SIZE);

// Posição no gráfico, em % da área de desenho: o pregão na horizontal e o preço na vertical
const px = (day: number) => (day / SLOTS) * 100;
const py = (price: number) => ((TOP - price) / (TOP - BOTTOM)) * 100;

const series = (prices: readonly number[], from: number): Point[] =>
  prices.map((price, index) => [px(from + index), py(price)] as const);
const HISTORY_LINE = series(TARGET_HISTORY, 0);
const RISE_LINE = series(TARGET_RISE, NOW);
const FALL_LINE = series(TARGET_FALL, NOW);

const percent = (value: number) => displayPercent(value, 0);

/** O preço médio, o alvo e a proteção medidos sobre ele, o alvo executando e a proteção cancelada. */
export default function TargetAndStopIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = TARGET_TIMELINE[beat] ?? TARGET_TIMELINE[0];
  const hist = useTween(now.hist, now.move, "linear");
  const up = useTween(now.up, now.move, "linear");
  const down = useTween(now.down, now.move, "linear");
  const clock = useTransform([hist, up], ([h = 0, u = 0]: number[]) => (u > 0 ? NOW + u : h));
  const price = useTransform([hist, up], ([h = 0, u = 0]: number[]) =>
    u > 0 ? valueAtIndex(TARGET_RISE, u) : valueAtIndex(TARGET_HISTORY, h),
  );

  return (
    <>
      {/* Título e calendário */}
      <div className="flex shrink-0 items-center justify-between gap-2">
        <Figure.Heading>
          {SIZE} ações · preço médio {displayMoney(AVERAGE)}
        </Figure.Heading>
        <Figure.DayChip day={clock} labels={DAYS} />
      </div>

      {/* Gráfico e boletas */}
      <div className="relative min-h-0 flex-1">
        <div className="absolute top-2 right-42 bottom-2 left-14">
          <Figure.Grid ticks={TICKS} y={py} format={displayMoneyWhole} />

          {/* Preço médio e preço andando */}
          <Figure.Level show top={py(AVERAGE)} tone="foreground" />
          <Figure.Pin show left={0} top={py(AVERAGE)} anchor="translate-y-1">
            <Figure.Tag tone="foreground">preço médio {displayMoney(AVERAGE)}</Figure.Tag>
          </Figure.Pin>
          <Figure.Canvas>
            <Figure.Trace points={HISTORY_LINE} progress={hist} className="stroke-foreground" />
            <Figure.Trace points={RISE_LINE} progress={up} className="stroke-success" />
            <Figure.Trace points={FALL_LINE} progress={down} className="stroke-muted-foreground" dashed />
          </Figure.Canvas>
          <Figure.Dot show={now.today} left={px(NOW)} top={py(TODAY)} tone="foreground" />
          <Figure.Pin show={now.today && !now.onToday} left={px(NOW)} top={py(TODAY - 0.3)}>
            <Figure.Tag tone="foreground">hoje {displayMoney(TODAY)}</Figure.Tag>
          </Figure.Pin>

          {/* O alvo, sobre o preço médio e, para comparar, sobre o preço de hoje */}
          <Figure.Ruler show={now.gain} left={px(1.5)} from={py(AVERAGE)} to={py(TARGET)} tone="success" />
          <Figure.Pin show={now.gain} left={px(1.5)} top={py(21)} anchor="translate-x-2 -translate-y-1/2">
            <Figure.Tag tone="success">
              +{percent(target)} sobre {displayMoney(AVERAGE)}
            </Figure.Tag>
          </Figure.Pin>
          <Figure.Level show={now.targetLine} top={py(TARGET)} tone="success" thick={now.hit} />
          <Figure.Pin show={now.targetLine} left={0} top={py(TARGET)} anchor="translate-y-1">
            <Figure.Tag tone="success">alvo {displayMoney(TARGET)}</Figure.Tag>
          </Figure.Pin>
          <Figure.Level show={now.onToday} top={py(ON_TODAY)} tone="muted" from={px(NOW)} />
          <Figure.Ruler show={now.onToday} left={px(NOW)} from={py(TODAY)} to={py(ON_TODAY)} tone="muted" />
          <Figure.Pin show={now.onToday} left={100} top={py(ON_TODAY)} anchor="-translate-x-full -translate-y-full">
            <Figure.Tag tone="muted">
              sobre {displayMoney(TODAY).replace("R$", "").trim()}: {displayMoney(ON_TODAY)}
            </Figure.Tag>
          </Figure.Pin>

          {/* A proteção */}
          <Figure.Ruler show={now.loss} left={px(1.5)} from={py(AVERAGE)} to={py(STOP)} tone="destructive" />
          <Figure.Pin show={now.loss} left={px(1.5)} top={py(19.5)} anchor="translate-x-2 -translate-y-1/2">
            <Figure.Tag tone="destructive">−{percent(protection)}</Figure.Tag>
          </Figure.Pin>
          <Figure.Level show={now.stopLine} top={py(STOP)} tone="destructive" />
          <Figure.Pin show={now.stopLine} left={0} top={py(STOP)} anchor="translate-y-1">
            <Figure.Tag tone="destructive">proteção {displayMoney(STOP)}</Figure.Tag>
          </Figure.Pin>

          {/* A venda no alvo e o que a proteção teria feito na queda */}
          <Figure.Dot show={now.hit} left={px(SLOTS)} top={py(TARGET)} tone="success" />
          <Figure.Pin show={now.hit} left={100} top={py(22.6)} anchor="-translate-x-full -translate-y-1/2">
            <Badge variant="success" size="sm">
              alvo: +{displayMoneyWhole(GAIN)}
            </Badge>
          </Figure.Pin>
          <Figure.Dot show={now.fell} left={px(SLOTS)} top={py(STOP)} tone="muted" hollow />
          <Figure.Pin show={now.fell} left={0} top={py(19.35)} anchor="-translate-y-1/2">
            <span className="grid justify-items-start">
              <Figure.Tag tone="muted">se caísse: proteção vende</Figure.Tag>
              <Figure.Tag tone="muted">
                a {displayMoney(STOP)} · −{displayMoneyWhole(LOSS)}
              </Figure.Tag>
            </span>
          </Figure.Pin>
        </div>

        {/* Modo da ordem e as duas boletas, cada uma na altura da sua linha */}
        <div className="absolute top-2 right-0 bottom-2 w-40">
          <Figure.Reveal show={now.mode} enter="pop">
            <Badge variant="inverse" size="chip">
              <Target />
              Alvo e proteção
            </Badge>
          </Figure.Reveal>
          <div className="absolute inset-x-0 -translate-y-1/2" style={{ top: `${py(TARGET)}%` }}>
            <Figure.Reveal show={now.targetTicket}>
              <Figure.Ticket
                title={`Alvo · +${percent(target)}`}
                rows={[
                  ["Vende", String(SIZE)],
                  ["Preço", displayMoney(TARGET)],
                ]}
                status={now.hit ? `vendeu a ${displayMoney(TARGET)}` : "armado"}
                done={now.hit}
              />
            </Figure.Reveal>
          </div>
          <div className="absolute inset-x-0 -translate-y-1/2 text-center" style={{ top: `${py(20.55)}%` }}>
            <Figure.Reveal show={now.pair}>
              <span className={cn("text-xs font-medium", now.broken ? "text-muted-foreground" : "text-primary")}>
                {now.broken ? "par desfeito" : "em par: uma executa, a outra cancela"}
              </span>
            </Figure.Reveal>
          </div>
          <div className="absolute inset-x-0 -translate-y-1/2" style={{ top: `${py(STOP)}%` }}>
            <Figure.Reveal show={now.stopTicket}>
              <Figure.Ticket
                title={`Proteção · −${percent(protection)}`}
                rows={[
                  ["Vende", String(SIZE)],
                  ["Preço", displayMoney(STOP)],
                ]}
                status={now.canceled ? "cancelada sozinha" : "armada"}
                dimmed={now.canceled}
              />
            </Figure.Reveal>
          </div>
        </div>
      </div>

      <Figure.Readout
        items={[
          { label: "Preço da ação", value: <Figure.Live of={[price]} format={displayMoney} /> },
          { label: "Alvo", value: now.targetLine ? displayMoney(TARGET) : "—" },
          { label: "Proteção", value: now.canceled ? "cancelada" : now.stopLine ? displayMoney(STOP) : "—" },
          {
            label: "Resultado",
            value: now.hit ? `+${displayMoneyWhole(GAIN)} · +${percent(target)}` : "—",
            tone: now.hit ? "success" : "default",
          },
        ]}
      />
    </>
  );
}
