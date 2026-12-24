import { displaySignedPercent } from "@/shared/lib/utils/display";
import { lerp } from "../figure/scene-math";

/** Um valor por dia, a partir do dia 1; nulo onde a série ainda não existe. */
export type Series = readonly (number | null)[];

/** O trecho à vista: os dias nas pontas do eixo horizontal e os preços nas do vertical. */
export interface Camera {
  x0: number;
  x1: number;
  y0: number;
  y1: number;
}

/** A área do desenho, em pixels. */
interface Box {
  left: number;
  right: number;
  top: number;
  bottom: number;
}

export function chartScale(box: Box, cam: Camera) {
  return {
    box,
    cam,
    X: (day: number) => box.left + ((day - cam.x0) / (cam.x1 - cam.x0)) * (box.right - box.left),
    Y: (value: number) => box.bottom - ((value - cam.y0) / (cam.y1 - cam.y0)) * (box.bottom - box.top),
  };
}

export type ChartScale = ReturnType<typeof chartScale>;

/** O ponto do preço de um dia está dentro do trecho à vista: o que se marca nele aparece junto com ele. */
export const inView = ({ cam }: ChartScale, day: number, value: number) =>
  day >= cam.x0 && day <= cam.x1 && value >= cam.y0 && value <= cam.y1;

/** O valor da série no dia fracionado `day`, ligando os dois vizinhos em linha reta. */
export function valueAt(values: Series, day: number) {
  const base = Math.floor(day);
  const from = values[base - 1];
  const to = values[Math.min(values.length, base + 1) - 1];
  return from == null || to == null ? null : lerp(from, to, day - base);
}

/** A variação com sinal e uma casa, com o menos tipográfico. */
export const signedChange = (change: number) => displaySignedPercent(change, 1).replace("-", "−");
