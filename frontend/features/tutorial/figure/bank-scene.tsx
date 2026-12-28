import { easeInOut } from "motion/react";
import { cn } from "@/shared/lib/utils";
import { MONEY, type MoneyTone } from "./bank-scene-tokens";
import { signedMoney } from "./format";
import { clamp, lerp, linear, settle } from "./scene-math";
import { Block } from "./shapes";
import { SvgText } from "./svg-text";

// As peças das cenas de banco: a fachada, a gente, as notas de dinheiro e a conta no rodapé

/** A fachada do banco, centrada em `x` e com o pé em `base`. `shut` baixa a porta de aço. */
export function BankFront({
  x,
  base,
  width,
  height,
  name,
  shut = 0,
  opacity = 1,
}: {
  x: number;
  base: number;
  width: number;
  height: number;
  name: string;
  shut?: number;
  opacity?: number;
}) {
  if (opacity <= 0) return null;
  const left = x - width / 2;
  const roof = height * 0.22;
  const band = 22;
  const top = base - height;
  const wall = top + roof + band;
  const wallHeight = base - 6 - wall;
  const column = width * 0.075;
  const door = width * 0.26;
  const doorHeight = wallHeight * 0.86;
  return (
    <g opacity={opacity}>
      <polygon
        points={`${left - 4},${top + roof} ${x},${top} ${left + width + 4},${top + roof}`}
        className="fill-expansion-bank"
      />
      <circle cx={x} cy={top + roof * 0.64} r={roof * 0.17} className="fill-expansion-bank-soft" />
      <rect x={left} y={top + roof} width={width} height={band} className="fill-expansion-bank-strong" />
      <SvgText
        kind="strong"
        textAnchor="middle"
        x={x}
        y={top + roof + 15.5}
        className="fill-expansion-bank-foreground text-[13px]"
      >
        {name}
      </SvgText>
      <Block
        x={left + 5}
        y={wall}
        width={width - 10}
        height={wallHeight}
        className="fill-expansion-bank-soft stroke-expansion-bank-border"
      />
      {[0.1, 0.26, 0.74, 0.9].map((at) => (
        <Block
          key={at}
          x={left + width * at - column / 2}
          y={wall}
          width={column}
          height={wallHeight}
          className="fill-card stroke-expansion-bank-border"
        />
      ))}
      <Block
        x={x - door / 2}
        y={base - 6 - doorHeight}
        width={door}
        height={doorHeight}
        radius={3}
        className="fill-expansion-bank-strong"
      />
      <Block
        x={x - door / 2}
        y={base - 6 - doorHeight}
        width={door}
        height={doorHeight * shut}
        radius={3}
        className="fill-destructive"
      />
      {Array.from({ length: 6 }, (_, slat) => (
        <line
          key={slat}
          x1={x - door / 2 + 3}
          x2={x + door / 2 - 3}
          y1={base - 6 - doorHeight + ((slat + 1) / 7) * doorHeight}
          y2={base - 6 - doorHeight + ((slat + 1) / 7) * doorHeight}
          opacity={shut >= (slat + 1) / 7 ? 0.55 : 0}
          className="stroke-card"
        />
      ))}
      <rect x={left - 4} y={base - 6} width={width + 8} height={6} className="fill-expansion-bank-border" />
    </g>
  );
}

/** Uma pessoa de pé em (x, y), que é o meio da base dela. */
export function Person({
  x,
  y,
  size,
  className,
  opacity = 1,
}: {
  x: number;
  y: number;
  size: number;
  className: string;
  opacity?: number;
}) {
  if (opacity <= 0) return null;
  return (
    <path
      transform={`translate(${x - size / 2},${y - size * 0.93}) scale(${size / 20})`}
      d="M10 2.2a4 4 0 1 1 0 8a4 4 0 1 1 0-8M2.8 18.5c0-4.4 3.2-7 7.2-7s7.2 2.6 7.2 7z"
      opacity={opacity}
      className={cn("transition-[fill] duration-300 motion-reduce:transition-none", className)}
    />
  );
}

/** Uma cédula. */
export function Banknote({
  x,
  y,
  width,
  height,
  tone,
  opacity = 1,
}: {
  x: number;
  y: number;
  width: number;
  height: number;
  tone: MoneyTone;
  opacity?: number;
}) {
  if (opacity <= 0 || width <= 0) return null;
  return (
    <g opacity={opacity}>
      <rect x={x} y={y} width={width} height={height} rx={2} className={MONEY[tone]} />
      {tone === "gone" || width < height ? null : (
        <circle cx={x + width / 2} cy={y + height / 2} r={height * 0.24} className="fill-card/45" />
      )}
    </g>
  );
}

interface NoteSegment {
  /** Em notas, a partir da ponta esquerda da fileira; a fração corta a nota. */
  from: number;
  to: number;
  tone: MoneyTone;
  opacity?: number;
}

/** Notas lado a lado sobre o balcão, em trechos de cores diferentes. */
export function NoteStrip({
  x,
  y,
  cell,
  height,
  segments,
}: {
  x: number;
  y: number;
  cell: number;
  height: number;
  segments: readonly NoteSegment[];
}) {
  return segments.map(({ from, to, tone, opacity = 1 }) =>
    Array.from({ length: Math.max(0, Math.ceil(to) - Math.floor(from)) }, (_, i) => {
      const note = Math.floor(from) + i;
      const start = Math.max(from, note);
      const end = Math.min(to, note + 1);
      const left = start === note ? 1 : 0;
      const right = end === note + 1 ? 1 : 0;
      return (
        <Banknote
          key={`${tone}-${note}`}
          x={x + start * cell + left}
          y={y}
          width={(end - start) * cell - left - right}
          height={height}
          tone={tone}
          opacity={opacity}
        />
      );
    }),
  );
}

/** Uma cédula que vai de um ponto a outro num arco, entre `at` e `at + duration`. */
export function FlyingNote({
  t,
  at,
  from,
  to,
  tone,
  duration = 0.9,
  width = 20,
}: {
  t: number;
  at: number;
  from: readonly [number, number];
  to: readonly [number, number];
  tone: MoneyTone;
  duration?: number;
  width?: number;
}) {
  const progress = linear(t, at, duration);
  if (progress <= 0 || progress >= 1) return null;
  const eased = easeInOut(progress);
  const height = width * 0.56;
  return (
    <Banknote
      x={lerp(from[0], to[0], eased) - width / 2}
      y={lerp(from[1], to[1], eased) - Math.sin(Math.PI * eased) * 24 - height / 2}
      width={width}
      height={height}
      tone={tone}
      opacity={clamp(Math.min(progress, 1 - progress) * 10)}
    />
  );
}

interface AccountTerm {
  at: number;
  value: number;
  note: string;
  tone?: MoneyTone;
}

/** A conta no rodapé: cada parcela entra com o nome dela embaixo, e o resultado fecha a linha. */
export function Account({
  t,
  width,
  y,
  terms,
  result,
}: {
  t: number;
  width: number;
  /** A linha dos valores; os nomes ficam 17 px abaixo. */
  y: number;
  terms: readonly AccountTerm[];
  result: { at: number; value: number };
}) {
  const column = width / (terms.length + 1);
  const total = terms.length;
  const profit = result.value >= 0;
  const shown = settle(t, result.at, 0.4);
  return (
    <g>
      <line
        x1={0}
        x2={width}
        y1={y - 23}
        y2={y - 23}
        className="stroke-border"
        opacity={settle(t, terms[0]!.at, 0.3)}
      />
      {terms.map(({ at, value, note, tone }, index) => (
        <g key={note} opacity={settle(t, at, 0.4)}>
          <SvgText
            kind="value"
            textAnchor="middle"
            x={column * (index + 0.5)}
            y={y}
            className={cn("text-sm font-bold", tone && MONEY[tone])}
          >
            {signedMoney(value)}
          </SvgText>
          <SvgText kind="note" textAnchor="middle" x={column * (index + 0.5)} y={y + 17}>
            {note}
          </SvgText>
        </g>
      ))}
      <g opacity={shown}>
        <Block
          x={column * total + 1}
          y={y - 17}
          width={column - 2}
          height={39}
          radius={6}
          className={profit ? "fill-success-soft" : "fill-destructive-soft"}
        />
        <SvgText
          kind="value"
          textAnchor="middle"
          x={column * (total + 0.5)}
          y={y}
          className={cn("text-[15px] font-bold", profit ? MONEY.gain : MONEY.lost)}
        >
          {signedMoney(result.value)}
        </SvgText>
        <SvgText kind="strong" textAnchor="middle" x={column * (total + 0.5)} y={y + 17}>
          {profit ? "lucro" : "prejuízo"}
        </SvgText>
      </g>
    </g>
  );
}
