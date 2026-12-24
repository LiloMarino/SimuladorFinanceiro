import { cn } from "@/shared/lib/utils";
import { displayMoney, displayMoneyWhole, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { PriceGrid, PriceLevel, SceneDot, ScenePath, ScenePill } from "../figure/scene-chart";
import { clamp, glide, lerp, overshoot, settle, priceScale, type PriceScale } from "../figure/scene-math";
import { SvgText } from "../figure/svg-text";
import {
  PAIR_PRICES,
  pairOutcome,
  pairResult,
  pairVerdict,
  TARGET_ENDINGS,
  TARGET_EXAMPLE,
  TARGET_HISTORY,
  TARGET_TIMELINE,
  type TargetEnding,
} from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { size: SIZE, average: AVERAGE, today: TODAY, target, protection } = TARGET_EXAMPLE;
const { target: TARGET, protection: PROTECTION } = PAIR_PRICES;
const NOW = TARGET_HISTORY.length - 1;
/** A posição da venda no gráfico: o caminho de hoje até ela ocupa os pregões entre `NOW` e este. */
const SALE = NOW + TARGET_ENDINGS[0].to.length;
const TICKS = [17, 18, 19, 20, 21, 22, 23, 24, 25];
const GAIN = pairResult(TARGET);
const LOSS = Math.abs(pairResult(PROTECTION));
const [FALL_GOES_ON, FALL_TURNS, RISE_TURNS, RISE_GOES_ON] = [
  pairOutcome(TARGET_ENDINGS[0]),
  pairOutcome(TARGET_ENDINGS[1]),
  pairOutcome(TARGET_ENDINGS[2]),
  pairOutcome(TARGET_ENDINGS[3]),
];

/** Os instantes da cena, em segundos; `end` é o começo de cada um dos quatro finais. */
const AT = {
  history: 0.4,
  today: 2.6,
  target: 4,
  protect: 7,
  arm: 11.4,
  win: 13.4,
  lose: 15.6,
  grid: 19.6,
  end: { fallGoesOn: 20.6, fallTurns: 27.4, riseTurns: 34.6, riseGoesOn: 41.4 },
  sum: 48.4,
} as const;

/** Dentro de cada final: anda até a venda, vende, segue sem o jogador e compara. */
const STEP = { to: 1.6, sold: 1.7, after: 2.3, afterFor: 1.7, compare: 4.2 } as const;

const ROW_NAMES: Record<TargetEnding["key"], string> = {
  fallGoesOn: `caiu a ${displayMoneyWhole(PROTECTION)} e seguiu caindo`,
  fallTurns: `caiu a ${displayMoneyWhole(PROTECTION)} e voltou`,
  riseTurns: `subiu a ${displayMoneyWhole(TARGET)} e voltou`,
  riseGoesOn: `subiu a ${displayMoneyWhole(TARGET)} e seguiu subindo`,
};

/** Desvio vertical do preço final à direita, para os que ficariam sobre uma das linhas do par. */
const LAST_PRICE_OFFSET: Partial<Record<TargetEnding["key"], number>> = { fallTurns: 0, riseTurns: 9 };

const percent = (value: number) => displayPercent(value, 0);
const PROTECTION_SELLS = `A proteção vende a ${displayMoney(PROTECTION)}.`;
const TARGET_SELLS = `O alvo vende a ${displayMoney(TARGET)}.`;

const LINES: NarrationLines = [
  [0, `Você tem ${SIZE} ações compradas, em média, a ${displayMoney(AVERAGE)}.`],
  [AT.target, `**Alvo**, ${percent(target)} acima do preço médio: vende a ${displayMoney(TARGET)}.`],
  [AT.protect, `**Proteção**, ${percent(protection)} abaixo: vende se cair a ${displayMoney(PROTECTION)}.`],
  [AT.arm, "As duas ficam armadas em par. Quando uma executa, a outra é cancelada."],
  [
    AT.win,
    `O resultado já está combinado: ou ganha ${displayMoneyWhole(GAIN)}, ou perde perto de ${displayMoneyWhole(LOSS)}.`,
  ],
  [AT.end.fallGoesOn, PROTECTION_SELLS],
  [
    AT.end.fallGoesOn + STEP.after,
    `A ação segue até ${displayMoney(FALL_GOES_ON.last)}: perdeu ${displayMoneyWhole(LOSS)}, e sem o par seriam ${displayMoneyWhole(Math.abs(FALL_GOES_ON.without))}.`,
  ],
  [AT.end.fallTurns, PROTECTION_SELLS],
  [
    AT.end.fallTurns + STEP.after,
    `Só que a ação volta a ${displayMoney(FALL_TURNS.last)}: a perda ficou, e o ganho não veio.`,
  ],
  [AT.end.riseTurns, TARGET_SELLS],
  [
    AT.end.riseTurns + STEP.after,
    `A ação volta a ${displayMoney(RISE_TURNS.last)}: os ${displayMoneyWhole(GAIN)} já estavam garantidos.`,
  ],
  [AT.end.riseGoesOn, TARGET_SELLS],
  [
    AT.end.riseGoesOn + STEP.after,
    `Só que a ação segue até ${displayMoney(RISE_GOES_ON.last)}: deixou de ganhar mais ${displayMoneyWhole(RISE_GOES_ON.without - GAIN)}.`,
  ],
  [AT.sum, "O par evita a perda grande. Em troca, você deixa de ganhar na alta grande."],
];

/** O alvo e a proteção sobre o preço médio, e o que o par faz em quatro finais, num gráfico e num placar. */
export default function TargetAndStopIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = TARGET_TIMELINE[beat] ?? TARGET_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);

  return (
    <Narrated
      t={t}
      lines={LINES}
      label="Gráfico de preço com o preço médio, o alvo e a proteção, e o placar dos quatro finais possíveis"
    >
      {(size) => <Chart t={t} {...size} />}
    </Narrated>
  );
}

/** O andamento de um final no instante `t`. */
function endingAt(t: number, key: TargetEnding["key"]) {
  const at = AT.end[key];
  return {
    on: t >= at,
    to: clamp((t - at) / STEP.to) * 5,
    soldAt: at + STEP.sold,
    sold: t >= at + STEP.sold,
    after: clamp((t - at - STEP.after) / STEP.afterFor) * 5,
    compareAt: at + STEP.compare,
  };
}

function Chart({ t, width, height }: { t: number; width: number; height: number }) {
  // O gráfico encolhe para abrir espaço ao placar e aos pregões depois de hoje
  const shrink = glide(t, AT.grid, 0.8);
  const boardH = Math.min(188, height * 0.4);
  const scale = priceScale({
    x: 44,
    y: 6,
    w: lerp(width - 46, width - 106, shrink),
    h: lerp(height - 12, height - 12 - boardH - 10, shrink),
    top: lerp(23.4, 25.6, shrink),
    bottom: lerp(17.9, 16.4, shrink),
    n: lerp(13, 19, shrink),
  });
  const { box } = scale;
  const right = box.x + box.w;
  const finale = t >= AT.sum;
  const current = finale ? undefined : TARGET_ENDINGS.filter(({ key }) => t >= AT.end[key]).at(-1);
  const ticks = TICKS.filter(
    (tick) =>
      scale.y(tick) > 0 &&
      scale.y(tick) < box.y + box.h &&
      (shrink < 0.5 || tick % 2 !== 0 || tick === TARGET || tick === AVERAGE),
  );

  return (
    <>
      <PriceGrid scale={scale} ticks={ticks} />
      <PriceLevel scale={scale} price={AVERAGE} className="stroke-foreground" width={1.5} dash="2 4" />
      <PriceLevel scale={scale} price={TARGET} opacity={settle(t, AT.target)} className="stroke-success" />
      <PriceLevel scale={scale} price={PROTECTION} opacity={settle(t, AT.protect)} className="stroke-destructive" />
      <Opening t={t} scale={scale} />

      {shrink > 0 && (
        <>
          <g opacity={shrink}>
            <ScenePath scale={scale} values={TARGET_HISTORY} progress={NOW} />
            <SvgText kind="strong" halo x={box.x + 4} y={scale.y(TARGET) - 6} className="fill-success text-[12.5px]">
              alvo
            </SvgText>
            <SvgText
              kind="strong"
              halo
              x={box.x + 4}
              y={scale.y(PROTECTION) + 16}
              className="fill-destructive text-[12.5px]"
            >
              proteção
            </SvgText>

            {/* Os quatro caminhos, com o que a ação faz depois de cada venda */}
            {TARGET_ENDINGS.map((ending) => {
              const run = endingAt(t, ending.key);
              if (!run.on) return null;
              const active = ending === current || finale;
              const { sale, last } = pairOutcome(ending);
              const atTarget = ending.exit === "target";

              return (
                <g key={ending.key}>
                  <g opacity={active ? 1 : 0.22}>
                    <ScenePath scale={scale} values={[TODAY, ...ending.to]} from={NOW} progress={run.to} />
                    {run.sold && (
                      <>
                        <ScenePath
                          scale={scale}
                          values={[sale, ...ending.after]}
                          from={SALE}
                          progress={run.after}
                          className="stroke-faint-foreground"
                          dash="5 4"
                        />
                        <SceneDot
                          x={scale.x(SALE)}
                          y={scale.y(sale)}
                          scale={overshoot(t, run.soldAt)}
                          r={6.5}
                          className={atTarget ? "fill-success" : "fill-destructive"}
                        />
                      </>
                    )}
                    {run.after >= 5 && (
                      <SvgText kind="value" x={right + 2} y={scale.y(last) + (LAST_PRICE_OFFSET[ending.key] ?? 4)}>
                        {displayMoney(last)}
                      </SvgText>
                    )}
                  </g>
                  {ending === current && run.sold && (
                    <ScenePill
                      x={scale.x(SALE) - 12}
                      y={scale.y(sale) + (atTarget ? -18 : 20)}
                      tone={atTarget ? "good" : "bad"}
                      anchor="end"
                      scale={overshoot(t, run.soldAt)}
                    >
                      {`vendeu a ${displayMoney(sale)}`}
                    </ScenePill>
                  )}
                </g>
              );
            })}
          </g>
          <g opacity={shrink}>
            <Scoreboard t={t} width={width} y={height - boardH} height={boardH} current={current?.key} />
          </g>
        </>
      )}
    </>
  );
}

/** O começo: o preço até hoje, as duas saídas medidas sobre o preço médio e o par armado. */
function Opening({ t, scale }: { t: number; scale: PriceScale }) {
  const opacity = 1 - settle(t, AT.grid, 0.5);
  if (opacity <= 0) return null;
  const { box } = scale;
  const right = box.x + box.w;
  const arrowX = box.x + box.w * 0.62;
  const bracketX = right - 8;
  const armed = overshoot(t, AT.arm);
  const arrows = [
    {
      at: AT.target,
      to: TARGET,
      label: `+${percent(target)}`,
      labelAt: 21.1,
      color: ["stroke-success", "fill-success"],
    },
    {
      at: AT.protect,
      to: PROTECTION,
      label: `−${percent(protection)}`,
      labelAt: 19.5,
      color: ["stroke-destructive", "fill-destructive"],
    },
  ] as const;

  return (
    <g opacity={opacity}>
      <ScenePath scale={scale} values={TARGET_HISTORY} progress={clamp((t - AT.history) / 2) * NOW} />
      <SceneDot x={scale.x(NOW)} y={scale.y(TODAY)} scale={overshoot(t, AT.today)} r={5} className="fill-foreground" />
      <SvgText
        kind="strong"
        halo
        x={scale.x(NOW) + 10}
        y={scale.y(TODAY) - 8}
        opacity={settle(t, AT.today)}
        className="text-[12.5px]"
      >
        {`hoje ${displayMoney(TODAY)}`}
      </SvgText>
      <SvgText kind="strong" halo x={box.x + 4} y={scale.y(AVERAGE) + 16} className="text-[12.5px]">
        {`preço médio ${displayMoney(AVERAGE)}`}
      </SvgText>

      {arrows.map(({ at, to, label, labelAt, color: [stroke, fill] }) =>
        t < at ? null : (
          <g key={label}>
            <line
              x1={arrowX}
              x2={arrowX}
              y1={scale.y(AVERAGE)}
              y2={lerp(scale.y(AVERAGE), scale.y(to), glide(t, at, 0.7))}
              strokeWidth={2.5}
              className={stroke}
            />
            <SvgText
              kind="strong"
              halo
              x={arrowX + 9}
              y={scale.y(labelAt) + 5}
              opacity={settle(t, at + 0.4)}
              className={cn("text-sm", fill)}
            >
              {label}
            </SvgText>
          </g>
        ),
      )}
      <SvgText
        kind="strong"
        halo
        x={box.x + 4}
        y={scale.y(TARGET) - 8}
        opacity={settle(t, AT.target + 0.5)}
        className="fill-success text-[13.5px]"
      >
        {`alvo: vende a ${displayMoney(TARGET)}`}
      </SvgText>
      <SvgText
        kind="strong"
        halo
        x={box.x + 4}
        y={scale.y(PROTECTION) + 19}
        opacity={settle(t, AT.protect + 0.5)}
        className="fill-destructive text-[13.5px]"
      >
        {`proteção: vende a ${displayMoney(PROTECTION)}`}
      </SvgText>

      {armed > 0 && (
        <>
          <path
            d={`M${bracketX - 14},${scale.y(TARGET)}H${bracketX}V${scale.y(PROTECTION)}H${bracketX - 14}`}
            fill="none"
            strokeWidth={2}
            opacity={settle(t, AT.arm)}
            className="stroke-primary"
          />
          <ScenePill x={bracketX - 8} y={scale.y(21.55)} tone="info" anchor="end" scale={armed}>
            OCO: uma cancela a outra
          </ScenePill>
        </>
      )}
      <ScenePill
        x={bracketX - 20}
        y={scale.y(TARGET) - 20}
        tone="good"
        anchor="end"
        size={15}
        scale={overshoot(t, AT.win + 0.8)}
      >
        {`+${displayMoneyWhole(GAIN)}`}
      </ScenePill>
      <ScenePill
        x={bracketX - 20}
        y={scale.y(PROTECTION) + 21}
        tone="bad"
        anchor="end"
        size={15}
        scale={overshoot(t, AT.lose)}
      >
        {`perto de −${displayMoneyWhole(LOSS)}`}
      </ScenePill>
    </g>
  );
}

/** Uma linha por final: o que a ação fez, o resultado com o par e o que o par fez pelo jogador. */
function Scoreboard({
  t,
  width,
  y,
  height,
  current,
}: {
  t: number;
  width: number;
  y: number;
  height: number;
  current: TargetEnding["key"] | undefined;
}) {
  const rowH = height / 5;
  const columns = [width * 0.41, width * 0.62] as const;

  return (
    <>
      <rect y={y} width={width} height={height} rx={10} className="fill-card stroke-border" />
      {["o que a ação fez", "com o par, você", "por causa dele"].map((title, i) => (
        <SvgText key={title} kind="label" x={[12, ...columns][i]} y={y + rowH * 0.65} className="text-[12.5px]">
          {title}
        </SvgText>
      ))}
      {TARGET_ENDINGS.map((ending, i) => {
        const run = endingAt(t, ending.key);
        const outcome = pairOutcome(ending);
        const { withPair, without } = outcome;
        const top = y + rowH * (i + 1);
        const baseline = top + rowH * 0.65;

        return (
          <g key={ending.key}>
            {ending.key === current && (
              <rect x={5} y={top + 2} width={width - 10} height={rowH - 4} rx={7} className="fill-info-soft" />
            )}
            <line x1={10} x2={width - 10} y1={top} y2={top} className="stroke-border" />
            <SvgText
              kind="label"
              x={12}
              y={baseline}
              opacity={run.on ? 1 : 0.45}
              className="fill-foreground text-[13px]"
            >
              {ROW_NAMES[ending.key]}
            </SvgText>
            <SvgText
              kind="strong"
              x={columns[0]}
              y={baseline}
              opacity={settle(t, run.soldAt)}
              className={cn("text-[13.5px]", withPair > 0 ? "fill-success" : "fill-destructive")}
            >
              {`${withPair > 0 ? "ganhou" : "perdeu"} ${displayMoneyWhole(Math.abs(withPair))}`}
            </SvgText>
            <ScenePill
              x={columns[1] - 9}
              y={top + rowH / 2}
              tone={withPair > without ? "good" : "bad"}
              anchor="start"
              scale={overshoot(t, run.compareAt)}
            >
              {pairVerdict(outcome)}
            </ScenePill>
          </g>
        );
      })}
    </>
  );
}
