import { motion, useTransform } from "motion/react";
import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole, displayNumber } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useInstantMotion, useTween } from "../figure/motion-core";
import { REAL, REAL_TIMELINE, realReturn } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const AXIS = { min: 9_800, max: 11_000, ticks: [10_000, 10_200, 10_400, 10_600, 10_800] } as const;
const PRICE_END = REAL.start * (1 + REAL.inflation);
const MONTHS = 12;
const SQUARES = 100;
const EXTRA_SQUARES = 2;

// Posição vertical no gráfico, em % da altura da área de desenho
const heightOf = (value: number) => `${((value - AXIS.min) / (AXIS.max - AXIS.min)) * 100}%`;

/** O que o saldo compra, para um rendimento nominal: a parte da compra inteira e o retorno real. */
function purchase(nominal: number) {
  return {
    saldo: REAL.start * (1 + nominal),
    share: (1 + nominal) / (1 + REAL.inflation),
    real: realReturn(nominal, REAL.inflation),
  };
}

const signed = (value: number) => `${value < 0 ? "−" : "+"}${displayNumber(Math.abs(value) * 100, 2)}%`;

type Look = "hidden" | "fill" | "missing" | "extra";

const LOOKS: Record<Look, string> = {
  hidden: "scale-50 border-transparent opacity-0",
  fill: "border-transparent bg-primary/70",
  missing: "border-dashed border-destructive bg-destructive/15",
  extra: "border-transparent bg-success",
};

function Square({ look, delay }: { look: Look; delay: number }) {
  const instant = useInstantMotion();
  return (
    <i
      className={cn(
        "block aspect-square rounded-[2px] border transition-[opacity,transform,background-color,border-color] duration-400 ease-[cubic-bezier(0,0,0.58,1)]",
        instant && "transition-none",
        LOOKS[look],
      )}
      style={{ transitionDelay: instant ? undefined : `${delay}ms` }}
    />
  );
}

/** O dinheiro que rendeu contra o preço das coisas, que subiu: as colunas crescem mês a mês e os quadrados mostram o que o saldo compra. */
export default function RealReturnIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = REAL_TIMELINE[beat] ?? REAL_TIMELINE[0];
  const month = useTween(now.month, now.move, "linear");
  const saldo = useTween(now.saldo, now.move, "linear");
  const price = useTween(now.price, now.move, "linear");
  const saldoHeight = useTransform(saldo, heightOf);
  const priceHeight = useTransform(price, heightOf);
  const lineBottom = useTransform(saldo, heightOf);
  const badgeBottom = useTransform(
    [saldo, price],
    ([a, b]: number[]) => `calc(${heightOf(Math.max(a ?? 0, b ?? 0))} + 28px)`,
  );
  const high = now.step === 3;
  const nominal = high ? REAL.high : REAL.low;
  const { saldo: saldoEnd, share, real } = purchase(nominal);
  const gap = saldoEnd - PRICE_END;
  const filled = now.grid === 2 ? SQUARES : SQUARES - 1;

  return (
    <>
      {/* Título e calendário */}
      <div className="flex shrink-0 items-center justify-between gap-2">
        <Figure.Heading>Um ano de rendimento contra um ano de preços</Figure.Heading>
        <Figure.MonthChip month={month} />
      </div>
      <Figure.Months month={month} count={MONTHS} every={3} className="shrink-0" />

      <div className="flex min-h-0 flex-1 gap-4">
        {/* Colunas: o saldo e a mesma compra */}
        <div className="relative min-h-0 min-w-0 flex-1">
          <div className="absolute top-3 right-2 bottom-14 left-16">
            {AXIS.ticks.map((tick) => (
              <div
                key={tick}
                className="absolute inset-x-0 border-t border-border/70"
                style={{ bottom: heightOf(tick) }}
              >
                <span className="absolute right-full -translate-y-1/2 pr-2 font-mono text-xs whitespace-nowrap text-secondary-foreground">
                  {displayMoneyWhole(tick)}
                </span>
              </div>
            ))}
            <div className="absolute inset-0 flex items-end justify-around">
              <div className="relative h-full w-[34%]">
                <motion.div
                  className="absolute inset-x-0 bottom-0 rounded-t-sm bg-primary"
                  style={{ height: saldoHeight }}
                >
                  <b className="absolute bottom-full left-1/2 -translate-x-1/2 pb-1 font-mono text-xs font-semibold whitespace-nowrap text-primary">
                    <Figure.Live of={[saldo]} format={displayMoneyWhole} />
                  </b>
                </motion.div>
              </div>
              <div className="relative h-full w-[34%]">
                <motion.div
                  className="absolute inset-x-0 bottom-0 rounded-t-sm bg-warning"
                  style={{ height: priceHeight }}
                >
                  <b className="absolute bottom-full left-1/2 -translate-x-1/2 pb-1 font-mono text-xs font-semibold whitespace-nowrap text-warning">
                    <Figure.Live of={[price]} format={displayMoneyWhole} />
                  </b>
                </motion.div>
              </div>
            </div>
            {/* Diferença entre o saldo e a compra */}
            <Figure.Reveal show={now.result} className="pointer-events-none absolute inset-0">
              <motion.i
                className="absolute inset-x-0 border-t border-dashed border-foreground/50"
                style={{ bottom: lineBottom }}
              />
              <motion.div className="absolute left-1/2 -translate-x-1/2" style={{ bottom: badgeBottom }}>
                <Badge variant={gap < 0 ? "destructive" : "success"} size="sm" numeric>
                  {gap < 0 ? "−" : "+"}
                  {displayMoneyWhole(Math.abs(gap))}
                </Badge>
              </motion.div>
            </Figure.Reveal>
          </div>
          {/* Rótulos das colunas */}
          <div className="absolute right-2 bottom-0 left-16 flex h-12 justify-around text-center">
            <div className="grid w-[34%] content-start gap-0.5">
              <b className="text-xs font-semibold text-primary">Seu saldo</b>
              <span className="text-xs text-secondary-foreground">rende {displayNumber(nominal * 100, 0)}%</span>
            </div>
            <div className="grid w-[34%] content-start gap-0.5">
              <b className="text-xs font-semibold text-warning">A mesma compra</b>
              <span className="text-xs text-secondary-foreground">
                inflação {displayNumber(REAL.inflation * 100, 0)}%
              </span>
            </div>
          </div>
          <span className="absolute bottom-0 left-0 text-xs text-muted-foreground">
            eixo a partir de {displayMoneyWhole(AXIS.min)}
          </span>
        </div>

        {/* Quadrados: a compra inteira e o que o saldo alcança */}
        <div className="grid w-[38%] min-w-0 shrink-0 content-start gap-2">
          <div className="grid gap-0.5">
            <b className="text-xs font-semibold">O que o saldo compra</b>
            <span className="text-xs text-secondary-foreground">100 quadrados = a compra inteira</span>
          </div>
          <div className="grid grid-cols-10 gap-[3px]">
            {Array.from({ length: SQUARES + EXTRA_SQUARES }, (_, index) => {
              const look: Look =
                now.grid === 0
                  ? "hidden"
                  : index < filled
                    ? "fill"
                    : index < SQUARES
                      ? "missing"
                      : now.grid === 2
                        ? "extra"
                        : "hidden";
              const delay =
                index < SQUARES && (now.grid === 1 || index >= filled) ? index * 8 : (index - SQUARES) * 120;
              return <Square key={index} look={look} delay={Math.max(delay, 0)} />;
            })}
          </div>
          <Figure.Reveal show={now.result} className="grid gap-0.5">
            <span className="font-mono text-xs text-secondary-foreground">
              {displayMoneyWhole(saldoEnd)} ÷ {displayMoneyWhole(PRICE_END)}
            </span>
            <b className="font-mono text-sm font-semibold">{displayNumber(share * 100, 2)}% da compra</b>
            <b className={cn("font-mono text-sm font-semibold", real < 0 ? "text-destructive" : "text-success")}>
              retorno real {signed(real)}
            </b>
          </Figure.Reveal>
        </div>
      </div>
    </>
  );
}
