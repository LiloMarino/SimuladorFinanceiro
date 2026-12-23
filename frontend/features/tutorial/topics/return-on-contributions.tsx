import { ReceiptText } from "lucide-react";
import { useId } from "react";
import { displayMoneyWhole, displayNumber } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { clamp, glide, kick, lerp, settle } from "../figure/scene-math";
import { Block, Bounce, Plate, Rule, SessionStrip } from "../figure/shapes";
import { CONTRIBUTIONS, contributionsExample, RETURN_ON_CONTRIBUTIONS_TIMELINE } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const TITLES = [
  "Cada aporte sai do seu bolso e entra na carteira",
  "O que passa da altura do bolso é ganho",
  "O aporte levanta os dois lados",
  "Com profissão: entra o salário, saem as despesas",
] as const;

// Os instantes da cena, em segundos: os aportes do ano, o aporte a mais, a troca por salário e as despesas
const MONTH = { from: 1, step: 0.34, fall: 0.3 };
const depositAt = (month: number) => MONTH.from + (month - 1) * MONTH.step;
const CUT = 6.2;
const LATE = { from: 11.2, to: 11.7 };
const SWAP = { from: 15.8, to: 16.2 };
const PAY = { from: 16.5, to: 17.1 };
const SPEND = { from: 18, to: 18.8 };

const between = (t: number, span: { from: number; to: number }) => glide(t, span.from, span.to - span.from);

/** O ganho no instante `month` do ano, ligado em linha reta entre um fim de mês e o outro. */
function gainAt(month: number) {
  const { gains } = CONTRIBUTIONS;
  const index = Math.min(gains.length - 2, Math.floor(month));
  return lerp(gains[index]!, gains[index + 1]!, month - index);
}

const tens = (value: number) => displayMoneyWhole(Math.round(value / 10) * 10);
const signed = (value: number, text: string) => `${value < 0 ? "−" : "+"}${text}`;

/** Duas colunas na mesma escala: o que saiu do bolso e o que a carteira vale; o que passa do bolso é o ganho. */
export default function ReturnOnContributionsIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = RETURN_ON_CONTRIBUTIONS_TIMELINE[beat] ?? RETURN_ON_CONTRIBUTIONS_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);
  const { months } = contributionsExample();
  const elapsed = t < MONTH.from ? 0 : clamp((t - MONTH.from) / MONTH.step + 1, 0, months);
  const month = Math.min(months + 1, elapsed + glide(t, 10.7, LATE.from - 10.7));

  return (
    <Figure.Stage title={TITLES[now.step]!} chip={<Figure.DateChip>{`Mês ${Math.round(month)}`}</Figure.DateChip>}>
      {(size) => <Columns t={t} step={now.step} elapsed={elapsed} month={month} {...size} />}
    </Figure.Stage>
  );
}

function Columns({
  t,
  step,
  elapsed,
  month,
  width: W,
  height: H,
}: {
  t: number;
  step: number;
  elapsed: number;
  month: number;
  width: number;
  height: number;
}) {
  const id = useId();
  const example = contributionsExample();
  const { start, deposit, salary, bills } = CONTRIBUTIONS;
  const { months } = example;

  const base = H - 58;
  const Y = (value: number) => base - (value / 30_000) * (base - 20);
  const unit = Y(0) - Y(deposit);
  const column = 112;
  const mine = 52;
  const wallet = mine + column + 26;
  const sheet = wallet + column + 24;
  const sheetWidth = W - sheet;

  const open = settle(t, 0.1, 0.4);
  const arrived = Array.from({ length: months }, (_, i) => glide(t, depositAt(i + 1), MONTH.fall));
  const late = deposit * (between(t, LATE) - between(t, SWAP));
  const pay = salary * between(t, PAY);
  const spent = bills * between(t, SPEND);
  const pocket = start * open + deposit * arrived.reduce((sum, value) => sum + value, 0) + late + pay - spent;
  const gain = gainAt(Math.min(elapsed, months));
  const worth = pocket + gain;
  const rate = pocket > 0 ? gain / pocket : 0;

  const count = arrived.filter((value) => value > 0.6).length;
  const year = start + months * deposit;
  const billsOpacity = settle(t, SPEND.from - 0.6, 0.4) * (1 - glide(t, SPEND.to - 0.3, 0.3));
  const middle = (Y(0) + Y(start)) / 2;
  const cut = glide(t, CUT, 0.7);
  const totals = kick(t, depositAt(months) + 0.3);

  /** O bloco que entra, ou sai, na mesma altura dos dois lados. */
  const both = (from: number, size: number, className: string, opacity = 1) =>
    [mine, wallet].map((x) => (
      <Block
        key={x}
        x={x}
        y={Y(from + size)}
        width={column}
        height={Math.max(0, Y(from) - Y(from + size) - 1.5)}
        radius={2}
        className={className}
        opacity={opacity}
      />
    ));
  const tags = (y: number, label: string, opacity: number, at: number, tone: "ink" | "danger" = "ink") =>
    [mine, wallet].map((x) => (
      <Plate key={x} x={x + column / 2} y={y + 6} tone={tone} opacity={opacity} scale={kick(t, at)}>
        {label}
      </Plate>
    ));

  const top = 4;
  const sheetHeight = base - top;
  const coins = 104;
  const header = 36;
  const row = (sheetHeight - header - coins) / 4;
  const lit = [[0], [2, 3], [3], [0, 3]][step]!;
  const resultTone = gain < 0 ? "fill-destructive" : "fill-success";
  const rows = [
    { label: "Você pôs", value: tens(pocket), className: "", at: LATE.to },
    { label: "A carteira vale", value: tens(worth), className: "", at: LATE.to },
    { label: gain < 0 ? "Ela perdeu" : "Ela ganhou", value: tens(Math.abs(gain)), className: resultTone, at: 7 },
    {
      label: "Retorno sobre o aportado",
      value: signed(gain, `${displayNumber(Math.abs(rate) * 100, 1)}%`),
      className: resultTone,
      at: t > SPEND.to ? SPEND.to : t > LATE.to ? LATE.to : 7.6,
    },
  ];
  const coinsTop = top + header + 4 * row;
  const radius = 6.4;
  const pitch = (sheetWidth - 28 - 2 * radius) / 10;
  const coinY = coinsTop + 54;
  const hundred = displayNumber(100 * (1 + rate), Math.abs(rate - example.rate) < 1e-4 || t < CUT ? 0 : 2);

  return (
    <svg className="absolute inset-0 size-full overflow-visible">
      {[0, 10_000, 20_000, 30_000].map((value) => (
        <g key={value}>
          <Rule from={44} to={wallet + column + 6} y={Y(value)} />
          <Figure.SvgText textAnchor="end" x={38} y={Y(value) + 4}>
            {value ? `${value / 1_000} mil` : "0"}
          </Figure.SvgText>
        </g>
      ))}

      {/* O seu bolso */}
      <Block
        x={mine}
        y={Y(start * open)}
        width={column}
        height={base - Y(start * open)}
        radius={3}
        className="fill-primary"
      />
      {arrived.map((value, i) =>
        value > 0 ? (
          <Block
            key={i}
            x={mine}
            y={Y(start + deposit * (i + value)) + 1}
            width={column}
            height={Math.max(0, unit * value - 2)}
            radius={2}
            className="fill-primary"
          />
        ) : null,
      )}
      <g opacity={open}>
        <Figure.SvgText
          kind="note"
          textAnchor="middle"
          x={mine + column / 2}
          y={middle - 3}
          className="fill-primary-foreground"
        >
          saldo inicial
        </Figure.SvgText>
        <Figure.SvgText
          kind="value"
          textAnchor="middle"
          x={mine + column / 2}
          y={middle + 14}
          className="fill-primary-foreground"
        >
          {displayMoneyWhole(start)}
        </Figure.SvgText>
      </g>
      {count >= 3 ? (
        <Plate
          x={mine + column / 2}
          y={Y(start + (deposit / 2) * count) + 6}
          tone="ink"
          scale={kick(t, depositAt(count) + 0.2)}
        >
          {`${count} × ${displayMoneyWhole(deposit)}`}
        </Plate>
      ) : null}

      {/* A carteira: o dinheiro do bolso embaixo e o ganho em cima */}
      <Block
        x={wallet}
        y={Y(Math.min(pocket, worth))}
        width={column}
        height={base - Y(Math.min(pocket, worth))}
        radius={3}
        className="fill-info-border"
      />
      {gain > 0 ? (
        <Block
          x={wallet}
          y={Y(worth)}
          width={column}
          height={Math.max(0, Y(pocket) - Y(worth) - 1.5)}
          radius={3}
          className="fill-success"
        />
      ) : null}
      {gain < 0 ? (
        <Block
          x={wallet}
          y={Y(pocket)}
          width={column}
          height={Y(worth) - Y(pocket)}
          radius={3}
          className="fill-none stroke-muted-foreground [stroke-dasharray:3_3]"
        />
      ) : null}
      <g opacity={open}>
        <Figure.SvgText kind="note" textAnchor="middle" x={wallet + column / 2} y={middle - 3}>
          o seu dinheiro,
        </Figure.SvgText>
        <Figure.SvgText kind="note" textAnchor="middle" x={wallet + column / 2} y={middle + 13}>
          investido
        </Figure.SvgText>
      </g>

      {/* O aporte do mês seguinte, o salário e as despesas */}
      {late > 0 ? both(year, late, "fill-primary") : null}
      {pay > 0 ? both(year, pay - spent, "fill-primary") : null}
      {billsOpacity > 0 ? both(year + pay - bills, bills - spent, "fill-destructive", billsOpacity) : null}
      {tags(
        Y(year) + 14,
        `+${displayMoneyWhole(deposit)}`,
        settle(t, LATE.to - 0.2, 0.4) * (1 - settle(t, SWAP.from - 0.3, 0.3)),
        LATE.to,
      )}
      {tags(
        Y(year) + 14,
        `salário +${displayNumber(salary, 0)}`,
        settle(t, PAY.to - 0.2, 0.4) * (1 - settle(t, SPEND.to + 0.1, 0.3)),
        PAY.to,
      )}
      {tags(
        Y(year + pay - spent) + unit * 2,
        `despesas −${displayNumber(bills, 0)}`,
        billsOpacity * (1 - glide(t, SPEND.from, 0.3)),
        SPEND.from - 0.4,
        "danger",
      )}
      {tags(
        Y(year) + 14,
        `${displayNumber(salary, 0)} − ${displayNumber(bills, 0)}`,
        settle(t, SPEND.to + 0.3, 0.4),
        SPEND.to + 0.4,
      )}

      {/* A altura do bolso corta a carteira */}
      {cut > 0 ? (
        <Rule
          from={mine + column}
          to={lerp(mine + column, wallet + column + 6, cut)}
          y={Y(pocket)}
          className="stroke-foreground stroke-[1.5px] [stroke-dasharray:5_4]"
        />
      ) : null}
      {gain > 1_400 ? (
        <Bounce
          x={wallet + column / 2}
          y={(Y(pocket) + Y(worth)) / 2 + 4}
          scale={kick(t, 7)}
          opacity={settle(t, 5.2, 0.4)}
          className="fill-primary-foreground"
        >
          {`+${displayMoneyWhole(gain)}`}
        </Bounce>
      ) : null}

      {/* Quanto há em cada lado */}
      <Bounce kind="big" x={mine + column / 2} y={Y(pocket) - 8} scale={totals} opacity={open}>
        {tens(pocket)}
      </Bounce>
      <Bounce kind="big" x={wallet + column / 2} y={Math.min(Y(worth), Y(pocket)) - 8} scale={totals} opacity={open}>
        {tens(worth)}
      </Bounce>
      <Figure.SvgText kind="title" textAnchor="middle" x={mine + column / 2} y={base + 17}>
        saiu do seu bolso
      </Figure.SvgText>
      <Figure.SvgText kind="title" textAnchor="middle" x={wallet + column / 2} y={base + 17}>
        a carteira vale
      </Figure.SvgText>

      {/* A conta do mês */}
      <Block x={sheet} y={top} width={sheetWidth} height={sheetHeight} radius={8} className="fill-card stroke-border" />
      <ReceiptText x={sheet + 12} y={top + 11} width={15} height={15} className="text-secondary-foreground" />
      <Figure.SvgText kind="title" x={sheet + 34} y={top + 23}>
        A sua conta
      </Figure.SvgText>
      {rows.map((item, i) => {
        const y = top + header + i * row;
        const center = y + row / 2;
        return (
          <g key={i}>
            {lit.includes(i) ? (
              <Block
                x={sheet + 5}
                y={y + 2}
                width={sheetWidth - 10}
                height={row - 4}
                radius={6}
                className="fill-info-soft"
              />
            ) : null}
            <Figure.SvgText kind="note" x={sheet + 14} y={center - 7}>
              {item.label}
            </Figure.SvgText>
            <Bounce
              kind="total"
              anchor="start"
              x={sheet + 14}
              y={center + 14}
              scale={kick(t, item.at)}
              className={item.className}
            >
              {item.value}
            </Bounce>
            {i === 3 ? (
              <Figure.SvgText
                kind="note"
                textAnchor="end"
                x={sheet + sheetWidth - 12}
                y={center + 13}
                opacity={settle(t, LATE.to, 0.4)}
              >
                {`era ${displayNumber(example.rate * 100, 1)}%`}
              </Figure.SvgText>
            ) : null}
          </g>
        );
      })}

      {/* De cada R$ 100 do bolso, dez moedas e o que veio a mais */}
      <Rule from={sheet + 12} to={sheet + sheetWidth - 12} y={coinsTop + 4} />
      <Figure.SvgText kind="label" x={sheet + 14} y={coinsTop + 24}>
        De cada R$ 100
      </Figure.SvgText>
      <Figure.SvgText kind="label" x={sheet + 14} y={coinsTop + 39}>
        que você pôs
      </Figure.SvgText>
      {Array.from({ length: 11 }, (_, i) => {
        const fill = clamp(10 * (1 + rate) - i);
        const x = sheet + 14 + radius + i * pitch;
        return (
          <g key={i}>
            <circle cx={x} cy={coinY} r={radius} className="fill-secondary" />
            {fill > 0 ? (
              <>
                <clipPath id={`${id}-${i}`}>
                  <rect x={x - radius} y={coinY - radius} width={2 * radius * fill} height={2 * radius} />
                </clipPath>
                <circle
                  clipPath={`url(#${id}-${i})`}
                  cx={x}
                  cy={coinY}
                  r={radius}
                  className={i < 10 ? "fill-primary" : "fill-success"}
                />
              </>
            ) : null}
          </g>
        );
      })}
      <Figure.SvgText kind="note" x={sheet + 14} y={coinY + 28}>
        você tem
      </Figure.SvgText>
      <Figure.SvgText kind="big" textAnchor="end" x={sheet + sheetWidth - 12} y={coinY + 29}>
        {`R$ ${hundred}`}
      </Figure.SvgText>

      <SessionStrip from={44} to={W} y={H - 14} count={months + 1} current={month} every={1} />
      <Figure.SvgText kind="note" textAnchor="end" x={38} y={H - 5}>
        mês
      </Figure.SvgText>
    </svg>
  );
}
