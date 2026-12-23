import { displayMoneyWhole, displayNumber } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { clamp, glide, kick, lerp, settle } from "../figure/scene-math";
import { Block, Bounce, Plate, Rule, SvgColumn } from "../figure/shapes";
import { PORTFOLIO_TURNOVER, PORTFOLIO_TURNOVER_TIMELINE, portfolioTurnoverExample } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const TITLES = [
  "O giro soma tudo o que você negociou",
  "Três voltas: comprar, vender e recomprar",
  "O mesmo investimento, parado e girado",
  "Isso é muito?",
] as const;

// Os segundos em que as três voltas se completam
const LAPS = { from: 0.7, to: 3.6 };

const percent = (fraction: number) => `${displayNumber(fraction * 100, 0)}%`;
const thousands = (value: number) => `${displayNumber(value / 1_000, 0)} mil`;

/** As voltas do giro em anéis, o IR que a venda cobra, o parado contra o girado e a régua dos estilos. */
export default function PortfolioTurnoverIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = PORTFOLIO_TURNOVER_TIMELINE[beat] ?? PORTFOLIO_TURNOVER_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);

  return (
    <Figure.Stage title={TITLES[now.step]!} chip={null}>
      {(size) => <Turns t={t} step={now.step} {...size} />}
    </Figure.Stage>
  );
}

function Turns({ t, step, width: W, height: H }: { t: number; step: number; width: number; height: number }) {
  const example = portfolioTurnoverExample();
  const { equity, traded } = PORTFOLIO_TURNOVER;
  const third = W / 3;
  const radius = clamp(H * 0.155, 58, third / 2 - 18);
  const center = radius + 8;
  const top = 2 * radius + 34;
  const room = H - top;
  const laps = lerp(0, example.turnover, glide(t, LAPS.from, LAPS.to - LAPS.from));
  const rings = 1 - glide(t, 11, 0.4) + glide(t, 17, 0.4);
  const inTrades = step === 1 || step === 2;

  return (
    <svg className="absolute inset-0 size-full overflow-visible">
      {rings > 0 ? (
        <g opacity={clamp(rings)}>
          <Rings t={t} width={W} radius={radius} center={center} laps={laps} inTrades={inTrades} />
        </g>
      ) : null}
      {step === 0 ? (
        <Sum
          t={t}
          width={W}
          y={top + Math.max(0, (room - 70) / 2)}
          negotiated={(traded * laps) / example.turnover}
          laps={laps}
          equity={equity}
        />
      ) : null}
      {step <= 1 ? <Sale t={t} width={W} y={top + 26 + Math.max(0, (room - 138) / 2)} /> : null}
      {step === 2 ? <Comparison t={t} width={W} height={H} /> : null}
      {step === 3 ? <Ruler t={t} width={W} y={top + Math.max(30, room * 0.36)} /> : null}
    </svg>
  );
}

/** Uma volta por anel; no segundo passo cada um vira uma ordem da primeira troca. */
function Rings({
  t,
  width: W,
  radius,
  center,
  laps,
  inTrades,
}: {
  t: number;
  width: number;
  radius: number;
  center: number;
  laps: number;
  inTrades: boolean;
}) {
  const example = portfolioTurnoverExample();
  const { equity } = PORTFOLIO_TURNOVER;
  const trades = [
    { name: "compra", value: `R$ ${thousands(equity)}`, note: "sem IR" },
    { name: "venda", value: `R$ ${thousands(example.sale)}`, note: `IR ${displayMoneyWhole(example.tax)}` },
    { name: "recompra", value: displayMoneyWhole(example.churned[1]), note: "sem IR" },
  ];
  const length = 2 * Math.PI * radius;

  return (
    <>
      {trades.map((trade, i) => {
        const x = (W / 3) * (i + 0.5);
        const fill = clamp(laps - i);
        const sale = inTrades && i === 1 && t >= 6.4;
        const at = LAPS.from + ((LAPS.to - LAPS.from) * (i + 1)) / example.turnover;
        return (
          <g key={trade.name}>
            <circle cx={x} cy={center} r={radius} className="fill-none stroke-secondary stroke-[12px]" />
            {fill > 0 ? (
              <circle
                cx={x}
                cy={center}
                r={radius}
                transform={`rotate(-90 ${x} ${center})`}
                strokeDasharray={`${length * fill} ${length}`}
                className={
                  sale ? "fill-none stroke-destructive stroke-[12px]" : "fill-none stroke-primary stroke-[12px]"
                }
              />
            ) : null}
            <Figure.SvgText kind="note" textAnchor="middle" x={x} y={center - 6}>
              {inTrades ? trade.name : `${i + 1}ª volta`}
            </Figure.SvgText>
            <Bounce
              kind="big"
              x={x}
              y={center + 15}
              scale={kick(t, inTrades ? 5.3 + i * 0.6 : at)}
              className={!inTrades && fill >= 0.999 ? "fill-primary" : ""}
            >
              {inTrades ? trade.value : `R$ ${thousands(Math.round(fill * 100) * 1_000)}`}
            </Bounce>
            {!inTrades && i < 2 ? (
              <Figure.SvgText kind="big" textAnchor="middle" x={(W / 3) * (i + 1)} y={center + 6}>
                +
              </Figure.SvgText>
            ) : null}
            {inTrades ? (
              <Plate
                x={x}
                y={2 * radius + 40}
                tone={i === 1 ? "danger" : "card"}
                opacity={settle(t, 5.8 + i * 0.6, 0.4)}
                scale={kick(t, 5.8 + i * 0.6)}
              >
                {trade.note}
              </Plate>
            ) : null}
          </g>
        );
      })}
    </>
  );
}

/** A conta do giro: negociado dividido pelo patrimônio médio. */
function Sum({
  t,
  width: W,
  y,
  negotiated,
  laps,
  equity,
}: {
  t: number;
  width: number;
  y: number;
  negotiated: number;
  laps: number;
  equity: number;
}) {
  const cells = [
    { x: 14, label: "negociado", value: displayMoneyWhole(negotiated), scale: kick(t, LAPS.to) },
    { x: W * 0.38, label: "patrimônio médio", value: displayMoneyWhole(equity), scale: 1 },
  ];

  return (
    <g>
      <Block x={0} y={y} width={W} height={66} radius={8} className="fill-card stroke-border" />
      {cells.map((cell) => (
        <g key={cell.label}>
          <Figure.SvgText kind="note" x={cell.x} y={y + 24}>
            {cell.label}
          </Figure.SvgText>
          <Bounce kind="big" anchor="start" x={cell.x} y={y + 50} scale={cell.scale}>
            {cell.value}
          </Bounce>
        </g>
      ))}
      <Figure.SvgText kind="big" textAnchor="middle" x={W * 0.33} y={y + 45}>
        ÷
      </Figure.SvgText>
      <Figure.SvgText kind="big" textAnchor="middle" x={W * 0.67} y={y + 45}>
        =
      </Figure.SvgText>
      <Figure.SvgText kind="note" x={W * 0.73} y={y + 24}>
        giro
      </Figure.SvgText>
      <Bounce kind="total" anchor="start" x={W * 0.73} y={y + 50} scale={kick(t, LAPS.to)} className="fill-primary">
        {displayNumber(laps, 2)}
      </Bounce>
    </g>
  );
}

/** Só a venda com lucro cobra. */
function Sale({ t, width: W, y }: { t: number; width: number; y: number }) {
  const example = portfolioTurnoverExample();
  const { equity, taxRate, exemption } = PORTFOLIO_TURNOVER;
  const opacity = settle(t, 7.4, 0.4) * (1 - settle(t, 11, 0.3));
  if (opacity <= 0) return null;

  return (
    <g opacity={opacity}>
      <Block x={0} y={y} width={W} height={108} radius={8} className="fill-card stroke-border" />
      <Figure.SvgText kind="note" x={14} y={y + 26}>
        {`a venda: comprou por R$ ${thousands(equity)}, vendeu por R$ ${thousands(example.sale)}`}
      </Figure.SvgText>
      <Figure.SvgText kind="title" x={14} y={y + 54}>
        {`lucro de ${displayMoneyWhole(example.profit)}`}
      </Figure.SvgText>
      <Bounce kind="big" anchor="end" x={W - 14} y={y + 54} scale={kick(t, 7.9)} className="fill-destructive">
        {`IR de ${percent(taxRate)}: ${displayMoneyWhole(example.tax)}`}
      </Bounce>
      <Rule from={14} to={W - 14} y={y + 68} />
      <Figure.SvgText kind="note" x={14} y={y + 87}>
        {`Vendas de ações de até R$ ${thousands(exemption)} no mês`}
      </Figure.SvgText>
      <Figure.SvgText kind="note" x={14} y={y + 102}>
        ficam isentas; acima disso, o lucro paga.
      </Figure.SvgText>
    </g>
  );
}

/** O parado e o girado em colunas que partem do zero. */
function Comparison({ t, width: W, height: H }: { t: number; width: number; height: number }) {
  const example = portfolioTurnoverExample();
  const { rise } = PORTFOLIO_TURNOVER;
  const left = 52;
  const base = H - 76;
  const Y = (value: number) => base - (value / 130_000) * (base - 34);
  const slot = (W - left) / 3;
  const bar = Math.min(52, slot * 0.34);
  const labels = ["começo", `ação +${percent(rise)}`, `ação +${percent(rise)} de novo`];
  const sold = settle(t, 15.4, 0.4);

  return (
    <g opacity={settle(t, 11.3, 0.4)}>
      <rect x={0} y={3} width={10} height={10} rx={2} className="fill-info-border" />
      <Figure.SvgText kind="title" x={16} y={12}>
        parado
      </Figure.SvgText>
      <rect x={80} y={3} width={10} height={10} rx={2} className="fill-primary" />
      <Figure.SvgText kind="title" x={96} y={12}>
        girado
      </Figure.SvgText>
      {[0, 50_000, 100_000].map((value) => (
        <g key={value}>
          <Rule from={left - 4} to={W} y={Y(value)} />
          <Figure.SvgText textAnchor="end" x={left - 8} y={Y(value) + 4}>
            {value ? thousands(value) : "0"}
          </Figure.SvgText>
        </g>
      ))}
      {labels.map((label, i) => {
        const at = 11.6 + i * 1.1;
        const grown = glide(t, at, 0.6);
        const x = left + slot * (i + 0.5);
        if (grown <= 0) return null;
        const bars = [
          { value: example.idle[i]!, x: x - bar - 2, nudge: -6, fill: "fill-info-border", text: "" },
          { value: example.churned[i]!, x: x + 2, nudge: 6, fill: "fill-primary", text: "fill-primary" },
        ];
        return (
          <g key={label}>
            {bars.map((item) => (
              <g key={item.fill}>
                <SvgColumn x={item.x} width={bar} from={base} to={Y(item.value * grown)} className={item.fill} />
                {i === 2 ? (
                  <Bounce
                    x={item.x + bar / 2 + item.nudge}
                    y={Y(item.value * grown) - 7}
                    scale={kick(t, at + 0.6)}
                    className={item.text}
                  >
                    {displayNumber(item.value * grown, 0)}
                  </Bounce>
                ) : null}
              </g>
            ))}
            {i === 1 ? (
              <Plate
                x={x + bar / 2 + 2}
                y={Y(example.churned[1]) - 8}
                tone="danger"
                opacity={settle(t, at + 0.6, 0.4)}
                scale={kick(t, at + 0.6)}
              >
                pagou o IR
              </Plate>
            ) : null}
            <Figure.SvgText kind="note" textAnchor="middle" x={x} y={base + 17}>
              {label}
            </Figure.SvgText>
          </g>
        );
      })}
      <Plate x={left + slot * 2.5} y={base + 40} tone="danger" opacity={settle(t, 14.8, 0.4)} scale={kick(t, 14.8)}>
        {`${displayMoneyWhole(example.gap)} a menos girando`}
      </Plate>
      <g opacity={sold}>
        <Figure.SvgText kind="note" x={0} y={H - 18}>
          Parado, o IR só vem quando você vender. Vendendo tudo no fim:
        </Figure.SvgText>
        <Figure.SvgText kind="note" x={0} y={H - 2}>
          {`${displayMoneyWhole(example.idleSold)} parado e ${displayMoneyWhole(example.churnedSold)} girado.`}
        </Figure.SvgText>
      </g>
    </g>
  );
}

/** Onde o giro do exemplo cai na régua dos estilos. */
function Ruler({ t, width: W, y }: { t: number; width: number; y: number }) {
  const { turnover } = portfolioTurnoverExample();
  const { styles, scaleEnd } = PORTFOLIO_TURNOVER;
  const zones = styles.map((style, i) => ({ ...style, to: styles[i + 1]?.from ?? scaleEnd }));
  const zoneWidth = W / zones.length;
  const X = (value: number) => {
    const i = Math.max(
      0,
      zones.findIndex((zone) => value >= zone.from && value <= zone.to),
    );
    const zone = zones[i]!;
    return zoneWidth * (i + (value - zone.from) / (zone.to - zone.from));
  };
  const at = lerp(0, turnover, glide(t, 17.8, 1.2));
  const note = settle(t, 19.4, 0.4);
  const active = [...zones].reverse().find((zone) => turnover >= zone.from)!;
  const years = [2, 10] as const;

  return (
    <g opacity={settle(t, 17.4, 0.4)}>
      <Figure.SvgText kind="title" x={0} y={y - 26}>
        {`O giro ${displayNumber(turnover, 2)} na régua dos estilos`}
      </Figure.SvgText>
      {zones.map((zone, i) => {
        const on = zone === active && t >= 19;
        return (
          <g key={zone.name}>
            <Block
              x={zoneWidth * i + 1}
              y={y}
              width={zoneWidth - 2}
              height={30}
              radius={5}
              className={on ? "fill-info-border" : "fill-secondary"}
            />
            <Figure.SvgText
              kind={on ? "strong" : "note"}
              textAnchor="middle"
              x={zoneWidth * (i + 0.5)}
              y={y + 19}
              className={on ? "fill-primary" : ""}
            >
              {zone.name}
            </Figure.SvgText>
            {i ? (
              <Figure.SvgText textAnchor="middle" x={zoneWidth * i} y={y + 46}>
                {displayNumber(zone.from, zone.from % 1 ? 1 : 0)}
              </Figure.SvgText>
            ) : null}
          </g>
        );
      })}
      <path d={`M${X(at)},${y - 2} l-6,-9 h12 z`} className="fill-foreground" />
      <g opacity={note}>
        <Figure.SvgText kind="title" x={0} y={y + 78}>
          A faixa soma a partida inteira:
        </Figure.SvgText>
        <Figure.SvgText kind="note" x={0} y={y + 96}>
          {`${displayNumber(turnover, 2)} em ${years[0]} anos é trocar a carteira ${displayNumber(turnover / years[0], 1)} vez por ano;`}
        </Figure.SvgText>
        <Figure.SvgText kind="note" x={0} y={y + 112}>
          {`em ${years[1]} anos, é quase não mexer.`}
        </Figure.SvgText>
      </g>
    </g>
  );
}
