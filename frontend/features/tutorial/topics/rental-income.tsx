import { RotateCcw, TrendingUp, TriangleAlert } from "lucide-react";
import { useId } from "react";
import { Badge } from "@/shared/components/ui/badge";
import { displayMoneyWhole, displayPercent } from "@/shared/lib/utils/display";
import { DEPTH, TOWER } from "../figure/building-sizes";
import { Bush, ForRentSign, House, Lowrise, Tower, Tree } from "../figure/buildings";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { clamp, glide, kick, lerp, overshoot, sceneMoney, settle } from "../figure/scene-math";
import { Block, Bounce, Coin, Hatch, Plate } from "../figure/shapes";
import { RENTAL, RENTAL_TIMELINE, rentalExample } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

// `col`: fração da rua que o imóvel ocupa; `door`: onde a porta fica, a partir do pé da fachada
const HOUSES = [
  { name: "1 quarto", token: "--chart-1", slice: "fill-chart-1", col: 0.265, width: 99, lights: 3, door: 23 },
  { name: "2 quartos", token: "--chart-2", slice: "fill-chart-2", col: 0.285, width: 103, lights: 18, door: 44 },
  { name: "Casa 3 quartos", token: "--chart-4", slice: "fill-chart-4", col: 0.45, width: 167, lights: 5, door: 65 },
] as const;
const SKYLINE = [58, 86, 64, 104, 78, 120, 70, 92, 112, 66, 84, 98, 60];
const SKYLINE_WIDTHS = [44, 36, 52, 40, 48];

/** A rua dos três imóveis do Locador e o aluguel que eles somam no mês. */
export default function RentalIncomeIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = RENTAL_TIMELINE[beat] ?? RENTAL_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);

  return (
    <Figure.Stage
      title="Os três imóveis do Locador"
      chip={<Figure.DateChip>{t < RENTAL_TIMELINE[1]!.start ? "1º ano" : "2º ano"}</Figure.DateChip>}
    >
      {(size) => <Street t={t} {...size} />}
    </Figure.Stage>
  );
}

function Street({ t, width: W, height: H }: { t: number; width: number; height: number }) {
  const id = useId();
  const example = rentalExample();
  const b = RENTAL_TIMELINE.map((cue) => cue.start);
  // De baixo para cima: a renda do mês, a barra, o selo e a rua, que fica com o resto da altura
  const barY = H - 96;
  const L = 2;
  const PR = W - 2;
  const X = (value: number) => L + (value / 2_200) * (PR - L);
  const PH = barY - 70;
  const ground = PH - 95;
  const floors = ground > 270 ? 5 : 3;
  const zoom = Math.min((ground - 10) / (TOWER.ground + floors * TOWER.floor + 34), W / 428);
  const horizon = ground - DEPTH.y * zoom - 3;

  const igpm = b[1]! + 0.7;
  const vacant = b[2]! + 0.7;
  const revalued = b[3]! + 0.5;
  const rented = b[3]! + 1.9;
  // A luz volta uma janela por vez, e o aluguel só então sai do prédio para a barra
  const lit = rented + 0.1;
  const paid = rented + 0.9;
  const cash = paid + 0.65;

  const raise = glide(t, igpm, 0.9);
  const emptied = glide(t, vacant, 0.6);
  const signed = glide(t, rented + 0.3, 0.7);
  const returned = glide(t, cash, 0.6);
  const revaluing = glide(t, revalued, 0.9);
  const relet = t >= rented + 0.3;

  const rows = HOUSES.map((house, i) => {
    const { rent, value, raised } = example.houses[i]!;
    const before = HOUSES.slice(0, i).reduce((sum, other) => sum + other.col, 0);
    const center = (before + house.col / 2) * W;
    const last = i === HOUSES.length - 1;
    const contract = lerp(rent, raised, raise);
    const inBar = !last ? contract : t < cash ? contract * (1 - emptied) : example.newRent * returned;
    return {
      ...house,
      rent,
      value,
      center,
      left: center - (house.width * zoom) / 2,
      last,
      contract,
      inBar,
    };
  });
  // Na barra, cada imóvel começa onde o anterior termina
  const houses = rows.map((row, i) => ({
    ...row,
    start: rows.slice(0, i).reduce((sum, other) => sum + other.inBar, 0),
  }));
  const total = rows.reduce((sum, row) => sum + row.inBar, 0);
  const third = houses[2]!;
  const salaryTotal = example.salary + total;
  const coinTo = (house: (typeof houses)[number], value: number) => [X(house.start + value / 2), barY + 17] as const;

  return (
    <>
      <svg className="absolute inset-0 size-full overflow-visible">
        <Hatch id={`${id}-gap`} tone="danger" />
        <clipPath id={`${id}-street`}>
          <rect x={1} y={1} width={W - 2} height={PH - 2} rx={9.5} />
        </clipPath>
        {/* Rua */}
        <rect x={0.5} y={0.5} width={W - 1} height={PH - 1} rx={10} className="fill-card stroke-border" />
        <g clipPath={`url(#${id}-street)`}>
          <rect x={0} y={0} width={W} height={horizon} className="fill-info-soft" />
          {SKYLINE.map((tall, i) => {
            const x = SKYLINE.slice(0, i).reduce((sum, _, j) => sum + SKYLINE_WIDTHS[j % 5]! + (j % 3 ? 0 : 6), -8);
            const height = tall * zoom * 0.9;
            return (
              <rect
                key={i}
                x={x}
                y={horizon - height}
                width={SKYLINE_WIDTHS[i % 5]}
                height={height}
                className="fill-info-border/60"
              />
            );
          })}
          <Cloud x={W * 0.13} y={ground * 0.17} scale={1} />
          <Cloud x={W * 0.8} y={ground * 0.13} scale={1.15} />
          <rect x={0} y={horizon} width={W} height={ground + 10 - horizon} className="fill-border" />
          <rect x={0} y={ground + 7} width={W} height={4} className="fill-input" />
        </g>

        <g opacity={settle(t, b[0]!, 0.4)}>
          <Tree x={houses[1]!.left - 13 * zoom} y={ground} r={11 * zoom} />
          <Tree x={third.left - 14 * zoom} y={ground} r={8.5 * zoom} />
        </g>

        {/* Imóveis */}
        {houses.map((house, i) => {
          const appear = settle(t, b[0]! + 0.1 + i * 0.25, 0.5);
          const empty = house.last && t >= vacant && !relet;
          const lights = i === 1 ? floors * 3 : house.lights;
          const on = (j: number) => {
            const first = settle(t, b[0]! + 0.45 + i * 0.25 + (j / lights) * 0.7, 0.2);
            if (!house.last || t < vacant) return first;
            return t < lit ? 1 - settle(t, vacant + j * 0.12, 0.15) : settle(t, lit + (4 - j) * 0.2, 0.22);
          };
          const life = house.last ? clamp(1 - emptied + (t >= lit ? glide(t, lit, 0.9) : 0)) : 1;
          const sign = overshoot(t, vacant + 0.35, 0.5) * (1 - glide(t, lit, 0.3));
          const value = house.last
            ? Math.round(lerp(house.value, RENTAL.houseValueNow, revaluing) / 500) * 500
            : house.value;
          const label = !house.last ? house.contract : relet ? example.newRent : house.contract * (1 - emptied);
          const note = empty
            ? {
                text: "vago",
                at: vacant + 0.4,
                opacity: emptied,
                color: "fill-destructive",
                border: "stroke-destructive",
              }
            : house.last && relet
              ? {
                  text: "alugado de novo",
                  at: rented + 0.6,
                  opacity: signed,
                  color: "fill-primary",
                  border: "stroke-info-border",
                }
              : t >= igpm && t < b[2]!
                ? {
                    text: `contrato +${displayPercent(RENTAL.igpm, 0)}`,
                    at: igpm + 0.3,
                    opacity: raise,
                    color: "fill-success",
                    border: "stroke-success/30",
                  }
                : null;
          return (
            <g key={house.name}>
              <g opacity={appear} transform={`translate(${house.left},${ground + (1 - appear) * 14}) scale(${zoom})`}>
                <polygon
                  points={`2,0 ${house.width - 12},0 ${house.width + 12},${-DEPTH.y - 1} ${house.width - 6},${-DEPTH.y - 1}`}
                  className="fill-foreground"
                  opacity={0.13}
                />
                {i === 0 ? <Lowrise token={house.token} on={on} /> : null}
                {i === 1 ? <Tower token={house.token} on={on} floors={floors} /> : null}
                {house.last ? (
                  <>
                    <House token={house.token} on={on} life={life} />
                    <Bush x={-3} y={1} r={6} />
                    <Bush x={46} y={1} r={5} />
                    <Bush x={165} y={1} r={6} />
                  </>
                ) : null}
              </g>
              {/* A placa fica diante da garagem, em pixels da tela para o texto manter o tamanho */}
              {house.last && sign > 0.01 ? (
                <g transform={`translate(${house.left + 118 * zoom},${ground + 3}) scale(${sign})`}>
                  <ForRentSign />
                </g>
              ) : null}
              {/* Nome, valor, aluguel e situação do contrato */}
              <g opacity={appear}>
                <Figure.SvgText kind="label" textAnchor="middle" x={house.center} y={ground + 29}>
                  {house.name}
                </Figure.SvgText>
                <Bounce
                  x={house.center}
                  y={ground + 45}
                  kind={house.last && revaluing > 0.5 ? "value" : "axis"}
                  className={house.last && revaluing > 0.5 ? "fill-destructive" : ""}
                  scale={house.last ? kick(t, revalued + 0.8) : 1}
                >
                  {`vale ${displayMoneyWhole(value)}`}
                </Bounce>
                <Bounce
                  x={house.center}
                  y={ground + 67}
                  className={empty ? "fill-destructive text-xl" : "text-xl"}
                  scale={house.last ? kick(t, igpm + 0.9, vacant + 0.4, rented + 0.6) : kick(t, igpm + 0.9)}
                >
                  {empty ? "R$ 0" : sceneMoney(label)}
                </Bounce>
                {note ? (
                  <Plate
                    x={house.center}
                    y={ground + 86}
                    className={note.color}
                    stroke={note.border}
                    opacity={note.opacity}
                    scale={kick(t, note.at)}
                  >
                    {note.text}
                  </Plate>
                ) : (
                  <Figure.SvgText textAnchor="middle" x={house.center} y={ground + 85}>
                    por mês
                  </Figure.SvgText>
                )}
              </g>
            </g>
          );
        })}

        {/* Barra do aluguel do mês */}
        <Figure.SvgText kind="label" x={L} y={barY - 12}>
          Aluguel que cai no seu caixa no mês
        </Figure.SvgText>
        <Bounce
          x={PR}
          y={barY - 10}
          anchor="end"
          className="text-xl"
          scale={kick(t, b[0]! + 2.2, igpm + 1, vacant + 0.5, cash + 0.5)}
        >
          {sceneMoney(total)}
        </Bounce>
        <rect x={L} y={barY} width={PR - L} height={34} rx={6} className="fill-card stroke-border" />
        {houses.map((house, i) => (
          <Block
            key={house.name}
            x={X(house.start) + 1}
            y={barY + 3}
            width={(X(house.start + house.inBar) - X(house.start)) * settle(t, b[0]! + 1.5 + i * 0.3, 0.5) - 2}
            height={28}
            radius={3}
            className={house.slice}
          />
        ))}
        {/* O buraco que o imóvel vago deixa */}
        {emptied > 0 && returned < 1 ? (
          <>
            <Block
              x={X(third.start + third.inBar) + 1}
              y={barY + 3}
              width={X(third.start + third.contract * emptied) - X(third.start + third.inBar) - 2}
              height={28}
              radius={3}
              opacity={1 - returned}
              fill={`url(#${id}-gap)`}
            />
            {emptied > 0.9 && returned === 0 ? (
              <Plate
                x={X(third.start + third.contract / 2)}
                y={barY + 21}
                className="fill-destructive"
                stroke="stroke-destructive"
              >
                {`faltam ${sceneMoney(third.contract)}`}
              </Plate>
            ) : null}
          </>
        ) : null}
        {[0, 500, 1_000, 1_500, 2_000].map((value) => (
          <Figure.SvgText key={value} textAnchor={value ? "middle" : "start"} x={X(value)} y={barY + 49}>
            {value ? displayMoneyWhole(value) : "0"}
          </Figure.SvgText>
        ))}

        {/* Salário e renda do mês */}
        <rect x={L} y={barY + 59} width={PR - L} height={34} rx={8} className="fill-subtle stroke-border" />
        <Figure.SvgText kind="label" x={L + 12} y={barY + 81}>
          {`Com o salário de ${displayMoneyWhole(example.salary)}, sua renda no mês:`}
        </Figure.SvgText>
        <Bounce
          x={PR - 12}
          y={barY + 82}
          anchor="end"
          scale={kick(t, b[0]! + 2.4, igpm + 1.2, vacant + 0.7, cash + 0.7)}
        >
          {sceneMoney(salaryTotal)}
        </Bounce>

        {/* O aluguel sai pela porta e cai na fatia do imóvel */}
        {houses.map((house, i) => (
          <Coin
            key={house.name}
            t={t}
            at={b[0]! + 1 + i * 0.3}
            from={[house.left + house.door * zoom, ground - 8]}
            to={coinTo(house, house.rent)}
            className={house.slice}
          >
            {displayMoneyWhole(house.rent)}
          </Coin>
        ))}
        <Coin
          t={t}
          at={paid}
          from={[third.left + third.door * zoom, ground - 8]}
          to={coinTo(third, example.newRent)}
          className={third.slice}
        >
          {displayMoneyWhole(example.newRent)}
        </Coin>
      </svg>

      <Figure.Pin show={t >= b[0]! + 2.6 && t < b[1]!} left={50} top={((PH + 20) / H) * 100}>
        <Badge variant="info" size="chip">
          {`${displayPercent(example.yearlyYield, 0)} ao ano sobre ${displayMoneyWhole(example.totalValue)}: compare com o CDI`}
        </Badge>
      </Figure.Pin>
      <Figure.Pin show={t >= igpm + 1.1 && t < b[2]!} left={50} top={((PH + 20) / H) * 100}>
        <Badge variant="success" size="chip">
          <TrendingUp />
          {`IGP-M de ${displayPercent(RENTAL.igpm, 0)}: +${sceneMoney(example.raisedGain)} por mês`}
        </Badge>
      </Figure.Pin>
      <Figure.Pin show={t >= vacant + 1.1 && t < b[3]!} left={50} top={((PH + 20) / H) * 100}>
        <Badge variant="destructive" size="chip">
          <TriangleAlert />
          {`chance de vagar no mês: ${Math.round(example.badVacancy * 100)} em cada 100`}
        </Badge>
      </Figure.Pin>
      <Figure.Pin show={t >= rented + 0.8} left={50} top={((PH + 20) / H) * 100}>
        <Badge variant="info" size="chip">
          <RotateCcw />
          contrato novo segue o valor de hoje
        </Badge>
      </Figure.Pin>
    </>
  );
}

function Cloud({ x, y, scale }: { x: number; y: number; scale: number }) {
  return (
    <path
      transform={`translate(${x},${y}) scale(${scale})`}
      d="M-24,8 a8,8 0 0 1 3,-15 a13,13 0 0 1 24,-4 a10,10 0 0 1 17,8 a6,6 0 0 1 2,11Z"
      className="fill-card"
    />
  );
}
