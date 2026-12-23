import { TrendingUp, TriangleAlert } from "lucide-react";
import { useId } from "react";
import { Badge } from "@/shared/components/ui/badge";
import { displayMoneyWhole, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { clamp, glide, kick, settle } from "../figure/scene-math";
import { Block, Bounce, Coin, Hatch, Plate, Rule, SvgColumn } from "../figure/shapes";
import { PENSION, PENSION_TIMELINE, pensionExample } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const MAX = 7_500;
const LABELS = ["hoje", "daqui a 5 anos", "daqui a 10 anos"];

/** O que chega por mês ao Aposentado, contra a conta, ao lado do cofre da previdência e do imposto do resgate. */
export default function PensionIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = PENSION_TIMELINE[beat] ?? PENSION_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);

  return (
    <Figure.Stage
      title="O que chega por mês ao Aposentado"
      chip={
        <Badge variant="inverse" size="chip" numeric>
          <TrendingUp />
          {`IPCA de ${displayPercent(PENSION.inflation, 0)} ao ano`}
        </Badge>
      }
    >
      {(size) => <Income t={t} {...size} />}
    </Figure.Stage>
  );
}

function Income({ t, width: W, height: H }: { t: number; width: number; height: number }) {
  const id = useId();
  const example = pensionExample();
  const { converted, redeemed, realRate, earlyTax, lateTax } = PENSION;
  const b = PENSION_TIMELINE.map((cue) => cue.start);
  const at = {
    convert: b[1]! + 0.9,
    fifth: b[2]! + 0.5,
    tenth: b[2]! + 1.7,
    redeem: b[3]! + 0.5,
    late: b[3]! + 2.2,
  };

  const panel = Math.min(170, W * 0.3);
  const base = H - 40;
  const left = panel + 62;
  const right = W - 4;
  const Y = (value: number) => base - (value / MAX) * (base - 52);
  const slot = (right - left) / 3;
  const width = Math.min(70, slot - 34);
  const present = settle(t, b[0]! + 0.3, 0.9);
  const added = glide(t, at.convert + 0.7, 0.6);
  const sealAt = (x: number) => ({ left: (x / W) * 100, top: (16 / H) * 100 });
  const rightSeal = { ...sealAt(right), anchor: "-translate-x-full -translate-y-1/2" };

  return (
    <>
      <svg className="absolute inset-0 size-full overflow-visible">
        <Hatch id={`${id}-tax`} tone="danger" />
        {[0, 2_000, 4_000, 6_000].map((value) => (
          <g key={value}>
            <Rule from={left} to={right} y={Y(value)} className={value ? "stroke-border" : "stroke-input"} />
            <Figure.SvgText textAnchor="end" x={left - 7} y={Y(value) + 4}>
              {value ? `R$ ${value / 1_000} mil` : "0"}
            </Figure.SvgText>
          </g>
        ))}
        {example.years.map((column, i) => {
          const center = left + slot * (i + 0.5);
          const x = center - width / 2;
          const grown = i === 0 ? present : glide(t, i === 1 ? at.fifth : at.tenth, 1);
          const income = column.income * grown;
          const extra = column.extra * added * grown;
          const billY = Y(column.bill * grown);
          return (
            <g key={column.years}>
              <Figure.SvgText
                kind="label"
                textAnchor="middle"
                x={center}
                y={base + 16}
                opacity={i ? 0.35 + 0.65 * clamp(grown) : 1}
              >
                {LABELS[i]}
              </Figure.SvgText>
              {grown > 0 ? (
                <>
                  <SvgColumn x={x} width={width} from={base} to={Y(income)} className="fill-primary" />
                  <Block
                    x={x}
                    y={Y(income + extra)}
                    width={width}
                    height={Y(income) - Y(income + extra) - 1}
                    radius={2}
                    className="fill-chart-4"
                  />
                  <Figure.SvgText
                    kind="value"
                    textAnchor="middle"
                    x={center}
                    y={Y(income / 5)}
                    className="fill-primary-foreground"
                  >
                    {displayMoneyWhole(Math.round(income))}
                  </Figure.SvgText>
                  {added > 0.5 ? (
                    <Plate
                      x={center}
                      y={Y(income + extra) - 8}
                      className="fill-chart-4"
                      stroke="stroke-chart-4/30"
                      scale={kick(t, at.convert + 1.2)}
                    >
                      {`+${displayMoneyWhole(Math.round(extra))}`}
                    </Plate>
                  ) : null}
                  {/* A conta do mês atravessa a coluna */}
                  <Rule from={x - 12} to={x + width + 12} y={billY} className="stroke-destructive stroke-[3px]" />
                  <Plate x={center} y={billY + 19} className="fill-destructive" stroke="stroke-destructive">
                    {`conta ${displayMoneyWhole(Math.round(column.bill * grown))}`}
                  </Plate>
                </>
              ) : null}
            </g>
          );
        })}
        <Figure.SvgText kind="label" x={left} y={H - 4} opacity={present}>
          azul: aposentadoria
        </Figure.SvgText>
        {added > 0.5 ? (
          <Figure.SvgText kind="label" textAnchor="end" x={right} y={H - 4}>
            roxo: renda convertida
          </Figure.SvgText>
        ) : null}

        {/* O cofre até o terceiro passo, o imposto do resgate no quarto */}
        {t < b[3]! ? (
          <Vault t={t} at={at.convert} width={panel} base={base} opacity={present} />
        ) : (
          <g opacity={settle(t, b[3]!, 0.4)}>
            <Figure.SvgText kind="label" textAnchor="middle" x={panel / 2} y={40}>
              {`Resgatar ${displayMoneyWhole(redeemed)}`}
            </Figure.SvgText>
            <Figure.SvgText kind="label" textAnchor="middle" x={panel / 2} y={58}>
              quanto chega ao caixa
            </Figure.SvgText>
            {[
              { label: "até 2 anos", net: example.earlyNet, rate: earlyTax, when: at.redeem },
              { label: "mais de 10", net: example.lateNet, rate: lateTax, when: at.late },
            ].map((bar, i) => {
              const barWidth = (panel - 30) / 2;
              const x = 8 + i * (barWidth + 14);
              const barTop = 96;
              const grown = glide(t, bar.when, 0.8);
              const netY = base - (bar.net / redeemed) * (base - barTop) * grown;
              return (
                <g key={bar.label}>
                  <rect
                    x={x}
                    y={barTop}
                    width={barWidth}
                    height={base - barTop}
                    rx={6}
                    className="fill-card stroke-border"
                  />
                  <Block
                    x={x + 2}
                    y={netY}
                    width={barWidth - 4}
                    height={base - netY - 1}
                    radius={4}
                    className="fill-chart-3/70"
                  />
                  {grown > 0.05 ? (
                    <>
                      <Block
                        x={x + 2}
                        y={barTop + 2}
                        width={barWidth - 4}
                        height={netY - barTop - 4}
                        radius={4}
                        fill={`url(#${id}-tax)`}
                      />
                      <Plate
                        x={x + barWidth / 2}
                        y={barTop + (netY - barTop) / 2 + 3}
                        className="fill-destructive"
                        stroke="stroke-destructive"
                        opacity={grown}
                      >
                        {`IR ${displayPercent(bar.rate, 0)}`}
                      </Plate>
                      <Bounce x={x + barWidth / 2} y={(base + netY) / 2 + 4} scale={kick(t, bar.when + 0.8)}>
                        {displayMoneyWhole(Math.round((bar.net * grown) / 100) * 100)}
                      </Bounce>
                    </>
                  ) : null}
                  <Figure.SvgText kind="label" textAnchor="middle" x={x + barWidth / 2} y={base + 16}>
                    {bar.label}
                  </Figure.SvgText>
                </g>
              );
            })}
          </g>
        )}
        {t < b[3]! ? (
          <Coin
            t={t}
            at={at.convert}
            from={[panel / 2, base - 60]}
            to={[left + slot / 2, Y(4_000)]}
            duration={0.9}
            className="fill-chart-4"
          >
            {displayMoneyWhole(converted)}
          </Coin>
        ) : null}
      </svg>

      <Figure.Pin show={t >= b[0]! + 2 && t < b[1]!} {...sealAt(left + 4)} anchor="-translate-y-1/2">
        <Badge variant="info" size="chip">
          o saldo rende CDI − 1% ao ano
        </Badge>
      </Figure.Pin>
      <Figure.Pin show={t >= at.convert + 0.9 && t < b[2]!} {...rightSeal}>
        <Badge variant="info" size="chip">
          {`juro real do dia: ${displayPercent(realRate, 1)} ao ano`}
        </Badge>
      </Figure.Pin>
      <Figure.Pin show={t >= at.tenth + 0.9 && t < b[3]!} {...rightSeal}>
        <Badge variant="success" size="chip">
          <TrendingUp />
          as duas partes sobem com o IPCA
        </Badge>
      </Figure.Pin>
      <Figure.Pin show={t >= at.redeem + 1} {...sealAt(left + 4)} anchor="-translate-y-1/2">
        <Badge variant="destructive" size="chip">
          <TriangleAlert />
          imposto sobre o valor inteiro
        </Badge>
      </Figure.Pin>
    </>
  );
}

/** O cofre da previdência, que esvazia a parte convertida. */
function Vault({
  t,
  at,
  width,
  base,
  opacity,
}: {
  t: number;
  at: number;
  width: number;
  base: number;
  opacity: number;
}) {
  const example = pensionExample();
  const balance = example.balance - PENSION.converted * glide(t, at, 0.8);
  const top = 76;
  const fill = (balance / example.balance) * (base - top - 12) * opacity;
  return (
    <>
      <Figure.SvgText kind="label" textAnchor="middle" x={width / 2} y={top - 30}>
        Previdência hoje
      </Figure.SvgText>
      <Bounce x={width / 2} y={top - 9} className="text-xl" scale={kick(t, at + 0.8)} opacity={opacity}>
        {displayMoneyWhole(Math.round(balance / 100) * 100)}
      </Bounce>
      <rect
        x={12}
        y={top}
        width={width - 24}
        height={base - top}
        rx={14}
        className="fill-card stroke-faint-foreground stroke-[2.5px]"
      />
      <Block x={17} y={base - 6 - fill} width={width - 34} height={fill} radius={9} className="fill-chart-3/70" />
      {Array.from({ length: Math.max(0, Math.ceil((fill - 12) / 12)) }, (_, i) => (
        <Rule key={i} from={17} to={width - 17} y={base - 18 - i * 12} className="stroke-chart-3 stroke-[1.5px]" />
      ))}
    </>
  );
}
