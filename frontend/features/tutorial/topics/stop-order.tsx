import { motion, useTransform } from "motion/react";
import { Lock, Zap } from "lucide-react";
import { Badge } from "@/shared/components/ui/badge";
import { displayMoney, displayMoneyWhole, displayPercent } from "@/shared/lib/utils/display";
import { RichText } from "../components/rich-text";
import { Figure } from "../figure/figure";
import { useTween } from "../figure/motion-core";
import {
  barAt,
  STOP_CANDLES,
  STOP_EXAMPLE,
  STOP_PATH,
  STOP_TIMELINE,
  STOP_TRIGGER_DAY,
  tradingDayLabels,
} from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { size: SIZE, buy: BUY, trigger: TRIGGER, floor: FLOOR } = STOP_EXAMPLE;
const TOP = 21;
const BOTTOM = 14.5;
const TICKS = [15, 16, 17, 18, 19, 20, 21];
const DAYS = tradingDayLabels("2026-03-02", STOP_CANDLES.length);
const LOW_DAY = 4;
const BEFORE = STOP_CANDLES.slice(0, STOP_TRIGGER_DAY);
const AFTER = STOP_CANDLES.slice(STOP_TRIGGER_DAY + 1);

// Posição no gráfico, em % da área de desenho: o pregão na horizontal e o preço na vertical
const px = (day: number) => ((day + 0.5) / STOP_CANDLES.length) * 100;
const py = (price: number) => ((TOP - price) / (TOP - BOTTOM)) * 100;

const result = (price: number) => (price - BUY) * SIZE;
const signed = (value: number) => `${value < 0 ? "−" : "+"}${displayMoneyWhole(Math.abs(value))}`;
const change = (price: number) => {
  const value = price / BUY - 1;
  return `${value < 0 ? "−" : "+"}${displayPercent(Math.abs(value), 0)}`;
};
const outcome = (price: number) => `${signed(Math.round(result(price)))} · ${change(price)}`;

/** As falas da comparação com a venda limitada, na ordem dos momentos `why` da cena. */
const WHY_LINES = [
  `Por que não uma **limitada** a ${displayMoney(TRIGGER)}?`,
  `“${displayMoney(TRIGGER)} ou mais” já serve a ${displayMoney(BUY)}: **venderia na hora**.`,
  "O **stop** fica guardado até o preço cair lá.",
];

/** O preço pregão a pregão, o gatilho esperando, o toque que vende e a queda que viria sem ele. */
export default function StopOrderIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = STOP_TIMELINE[beat] ?? STOP_TIMELINE[0];
  const day = useTween(now.day, now.move, "linear");
  const live = useTween(now.live, now.move, "linear");
  const ghost = useTween(now.ghost, now.move, "linear");

  // O pregão em cena: os fechados, o do disparo enquanto ele anda e os que vêm sem a ordem
  const clock = useTransform([day, live, ghost], ([d = 0, l = 0, g = 0]: number[]) =>
    l > 0 ? STOP_TRIGGER_DAY + Math.ceil(g) : Math.ceil(d) - 1,
  );
  const price = useTransform([day, live], ([d = 1, l = 0]: number[]) =>
    l > 0 ? barAt(STOP_PATH, l).close : (STOP_CANDLES[Math.max(0, Math.ceil(d) - 1)]?.[3] ?? BUY),
  );
  const unprotected = useTransform([price, ghost], ([p = BUY, g = 0]: number[]) =>
    g > 0 ? (STOP_CANDLES[STOP_TRIGGER_DAY + Math.ceil(g)]?.[3] ?? p) : p,
  );
  const protectedPrice = useTransform(price, (value) => (now.sold ? TRIGGER : value));
  const dotTop = useTransform(live, (t) => `${py(barAt(STOP_PATH, t).close)}%`);
  const waiting = now.why > 0 ? `guardado: só vende se cair a ${displayMoney(TRIGGER)}` : "esperando";
  const status = now.sold ? `vendida a ${displayMoney(TRIGGER)}` : now.touched ? "disparou: a mercado" : waiting;
  const comparing = now.why === 1 || now.why === 2;

  return (
    <>
      {/* Título ou fala, e calendário */}
      <div className="flex shrink-0 items-center justify-between gap-2">
        {now.why > 0 ? (
          <p className="text-[15px] leading-[21px] font-semibold text-balance short:text-sm">
            <RichText text={WHY_LINES[now.why - 1]!} />
          </p>
        ) : (
          <Figure.Heading>
            {SIZE} ações compradas a {displayMoney(BUY)}
          </Figure.Heading>
        )}
        <Figure.DayChip day={clock} labels={DAYS} />
      </div>

      {/* Gráfico e boleta */}
      <div className="relative min-h-0 flex-1">
        <div className="absolute top-2 right-42 bottom-2 left-14">
          <Figure.Grid ticks={TICKS} y={py} format={displayMoneyWhole} />

          {/* Pregões com a ordem esperando */}
          {BEFORE.map(([open, high, low, close], index) => (
            <Figure.MovingCandle
              key={index}
              of={[day]}
              shape={(d = 0) => ({
                open,
                high,
                low,
                close,
                y: py,
                left: px(index),
                width: 10,
                opacity: d > index ? 1 : 0,
              })}
            />
          ))}
          <Figure.MovingCandle
            of={[live]}
            shape={(t = 0) => ({
              ...barAt(STOP_PATH, t),
              y: py,
              left: px(STOP_TRIGGER_DAY),
              width: 10,
              opacity: t > 0 ? 1 : 0,
            })}
          />

          {/* Sem o gatilho */}
          {AFTER.map(([open, high, low, close], index) => (
            <Figure.MovingCandle
              key={index}
              outline
              of={[ghost]}
              shape={(g = 0) => ({
                open,
                high,
                low,
                close,
                y: py,
                left: px(STOP_TRIGGER_DAY + 1 + index),
                width: 10,
                opacity: g > index ? 1 : 0,
              })}
            />
          ))}
          <Figure.Pin show={now.ghost > 0} left={px(10)} top={py(18.4)}>
            <Figure.Tag tone="muted">sem o gatilho</Figure.Tag>
          </Figure.Pin>
          <Figure.Ruler show={now.ghost > 0} left={99} from={py(BUY)} to={py(FLOOR)} tone="muted" />
          <Figure.Pin show={now.ghost > 0} left={97} top={py(15.9)} anchor="-translate-x-full -translate-y-1/2">
            <Figure.Tag tone="muted">
              {change(FLOOR)} · {displayMoneyWhole(-result(FLOOR))}
            </Figure.Tag>
          </Figure.Pin>

          {/* A compra */}
          <Figure.Dot show left={px(0)} top={py(BUY)} tone="primary" />
          <Figure.Pin show={now.why === 2} left={px(0)} top={py(BUY)}>
            <span className="block size-6 rounded-full border-2 border-split" />
          </Figure.Pin>
          <Figure.Pin show left={0} top={py(20.75)} anchor="-translate-y-1/2">
            <Figure.Tag tone="primary">compra {displayMoney(BUY)}</Figure.Tag>
          </Figure.Pin>

          {/* O gatilho */}
          <Figure.Level show={now.line} top={py(TRIGGER)} tone="destructive" thick={now.touched} />
          <Figure.Pin show={now.line} left={0} top={py(TRIGGER)} anchor="translate-y-1">
            <Figure.Tag tone="destructive">gatilho {displayMoney(TRIGGER)}</Figure.Tag>
          </Figure.Pin>
          <Figure.Ruler show={now.loss} left={px(2)} from={py(BUY)} to={py(TRIGGER)} tone="destructive" />
          <Figure.Pin show={now.loss} left={px(2)} top={py(19)} anchor="translate-x-2 -translate-y-1/2">
            <Figure.Tag tone="destructive">
              {change(TRIGGER)} · {displayMoneyWhole(-result(TRIGGER))}
            </Figure.Tag>
          </Figure.Pin>

          {/* A mínima que não chegou */}
          <Figure.Pin show={now.low} left={px(LOW_DAY)} top={py(STOP_CANDLES[LOW_DAY][2])}>
            <span className="block size-5 rounded-full border-[1.5px] border-foreground" />
          </Figure.Pin>
          <Figure.Pin show={now.low} left={px(LOW_DAY)} top={py(17.2)} anchor="-translate-x-1/3 -translate-y-1/2">
            <Badge variant="outline" size="sm">
              mínima {displayMoney(STOP_CANDLES[LOW_DAY][2])}: segue esperando
            </Badge>
          </Figure.Pin>

          {/* O toque e a venda */}
          {now.live > 0 && !now.sold && (
            <motion.i
              className="absolute size-2.5 -translate-x-1/2 -translate-y-1/2 rounded-full bg-foreground ring-2 ring-background"
              style={{ left: `${px(STOP_TRIGGER_DAY)}%`, top: dotTop }}
            />
          )}
          <Figure.Pin show={now.touched} left={px(STOP_TRIGGER_DAY)} top={py(TRIGGER)}>
            <span className="block size-6 rounded-full border-2 border-destructive" />
          </Figure.Pin>
          <Figure.Pin show={now.touched && !now.sold} left={px(7)} top={py(16.8)} anchor="-translate-x-2/3">
            <Badge variant="warning" size="sm">
              tocou {displayMoney(TRIGGER)}: venda a mercado
            </Badge>
          </Figure.Pin>
          <Figure.Dot show={now.sold} left={px(STOP_TRIGGER_DAY)} top={py(TRIGGER)} tone="destructive" />
          <Figure.Pin show={now.sold && now.ghost === 0} left={px(7)} top={py(16.8)} anchor="-translate-x-2/3">
            <Badge variant="destructive" size="sm">
              vendeu a {displayMoney(TRIGGER)} · −{displayMoneyWhole(-result(TRIGGER))}
            </Badge>
          </Figure.Pin>
          <Figure.Pin show={now.sold && now.ghost > 0} left={px(7)} top={py(17.2)} anchor="-translate-x-full">
            <Figure.Tag tone="destructive">vendeu {displayMoney(TRIGGER)}</Figure.Tag>
          </Figure.Pin>
          <Figure.Pin show={now.saved} left={px(3)} top={py(15.4)}>
            <Badge variant="success" size="sm">
              o gatilho poupou {displayMoneyWhole(result(TRIGGER) - result(FLOOR))}
            </Badge>
          </Figure.Pin>
        </div>

        {/* Modo da ordem e cartão dela, na altura do gatilho */}
        <div className="absolute top-2 right-0 bottom-2 w-40">
          <Figure.Reveal show={now.mode} enter="pop">
            <Badge variant="inverse" size="chip">
              <Zap />
              Esperar um gatilho
            </Badge>
          </Figure.Reveal>
          <div className="absolute inset-x-0 -translate-y-1/2" style={{ top: `${py(TRIGGER)}%` }}>
            <Figure.Reveal show={comparing}>
              <Figure.Ticket
                title="Venda limitada"
                rows={[["", `${displayMoney(TRIGGER)} ou mais`]]}
                status={now.why === 2 ? `vendeu na hora, perto de ${displayMoney(BUY)}` : undefined}
                done
              />
            </Figure.Reveal>
          </div>
          <div className="absolute inset-x-0 -translate-y-1/2" style={{ top: `${py(TRIGGER)}%` }}>
            <Figure.Reveal show={now.ticket}>
              <Figure.Ticket
                title="Venda com gatilho"
                rows={[
                  ["Ações", String(SIZE)],
                  ["Gatilho", displayMoney(TRIGGER)],
                ]}
                status={status}
                done={now.sold}
              >
                <span className="flex items-center gap-1 text-muted-foreground">
                  {now.sold ? (
                    "posição zerada"
                  ) : (
                    <>
                      <Lock className="size-3 shrink-0" />
                      {SIZE} ações reservadas
                    </>
                  )}
                </span>
              </Figure.Ticket>
            </Figure.Reveal>
          </div>
        </div>
      </div>

      <Figure.Readout
        items={[
          { label: "Preço da ação", value: <Figure.Live of={[unprotected]} format={displayMoney} /> },
          {
            label: "Com o gatilho",
            value: <Figure.Live of={[protectedPrice]} format={outcome} />,
          },
          {
            label: "Sem o gatilho",
            value: <Figure.Live of={[unprotected]} format={outcome} />,
          },
        ]}
      />
    </>
  );
}
