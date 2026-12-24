import { subMonths } from "date-fns";
import {
  displayMoney,
  displaySignedMoney,
  displayPercent,
  displayPercentagePoints,
  displayShortMonthYear,
  parseLocalDate,
} from "@/shared/lib/utils/display";
import { isSpending, SPENDING_LABEL } from "@/shared/lib/spending-kinds";
import type { MetricInfo } from "@/shared/lib/metric-info";
import type { EconomyEffect, EconomyLinkEffect, EconomyPanel } from "@/types";
import {
  CONSUMPTION_TAX,
  CORPORATE_TAX,
  CROWDING_OUT,
  DOLLAR_LINK,
  DOLLAR_PREMIUM,
  DOLLAR_REAL_RATE,
  FISCAL_IMPULSE,
  FISCAL_RISK,
  GDP_GAP,
  GOVERNMENT_SELIC,
  INFLATION_BRAKE,
  PAYROLL_TAX,
  PHILLIPS,
  REAL_RATE_GAP,
  signedPoints,
  STATE_COMPANIES,
} from "./economy-metrics";

type EconomyPoint = EconomyPanel["points"][number];
type CopomChange = EconomyPanel["copom_changes"][number];

export type EconomyRange = "all" | "year";

export type EconomyRow = {
  time: number;
  selic: number;
  ipca: number;
  realRate: number;
  target: number;
  /** A faixa da meta: de meta − tolerância até meta + tolerância */
  band: [number, number];
  growth: number;
  unemployment: number;
  /** O dólar da partida, em reais */
  dollar: number;
  /** Só nas partidas com a expansão Governo */
  debt: number | null;
  /** O Ibovespa, em pontos; nulo quando a série não cobre o dia */
  ibovespa: number | null;
  /** A SELIC, o IPCA e o Ibovespa da história, sem as medidas de gasto; nulos sem a expansão Governo */
  storedSelic: number | null;
  storedIpca: number | null;
  storedIbovespa: number | null;
  /** Mudança da SELIC decidida nesse dia, quando houve */
  copom: CopomChange | undefined;
};

/**
 * Inícios de mês no intervalo das linhas (em ordem cronológica), no máximo `maxTicks`:
 * um rótulo "mmm/aa" por marca, sem repetir mês.
 */
export function monthTicks(times: number[], maxTicks = 6): number[] {
  const first = times[0];
  const last = times.at(-1);
  if (first === undefined || last === undefined) return [];

  const start = new Date(first);
  const starts: number[] = [];
  for (
    let month = new Date(start.getFullYear(), start.getMonth() + (start.getDate() === 1 ? 0 : 1), 1);
    month.getTime() <= last;
    month = new Date(month.getFullYear(), month.getMonth() + 1, 1)
  ) {
    starts.push(month.getTime());
  }
  const step = Math.max(1, Math.ceil(starts.length / maxTicks));
  return starts.filter((_, index) => index % step === 0);
}

const nullable = (value: string | null) => (value === null ? null : Number(value));

/** Os pontos do painel em linhas do gráfico, com a mudança do Copom do dia ligada à linha dele. */
export function economyRows(panel: EconomyPanel, range: EconomyRange = "all"): EconomyRow[] {
  const changeByDate = new Map(panel.copom_changes.map((change) => [change.date, change]));
  const last = panel.points.at(-1);
  const since = range === "year" && last ? subMonths(parseLocalDate(last.date), 12).getTime() : -Infinity;

  return panel.points
    .map((point: EconomyPoint) => ({
      time: parseLocalDate(point.date).getTime(),
      selic: Number(point.selic),
      ipca: Number(point.ipca),
      realRate: Number(point.real_rate),
      target: Number(point.target),
      band: [Number(point.target) - Number(point.tolerance), Number(point.target) + Number(point.tolerance)] as [
        number,
        number,
      ],
      growth: Number(point.growth),
      unemployment: Number(point.unemployment),
      dollar: Number(point.dollar),
      debt: point.debt === null ? null : Number(point.debt),
      ibovespa: nullable(point.ibovespa),
      storedSelic: nullable(point.stored_selic),
      storedIpca: nullable(point.stored_ipca),
      storedIbovespa: nullable(point.stored_ibovespa),
      copom: changeByDate.get(point.date),
    }))
    .filter((row) => row.time >= since);
}

/** "Copom subiu a SELIC em 0,50 p.p., para 14,75%" */
export function copomLabel(change: CopomChange): string {
  const rose = Number(change.change) > 0;
  const size = displayPercentagePoints(Math.abs(Number(change.change))).replace("+", "");
  return `Copom ${rose ? "subiu" : "baixou"} a Selic em ${size}, para ${displayPercent(change.selic, 2)}`;
}

/** A última mudança da SELIC ("▼ 0,50 p.p. em mar/25"), ou o aviso de que ela ainda não mudou. */
export function lastCopomNote(changes: CopomChange[]): string {
  const last = changes.at(-1);
  if (!last) return "Sem mudança do Copom ainda";
  const arrow = Number(last.change) > 0 ? "▲" : "▼";
  const size = displayPercentagePoints(Math.abs(Number(last.change))).replace("+", "");
  return `${arrow} ${size} em ${displayShortMonthYear(last.date)}`;
}

/** A inflação de 12 meses contra a meta do ano. */
export function targetNote(point: EconomyPoint): string {
  return `meta de ${displayPercent(point.target, 2)}`;
}

/** O que R$ 100 parados na SELIC viram em um ano. */
export function selicExample(point: EconomyPoint): string {
  return `O juro básico: R$ 100 parados nela viram ${displayMoney(100 * (1 + Number(point.selic)))} em um ano.`;
}

/** O que custava R$ 100 há um ano. */
export function ipcaExample(point: EconomyPoint): string {
  return `A inflação: o que custava R$ 100 há um ano custa ${displayMoney(100 * (1 + Number(point.ipca)))}.`;
}

/** O dólar contra a história: "+12,3% pelo governo", ou "sem efeito do governo" quando coincide. */
export function dollarNote(point: EconomyPoint): string {
  if (point.stored_dollar === null) return "a PTAX, em reais";
  const shift = Number(point.dollar) / Number(point.stored_dollar) - 1;
  return Math.abs(shift) < 0.0005 ? "sem efeito do governo" : `${signedPoints(shift)}% pelo governo`;
}

/** Juro real negativo é dinheiro perdendo da inflação. */
export function realRateTone(point: EconomyPoint): "destructive" | "default" {
  return Number(point.real_rate) < 0 ? "destructive" : "default";
}

type MonthlySeries = "growth" | "unemployment";

/** Quanto o número andou no último fechamento de mês: o valor só muda nos fechamentos, então vale a última diferença entre pontos vizinhos. */
export function lastMonthChange(points: EconomyPoint[], key: MonthlySeries): number | null {
  for (let i = points.length - 1; i > 0; i -= 1) {
    const now = points[i]?.[key];
    const before = points[i - 1]?.[key];
    if (now !== undefined && before !== undefined && now !== before) return Number(now) - Number(before);
  }
  return null;
}

const POINTS_FORMAT = new Intl.NumberFormat("pt-BR", { minimumFractionDigits: 1, maximumFractionDigits: 1 });

/** A diferença entre o primário da partida e o que estabiliza a dívida, em palavras (frações do PIB ao ano). */
export function stabilizingNote(primary: number, stabilizing: number): string {
  const gap = Math.round((stabilizing - primary) * 1000) / 10;
  if (gap === 0) return "O primário segura a dívida onde está.";
  const text = `${POINTS_FORMAT.format(Math.abs(gap))} ${Math.abs(gap) < 2 ? "ponto" : "pontos"} do PIB de primário`;
  return gap > 0 ? `Faltam ${text} para a dívida parar de subir.` : `Sobram ${text}: a dívida cai.`;
}

/** "▲ 0,3 no mês" / "▼ 0,3 no mês" / "estável no mês"; sem fechamento ainda, o aviso de que o mês não fechou. */
export function monthChangeNote(change: number | null): string {
  if (change === null) return "ainda sem fechamento";
  const points = Math.abs(Math.round(change * 1000) / 10);
  if (points === 0) return "estável no mês";
  return `${change > 0 ? "▲" : "▼"} ${POINTS_FORMAT.format(points)} no mês`;
}

/** Desemprego em "de cada 100". */
export function unemploymentExample(point: EconomyPoint): string {
  const per100 = (Number(point.unemployment) * 100).toLocaleString("pt-BR", { maximumFractionDigits: 1 });
  return `De cada 100 pessoas que procuram emprego, ${per100} não acham.`;
}

type GrowthParts = EconomyPanel["growth_parts"];

export type GrowthLine = {
  key: keyof typeof GROWTH_PARTS;
  label: string;
  detail: string;
  value: string;
  tone: "up" | "down" | "neutral";
  metric: MetricInfo | null;
};

/** Os textos de uma parcela do crescimento: o que ela é quando empurra, quando freia e quando não mexe. */
type GrowthPartText = { label: string; up: string; down: string; neutral: string; metric?: MetricInfo };

const GROWTH_PARTS: Record<
  "real_rate" | "stocks" | "works" | "impulse" | "inflation" | "crowding_out",
  GrowthPartText
> = {
  real_rate: {
    label: "Juro real",
    up: "Abaixo do da história: crédito mais barato empurra",
    down: "Acima do da história: crédito mais caro freia",
    neutral: "Igual ao da história",
  },
  stocks: {
    label: "Bolsa",
    up: "Acima da história: empresas investem mais",
    down: "Abaixo da história: empresas investem menos",
    neutral: "Igual à da história",
  },
  works: {
    label: "Obras e custeio",
    up: "O gasto com obras e custeio aquece a economia",
    down: "O corte de obras e custeio esfria a economia",
    neutral: "Sem obras nem custeio a mais ou a menos",
  },
  impulse: {
    label: "Impulso fiscal",
    up: "O governo passou a gastar mais ou cobrar menos em 12 meses",
    down: "O governo apertou as contas em 12 meses",
    neutral: "As contas do governo no mesmo patamar de 12 meses atrás",
    metric: FISCAL_IMPULSE,
  },
  inflation: {
    label: "Freio da inflação",
    up: "A inflação está abaixo do que a história teve",
    down: "Inflação acima de 12% ao ano e acima da história: tira crescimento",
    neutral: "Inflação no mesmo patamar da história, ou abaixo de 12%",
    metric: INFLATION_BRAKE,
  },
  crowding_out: {
    label: "Crédito encarecido",
    up: "Prêmio de risco abaixo da história: crédito mais barato empurra",
    down: "Prêmio de risco acima da história: o crédito fica mais caro e freia",
    neutral: "Prêmio de risco igual ao da história",
    metric: CROWDING_OUT,
  },
};

/** O que a partida somou ao crescimento da história, parcela por parcela, com o motivo de cada uma. */
export function growthLines(parts: GrowthParts): GrowthLine[] {
  return (["real_rate", "stocks", "works", "impulse", "inflation", "crowding_out"] as const).map((key) => {
    const text = GROWTH_PARTS[key];
    const part = Number(parts[key]);
    const tone = Math.abs(part) < 0.0005 ? "neutral" : part > 0 ? "up" : "down";
    return { key, label: text.label, detail: text[tone], value: signedPoints(part), tone, metric: text.metric ?? null };
  });
}

const DAYS_PER_MONTH = 30.4375;
const DAY_MS = 86_400_000;

/** O quanto cada efeito soma à inflação em `time`, em pontos de IPCA: a curva da medida no mês que já correu desde que ela valeu. */
export function effectShares(
  effects: readonly EconomyEffect[],
  time: number,
): { kind: EconomyEffect["kind"]; label: string; points: number }[] {
  return effects
    .map((effect) => {
      const month = Math.floor((time - parseLocalDate(effect.effective).getTime()) / DAY_MS / DAYS_PER_MONTH);
      const points = month < 0 ? 0 : Number(effect.curve[month] ?? 0);
      return { kind: effect.kind, label: effectLabel(effect), points };
    })
    .filter((share) => Math.abs(share.points) >= 0.005)
    .sort((a, b) => Math.abs(b.points) - Math.abs(a.points));
}

/** O nome curto do efeito: o tipo da medida, sem o "de A para B". */
const effectLabel = (effect: Pick<EconomyEffect, "kind">) =>
  isSpending(effect.kind) ? SPENDING_LABEL[effect.kind] : effect.kind;

const SHOWN_POINTS = new Intl.NumberFormat("en-US", { maximumFractionDigits: 2, useGrouping: false });

/** Os pontos com as duas casas com que a tela os mostra. */
const shownPoints = (value: number) => Number(SHOWN_POINTS.format(value));

/** A soma das parcelas como a tela as mostra: o total é igual à soma do que está escrito. */
const sumShownPoints = (values: readonly number[]) =>
  values.reduce((sum, value) => sum + Math.round(shownPoints(value) * 100), 0) / 100;

/** A soma de um campo dos efeitos ativos, de medidas ou de ligações (pontos de IPCA ou de SELIC). */
export const sumEffects = (
  effects: readonly Pick<EconomyEffect, "inflation" | "selic">[],
  key: "inflation" | "selic",
) => sumShownPoints(effects.map((effect) => Number(effect[key])));

const SHOWN_PERCENT = new Intl.NumberFormat("en-US", { maximumFractionDigits: 1, useGrouping: false });

/** A soma da bolsa dos efeitos ativos (fração), com cada parcela na casa que a tela mostra. */
export const sumStocks = (effects: readonly Pick<EconomyEffect, "stocks">[]) =>
  effects.reduce((sum, effect) => sum + Math.round(Number(SHOWN_PERCENT.format(Number(effect.stocks) * 100)) * 10), 0) /
  1000;

/** A métrica de cada ligação: o rótulo, a dica e o formato do desvio contra a história. */
export const LINK_METRIC: Record<EconomyLinkEffect["link"], MetricInfo> = {
  PHILLIPS,
  FISCAL_RISK,
  DOLLAR: DOLLAR_LINK,
  GDP: GDP_GAP,
  REAL_RATE: REAL_RATE_GAP,
  SELIC: GOVERNMENT_SELIC,
  INFLATION_BRAKE,
  CROWDING_OUT,
  CONSUMPTION_TAX,
  CORPORATE_TAX,
  PAYROLL_TAX,
  STATE_COMPANIES,
};

/** As ligações que mexem em algo hoje: as outras somam menos que a última casa mostrada. */
export const activeLinks = (links: readonly EconomyLinkEffect[]) =>
  links.filter(
    (link) =>
      Math.abs(Number(link.inflation)) >= 0.005 ||
      Math.abs(Number(link.stocks)) >= 0.0005 ||
      Math.abs(Number(link.growth)) >= 0.0005 ||
      Math.abs(Number(link.unemployment)) >= 0.0001,
  );

type DollarParts = EconomyPanel["dollar_parts"];

export type DollarLine = {
  key: keyof typeof DOLLAR_PARTS;
  label: string;
  detail: string;
  /** Reais a mais ou a menos no dólar, com sinal */
  value: string;
  tone: "up" | "down" | "neutral";
  metric: MetricInfo;
};

/** Os textos de uma parcela do dólar: o que ela é quando o encarece, quando o barateia e quando não mexe. */
type DollarPartText = { label: string; up: string; down: string; neutral: string; metric: MetricInfo };

const DOLLAR_PARTS: Record<"premium" | "real_rate", DollarPartText> = {
  premium: {
    label: "Prêmio de risco",
    up: "Acima da história: o investidor de fora foge e o dólar sobe",
    down: "Abaixo da história: o real atrai e o dólar cai",
    neutral: "Igual ao da história",
    metric: DOLLAR_PREMIUM,
  },
  real_rate: {
    label: "Juro real",
    up: "Abaixo da história: o juro paga menos e o dólar sobe",
    down: "Acima da história: o dinheiro de fora vem atrás do juro e o dólar cai",
    neutral: "Igual ao da história",
    metric: DOLLAR_REAL_RATE,
  },
};

const signedMoney = (value: number) => (value > 0 ? `+${displaySignedMoney(value)}` : displaySignedMoney(value));

/** O que a partida somou ao dólar da história, parcela por parcela, com o motivo de cada uma. */
export function dollarLines(parts: DollarParts): DollarLine[] {
  return (["premium", "real_rate"] as const).map((key) => {
    const text = DOLLAR_PARTS[key];
    const part = Number(parts[key]);
    const tone = Math.abs(part) < 0.005 ? "neutral" : part > 0 ? "up" : "down";
    return { key, label: text.label, detail: text[tone], value: signedMoney(part), tone, metric: text.metric };
  });
}

/** A SELIC é do governo quando a ligação dela aparece: só existe com a taxa decidida no Copom. */
export const selicByGovernment = (links: readonly EconomyLinkEffect[]) => links.some((link) => link.link === "SELIC");

/** O que o cartão do Banco Central lê: quem decide a SELIC, a de hoje e a da história. */
export function centralBankState(links: readonly EconomyLinkEffect[] | null, today: EconomyPoint) {
  return {
    by_government: selicByGovernment(links ?? []),
    selic: today.selic,
    history_selic: today.stored_selic ?? today.selic,
  };
}

export type InflationPart = { key: string; label: string; points: number };

/** O IPCA de hoje aberto por tipo de medida e por ligação: o que cada um soma ou tira, do maior ao menor. */
export function inflationBreakdown(
  effects: readonly EconomyEffect[],
  links: readonly EconomyLinkEffect[] = [],
): InflationPart[] {
  const byKind = new Map<EconomyEffect["kind"], number>();
  for (const effect of effects) {
    byKind.set(effect.kind, sumShownPoints([byKind.get(effect.kind) ?? 0, Number(effect.inflation)]));
  }
  const measures = [...byKind].map(([kind, points]) => ({ key: kind, label: effectLabel({ kind }), points }));
  const fromLinks = links.map((link) => ({
    key: link.link,
    label: LINK_METRIC[link.link].label,
    points: shownPoints(Number(link.inflation)),
  }));
  return [...measures, ...fromLinks].filter((part) => part.points !== 0).sort((a, b) => b.points - a.points);
}

export type InflationPressure = { history: number; parts: InflationPart[]; total: number };

/** O IPCA com a pressão de hoje valendo o ano inteiro: o da história mais tudo o que soma e o que tira. */
export function inflationPressure(
  history: number,
  effects: readonly EconomyEffect[],
  links: readonly EconomyLinkEffect[] = [],
): InflationPressure {
  const shownHistory = shownPoints(history);
  const parts = inflationBreakdown(effects, links);
  return { history: shownHistory, parts, total: sumShownPoints([shownHistory, ...parts.map((part) => part.points)]) };
}

/** O quanto o governo mexe numa série hoje, em pontos: a partida menos a história; nulo sem a expansão Governo. */
export function governmentShift(value: string, stored: string | null): number | null {
  if (stored === null) return null;
  return (Number(value) - Number(stored)) * 100;
}

/** O quanto a bolsa anda por causa do governo: o Ibovespa da partida contra o da história (−0.039 = 3,9% abaixo). */
export function stocksEffect(point: EconomyPoint): number | null {
  if (point.ibovespa === null || point.stored_ibovespa === null || Number(point.stored_ibovespa) === 0) return null;
  return Number(point.ibovespa) / Number(point.stored_ibovespa) - 1;
}
