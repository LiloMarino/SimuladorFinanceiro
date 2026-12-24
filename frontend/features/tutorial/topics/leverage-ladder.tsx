import { Card } from "@/shared/components/ui/card";
import { cn } from "@/shared/lib/utils";
import { displayMoney, displayPercent, displayQuantity } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { SceneDot } from "../figure/scene-chart";
import { kick, settle, track } from "../figure/scene-math";
import { Block, Bounce, Rule } from "../figure/shapes";
import { SvgText } from "../figure/svg-text";
import { leverageLadder } from "../lib/concept-examples";

/** O instante em que o ponto chega a cada parada, em segundos. */
const ARRIVALS = [1.8, 3.8, 5.8, 9, 11.4] as const;
/** Quanto o ponto leva de uma parada à outra. */
const WALK = 0.9;
const NOTE_AT = 12.4;
const DURATION = 14;
/** O espaço mínimo entre dois rótulos do eixo. */
const LABEL_GAP = 18;
const AXIS = 82;

type LadderProps = Parameters<typeof leverageLadder>[0] & { still: boolean };

/** Quanto a posição alavancada ganha ou perde a cada preço, em reais e em parte do dinheiro do jogador. */
export function LeverageLadder({ still, ...operation }: LadderProps) {
  return (
    <Card className="relative h-100">
      <Figure.Frame still={still}>
        <Scene {...operation} />
      </Figure.Frame>
    </Card>
  );
}

const signed = (value: number, text: (abs: number) => string) => {
  const sign = value > 0 ? "+" : value < 0 ? "−" : "";
  return `${sign}${text(Math.abs(value))}`;
};
const money = (value: number) => signed(value, displayMoney);
const percent = (value: number) => signed(value, (abs) => displayPercent(abs, 0));

function Scene({ side, price, size }: Parameters<typeof leverageLadder>[0]) {
  const t = useSceneClock(0, DURATION);
  const { own, stops } = leverageLadder({ side, price, size });
  const short = side === "short";
  const [favor, against, call] = stops;
  const share = (ratio: number) => displayPercent(Math.abs(ratio), 0);

  const lines: NarrationLines = [
    [0, `${displayQuantity(String(size))} ações a ${displayMoney(price)}, e **${displayMoney(own)}** são seus.`],
    [
      ARRIVALS[0],
      `A ação ${short ? "cai" : "sobe"} ${share(favor.move)}: a sua parte ganha **${share(favor.ofOwn)}**.`,
    ],
    [
      ARRIVALS[1],
      `A ação ${short ? "sobe" : "cai"} ${share(against.move)}: a sua parte perde **${share(against.ofOwn)}**.`,
    ],
    [ARRIVALS[2], "Aqui vem a **chamada**: sem agir, o sistema fecha na próxima abertura."],
    [ARRIVALS[3], "Se a abertura já vier aqui, a sua parte **acabou**."],
    [ARRIVALS[4], short ? "E pode **continuar subindo**." : "O preço não cai mais que isso."],
  ];

  return (
    <Narrated
      t={t}
      lines={lines}
      label={`Quanto você ganha ou perde ${short ? "na venda a descoberto" : "na compra com margem"}: ${stops
        .map((stop) => `a ${displayMoney(stop.price)}, ${money(stop.result)}, ${percent(stop.ofOwn)} da sua parte`)
        .join("; ")}. Sem contar ${short ? "o aluguel" : "juros"}.`}
    >
      {({ width, height }) => {
        const low = short ? stops[0].price : 0;
        const high = short ? stops.at(-1)!.price : stops[0].price;
        // No descoberto, sobra um trecho acima da última parada para a seta do eixo que continua
        const top = short ? 30 : 10;
        const bottom = height - 10;
        const y = (value: number) => bottom - ((value - low) / (high - low)) * (bottom - top);

        const path: (readonly [number, number])[] = [[0, price]];
        stops.forEach((stop, index) => {
          path.push([ARRIVALS[index]! - WALK, path.at(-1)![1]], [ARRIVALS[index]!, stop.price]);
        });
        const now = track(t, path);
        const result = (short ? price - now : now - price) * size;

        // Os rótulos sobem o quanto for preciso para um não encostar no outro
        const labels = new Map<number, number>();
        [price, ...stops.map((stop) => stop.price)]
          .sort((a, b) => a - b)
          .reduce((below, value) => {
            const at = Math.min(y(value), below - LABEL_GAP);
            labels.set(value, at);
            return at;
          }, Infinity);

        const panel = Math.max(AXIS + 190, width * 0.52);
        const center = (panel + width) / 2;
        const middle = height / 2;
        const tone = result > 0 ? "fill-success" : result < 0 ? "fill-destructive" : "fill-foreground";

        return (
          <>
            {/* Eixo de preço */}
            <line x1={AXIS} x2={AXIS} y1={short ? 4 : top} y2={bottom} className="stroke-muted-foreground stroke-2" />
            {short ? (
              <path
                d={`M${AXIS - 6},12 L${AXIS},2 L${AXIS + 6},12`}
                fill="none"
                className="stroke-muted-foreground stroke-2"
              />
            ) : (
              <Block x={AXIS - 8} y={bottom} width={16} height={4} radius={2} className="fill-muted-foreground" />
            )}
            <Rule
              from={AXIS + 52}
              to={panel - 16}
              y={y(price)}
              className="stroke-muted-foreground stroke-[1.5] [stroke-dasharray:3_4]"
            />
            <SvgText kind="value" textAnchor="end" x={AXIS - 12} y={labels.get(price)! + 4}>
              {displayMoney(price)}
            </SvgText>
            <SvgText kind="note" x={AXIS + 18} y={labels.get(price)! + 4}>
              hoje
            </SvgText>

            {/* Paradas */}
            {stops.map((stop, index) => {
              const at = ARRIVALS[index]!;
              const labelY = labels.get(stop.price)!;
              const isCall = stop === call;
              return (
                <g key={stop.price} opacity={settle(t, at, 0.3)}>
                  <path
                    d={`M${AXIS - 5},${y(stop.price)} H${AXIS + 5} L${AXIS + 11},${labelY}`}
                    fill="none"
                    className={isCall ? "stroke-destructive stroke-2" : "stroke-muted-foreground stroke-[1.5]"}
                  />
                  <SvgText
                    kind="value"
                    textAnchor="end"
                    x={AXIS - 12}
                    y={labelY + 4}
                    className={isCall ? "fill-destructive" : undefined}
                  >
                    {displayMoney(stop.price)}
                  </SvgText>
                  <SvgText
                    kind="value"
                    x={AXIS + 18}
                    y={labelY + 4}
                    className={stop.result > 0 ? "fill-success" : "fill-destructive"}
                  >
                    {`${percent(stop.ofOwn)}${isCall ? " · chamada" : ""}`}
                  </SvgText>
                </g>
              );
            })}
            <SceneDot x={AXIS} y={y(now)} className={tone} />

            {/* A conta */}
            <Block
              x={panel}
              y={middle - 84}
              width={width - panel}
              height={168}
              radius={12}
              className="fill-muted/40 stroke-border"
            />
            <SvgText kind="label" textAnchor="middle" x={center} y={middle - 56} className="text-[13px]">
              {`A ação a ${displayMoney(now)}`}
            </SvgText>
            <Bounce x={center} y={middle - 18} kind="total" scale={kick(t, ...ARRIVALS)} className={tone}>
              {money(result)}
            </Bounce>
            <Bounce
              x={center}
              y={middle + 36}
              scale={kick(t, ...ARRIVALS)}
              className={cn("text-[36px] font-bold", tone)}
            >
              {percent(result / own)}
            </Bounce>
            <SvgText kind="note" textAnchor="middle" x={center} y={middle + 62} className="text-[13px]">
              da sua parte
            </SvgText>
            <SvgText kind="note" textAnchor="middle" x={center} y={middle + 108} opacity={settle(t, NOTE_AT)}>
              {`sem contar ${short ? "o aluguel" : "juros"}`}
            </SvgText>
          </>
        );
      }}
    </Narrated>
  );
}
