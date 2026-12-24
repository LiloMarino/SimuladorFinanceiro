import { backOut, easeInOut, easeOut } from "motion/react";
import { displayMoney, displayMoneyWhole } from "@/shared/lib/utils/display";

// Contas de uma cena desenhada quadro a quadro: `t` é o relógio dela, e cada movimento começa em `at` e dura `duration`

export const clamp = (value: number, min = 0, max = 1) => Math.max(min, Math.min(max, value));
export const lerp = (from: number, to: number, progress: number) => from + (to - from) * progress;
export const linear = (t: number, at: number, duration = 0.5) => clamp((t - at) / duration);
/** Freada nas duas pontas. */
export const glide = (t: number, at: number, duration = 0.6) => easeInOut(linear(t, at, duration));
/** Freada só na chegada. */
export const settle = (t: number, at: number, duration = 0.5) => easeOut(linear(t, at, duration));
/** De 0 a 1 ao entrar em `from`, e de volta a 0 ao sair em `to`. */
export const during = (t: number, from: number, to: number, duration = 0.5) =>
  settle(t, from, duration) * (1 - settle(t, to, duration));
/** Passa do ponto e volta. */
export const overshoot = (t: number, at: number, duration = 0.55) => (t <= at ? 0 : backOut(linear(t, at, duration)));

/** Valor que passa pelos pontos `[instante, valor]`, com freada em cada trecho. */
export function track(t: number, points: readonly (readonly [number, number])[]) {
  let [time, value] = points[0]!;
  for (const [nextTime, nextValue] of points.slice(1)) {
    if (t < nextTime) return lerp(value, nextValue, glide(t, time, nextTime - time));
    [time, value] = [nextTime, nextValue];
  }
  return value;
}

/** O enquadramento no instante `t`: cada medida passa pelos pontos `[instante, enquadramento]` dela. */
export function trackFrame<K extends string>(
  t: number,
  frames: readonly (readonly [number, Readonly<Record<K, number>>])[],
) {
  const keys = Object.keys(frames[0]![1]) as K[];
  return Object.fromEntries(
    keys.map((key) => [
      key,
      track(
        t,
        frames.map(([time, frame]) => [time, frame[key]] as const),
      ),
    ]),
  ) as Record<K, number>;
}

/** Escala de um número que repica nos instantes `beats`. */
export const kick = (t: number, ...beats: number[]) =>
  beats.reduce((scale, at) => {
    const progress = (t - at) / 0.5;
    return progress > 0 && progress < 1 ? scale + 0.18 * Math.sin(Math.PI * progress) * (1 - progress * 0.5) : scale;
  }, 1);

/** Reais, com centavos só quando o valor os tem. */
export function sceneMoney(value: number) {
  const cents = Math.round(value * 100);
  return cents % 100 ? displayMoney(cents / 100) : displayMoneyWhole(cents / 100);
}

/** Largura do caractere da fonte mono e da fonte do texto, em 12 px. */
export const CHAR_WIDTH = { mono: 7.3, sans: 6.4 } as const;

/** A largura de uma placa de `Plate` com esse texto. */
export const plateWidth = (text: string) => text.length * CHAR_WIDTH.mono + 10;

/** A caixa do gráfico em pixels, a faixa de preço dela e quantas posições cabem na horizontal. */
export function priceScale({
  x,
  y,
  w,
  h,
  top,
  bottom,
  n,
}: {
  x: number;
  y: number;
  w: number;
  h: number;
  top: number;
  bottom: number;
  n: number;
}) {
  return {
    box: { x, y, w, h },
    slot: w / n,
    x: (at: number) => x + ((at + 0.5) / n) * w,
    y: (price: number) => y + ((top - price) / (top - bottom)) * h,
  };
}

export type PriceScale = ReturnType<typeof priceScale>;

/** A caixa de um gráfico de linha: a posição 0 fica na borda esquerda dela e a `n`, na direita. */
export function lineScale(frame: Parameters<typeof priceScale>[0]): PriceScale {
  const scale = priceScale(frame);
  return { ...scale, x: (at) => frame.x + (at / frame.n) * frame.w };
}
