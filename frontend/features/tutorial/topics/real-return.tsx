import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole, displayNumber } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { linear, settle } from "../figure/scene-math";
import { SvgText } from "../figure/svg-text";
import { moneyAfter, priceAfter, REAL, REAL_TIMELINE, realReturn, unitsAfter } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

/** Quando os 10 anos começam a correr: no preço sozinho e em cada uma das três colunas. */
const AT = { price: 5.6, idle: 11.6, low: 17.6, high: 24.1, real: 30.4 } as const;
/** Quantos segundos os 10 anos levam. */
const RUN = 3;

const COLUMNS = [
  { rate: REAL.idle, at: AT.idle, lead: "Dinheiro", name: "parado" },
  { rate: REAL.low, at: AT.low, lead: "Investido a", name: `${REAL.low * 100}% ao ano` },
  { rate: REAL.high, at: AT.high, lead: "Investido a", name: `${REAL.high * 100}% ao ano` },
] as const;

/** Cada vez que o tempo volta a hoje e corre de novo. */
const RUNS = [AT.price, ...COLUMNS.map((column) => column.at)];

const ROW = 10;
const ROWS = Math.ceil(unitsAfter(REAL.high, REAL.years) / ROW);
const UNIT_PRICE = REAL.start / REAL.units;

const LINES: NarrationLines = [
  [0, `Hoje, ${displayMoneyWhole(REAL.start)} compram ${REAL.units} quadradinhos de ${displayMoneyWhole(UNIT_PRICE)}.`],
  [2.6, "Você vai deixar esse dinheiro 10 anos em um de três lugares."],
  [AT.price - 0.6, `Os preços sobem ${REAL.inflation * 100}% ao ano. É a inflação.`],
  [AT.price + RUN + 0.2, `Em 10 anos, a mesma compra custa ${displayMoneyWhole(priceAfter(REAL.years))}.`],
  [AT.idle - 0.6, `Parado, o dinheiro continua ${displayMoneyWhole(REAL.start)}.`],
  [AT.idle + RUN + 0.3, `Ele compra só ${unitsAfter(REAL.idle, REAL.years)} quadradinhos: quase a metade sumiu.`],
  [AT.low - 0.6, "A 5% ao ano, a conta cresce todo ano."],
  [
    AT.low + RUN + 0.3,
    `São ${displayMoneyWhole(moneyAfter(REAL.low, REAL.years))}, e compram só ${unitsAfter(REAL.low, REAL.years)}: rendeu menos que os preços.`,
  ],
  [AT.high - 0.6, "A 8% ao ano, o dinheiro corre na frente dos preços."],
  [
    AT.high + RUN + 0.3,
    `São ${displayMoneyWhole(moneyAfter(REAL.high, REAL.years))}: agora compram ${unitsAfter(REAL.high, REAL.years)}.`,
  ],
  [AT.real - 0.4, "Descontada a inflação, o que sobra por ano é o retorno real."],
  [33.5, "Parado perde muito, abaixo da inflação perde devagar. Só acima dela se compra mais."],
];

const signed = (value: number) => `${value < 0 ? "−" : "+"}${displayNumber(Math.abs(value) * 100, 2)}%`;

/** O ano em que está a corrida que começou em `at`. */
const yearSince = (t: number, at: number) => Math.floor(linear(t, at, RUN) * REAL.years);

type Look = "bought" | "extra" | "missing";

const LOOKS: Record<Look, string> = {
  bought: "fill-primary/70 stroke-transparent",
  extra: "fill-success stroke-transparent",
  missing: "fill-destructive/15 stroke-destructive [stroke-dasharray:2_2]",
};

/** R$ 10.000 em três lugares por 10 anos: o preço da mesma compra sobe e os quadradinhos mostram o quanto se compra. */
export default function RealReturnIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = REAL_TIMELINE[beat] ?? REAL_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);

  return (
    <Narrated
      t={t}
      lines={LINES}
      label={`${displayMoneyWhole(REAL.start)} parados, a ${REAL.low * 100}% e a ${REAL.high * 100}% ao ano por 10 anos, com inflação de ${REAL.inflation * 100}% ao ano: quantos de 100 quadradinhos cada um compra`}
    >
      {(size) => <Places t={t} {...size} />}
    </Narrated>
  );
}

/** O preço no alto e uma coluna para cada lugar do dinheiro. */
function Places({ t, width, height }: { t: number; width: number; height: number }) {
  const gap = 10;
  const column = (width - gap * 2) / 3;
  const top = 108;
  const pitch = Math.max(4, Math.min((column - 6) / ROW, (height - top - 54) / ROWS, 18));
  const bottom = top + ROWS * pitch;
  const run = RUNS.filter((at) => t >= at).at(-1);
  const year = run === undefined ? 0 : yearSince(t, run);
  const price = priceAfter(year);
  // Da primeira coluna em diante, quem ainda não correu fica apagado; enquanto o preço sobe sozinho, todas
  const pricing = t >= AT.price - 0.6 && t < AT.idle - 0.6;
  // O desenho inteiro fica no meio da altura que sobra
  const offset = Math.max(0, (height - (top + ROWS * pitch + 54)) / 2);

  return (
    <g transform={`translate(0,${offset})`}>
      {/* O tempo e o preço da mesma compra */}
      <rect x={0} y={0} width={width} height={46} rx={8} className="fill-muted" />
      <SvgText kind="total" x={column / 2} y={23} textAnchor="middle">
        ano {year}
      </SvgText>
      <SvgText kind="note" x={column / 2} y={39} textAnchor="middle">
        inflação {REAL.inflation * 100}% ao ano
      </SvgText>
      <SvgText kind="label" x={column + gap + column / 2} y={16} textAnchor="middle">
        cada quadradinho
      </SvgText>
      <SvgText kind="big" x={column + gap + column / 2} y={36} textAnchor="middle" className="fill-warning">
        {displayMoneyWhole(price / REAL.units)}
      </SvgText>
      <SvgText kind="label" x={width - column / 2} y={16} textAnchor="middle">
        os 100 custam
      </SvgText>
      <SvgText kind="big" x={width - column / 2} y={36} textAnchor="middle" className="fill-warning">
        {displayMoneyWhole(price)}
      </SvgText>

      {COLUMNS.map((place, index) => {
        const ran = t >= place.at;
        const years = ran ? yearSince(t, place.at) : 0;
        const units = unitsAfter(place.rate, years);
        const center = index * (column + gap) + column / 2;
        const left = center - (pitch * ROW) / 2;
        const waiting = !ran && (pricing || t >= AT.idle - 0.6);
        const done = ran && years === REAL.years;
        return (
          <g key={place.rate} opacity={waiting ? 0.4 : 1}>
            <SvgText kind="note" x={center} y={62} textAnchor="middle">
              {place.lead}
            </SvgText>
            <SvgText kind="strong" x={center} y={76} textAnchor="middle">
              {place.name}
            </SvgText>
            <SvgText kind="big" x={center} y={98} textAnchor="middle">
              {displayMoneyWhole(moneyAfter(place.rate, years))}
            </SvgText>

            {/* Os quadradinhos, de baixo para cima */}
            {Array.from({ length: Math.max(units, REAL.units) }, (_, square) => {
              const look: Look = square >= units ? "missing" : square >= REAL.units ? "extra" : "bought";
              return (
                <rect
                  key={square}
                  x={left + (square % ROW) * pitch + 1}
                  y={bottom - (Math.floor(square / ROW) + 1) * pitch + 1}
                  width={pitch - 2}
                  height={pitch - 2}
                  rx={2}
                  className={LOOKS[look]}
                />
              );
            })}

            <SvgText
              kind="strong"
              x={center}
              y={bottom + 18}
              textAnchor="middle"
              className={cn(done && (units < REAL.units ? "fill-destructive" : "fill-success"))}
            >
              compra {units} de {REAL.units}
            </SvgText>
            <g opacity={settle(t, AT.real)}>
              <SvgText kind="note" x={center} y={bottom + 35} textAnchor="middle">
                retorno real
              </SvgText>
              <SvgText
                kind="value"
                x={center}
                y={bottom + 50}
                textAnchor="middle"
                className={realReturn(place.rate, REAL.inflation) < 0 ? "fill-destructive" : "fill-success"}
              >
                {signed(realReturn(place.rate, REAL.inflation))} ao ano
              </SvgText>
            </g>
          </g>
        );
      })}

      {/* A compra inteira: o topo dos 100 */}
      <path
        d={`M0,${bottom - (REAL.units / ROW) * pitch} H${width}`}
        className="stroke-foreground/50 stroke-1 [stroke-dasharray:4_4]"
      />
    </g>
  );
}
