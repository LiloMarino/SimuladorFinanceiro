import { displayNumber } from "@/shared/lib/utils/display";
import type { MetricInfo } from "@/shared/lib/metric-info";
import type { CorrelationCell, CorrelationWindow } from "@/types";

export const CORRELATION: MetricInfo = {
  label: "Correlação",
  description: "Quanto dois ativos sobem e caem nos mesmos dias, de −1 a 1",
  definition: "Mede se, nos dias em que um ativo sobe, o outro também sobe: vai de −1 a +1.",
  example: "Ex.: dois bancos, como ITUB4 e BBDC4, ficam perto de +0,8.",
  reading: "Perto de +1 é a mesma aposta duas vezes; perto de 0 ou negativa espalha o risco.",
  format: (value) => displayNumber(value),
  topic: "correlation",
};

export const COMMON_DAYS: MetricInfo = {
  label: "Pregões em comum",
  description: "Quantos dias com retorno dos dois ativos entraram no cálculo",
  definition:
    "Cada par usa só os pregões em que os dois ativos negociaram, então a amostra muda de célula para célula: uma ação listada há pouco tempo tem menos dias em comum com as outras.",
  example: "Ex.: 126 pregões são ~6 meses; 252 pregões, um ano.",
  reading: "Com menos de 63 pregões (~3 meses), a correlação muda muito de uma janela para outra; leia com cautela.",
  format: (value) => `${value} pregões`,
};

export const WINDOWS: { value: CorrelationWindow; label: string }[] = [
  { value: "6m", label: "6 meses" },
  { value: "1y", label: "1 ano" },
  { value: "3y", label: "3 anos" },
  { value: "5y", label: "5 anos" },
];

/** Os cortes da leitura: de `strong` para cima andam muito juntos, de `partial` até `strong` em parte, de `independent` até `partial` quase independentes, abaixo disso em direções opostas. */
export const CORRELATION_LIMITS = { strong: 0.7, partial: 0.3, independent: -0.3 } as const;

const READING_BANDS = [
  { min: CORRELATION_LIMITS.strong, label: "andam muito juntos" },
  { min: CORRELATION_LIMITS.partial, label: "andam juntos em parte" },
  { min: CORRELATION_LIMITS.independent, label: "quase independentes" },
  { min: -Infinity, label: "tendem a ir em direções opostas" },
] as const;

/** Faixa de leitura de uma correlação; as faixas vão da mais alta para a mais baixa. */
export function correlationReading(value: number) {
  return READING_BANDS.find((band) => value >= band.min)!.label;
}

/** O par em uma frase: o que a correlação diz sobre ter os dois ativos juntos. */
export function pairExplanation(value: number) {
  if (value >= CORRELATION_LIMITS.strong)
    return "Quando um sobe, o outro costuma subir junto: ter os dois é quase a mesma aposta.";
  if (value >= CORRELATION_LIMITS.partial)
    return "Sobem e caem juntos em boa parte dos dias, mas não sempre: diversificam só um pouco.";
  if (value >= CORRELATION_LIMITS.independent)
    return "Um não diz nada sobre o outro: ter os dois ajuda a diversificar.";
  return "Quando um cai, o outro tende a subir: ter os dois protege a carteira.";
}

// Última linha e coluna da matriz: o mercado como referência
export const REFERENCE = "IBOV";

/** Fundo da célula: vermelho para correlação positiva (ruim para diversificar), azul para negativa. */
export function cellColor(value: number) {
  const token = value >= 0 ? "--destructive" : "--chart-1";
  return `color-mix(in oklch, var(${token}) ${Math.round(Math.abs(value) * 70)}%, transparent)`;
}

/** Cor do número na mesma escala da matriz: vermelho positivo, azul negativo, neutro perto de zero. */
export function valueColor(value: number) {
  if (Math.abs(value) < 0.1) return undefined;
  const token = value >= 0 ? "--destructive" : "--chart-1";
  const strength = Math.round(Math.min(Math.abs(value) / 0.7, 1) * 100);
  return `color-mix(in oklch, var(${token}) ${strength}%, var(--foreground))`;
}

/** Por que o par ficou sem número, em português e com a saída. */
export function gapReason(cell: CorrelationCell, minDays: number) {
  return cell.reason === "constant_series"
    ? "Um dos dois ficou parado na janela: sem variação, não dá pra medir se andam juntos."
    : `Só ${cell.days} pregões em comum (mínimo ${minDays}). Aumente a janela ou espere a partida avançar.`;
}
