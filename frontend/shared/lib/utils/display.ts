/**
 * display.ts
 * ------------
 * Funções de exibição (display*) — recebem valores já processados e retornam
 * strings prontas para serem mostradas na UI (ex: "R$ 1.200,00").
 *
 * Dinheiro, quantidades e taxas da API chegam como string decimal ("1234.567891")
 * e são formatados direto pelo Intl, que trata a string como decimal exato. Preços
 * de ação chegam como number, porque a própria fonte deles é float.
 */

import { differenceInCalendarMonths } from "date-fns";
import type { RateIndex } from "@/types";

type Numeric = string | number;

const MONEY_FORMAT = new Intl.NumberFormat("pt-BR", {
  style: "currency",
  currency: "BRL",
  minimumFractionDigits: 2,
});

const DOLLAR_FORMAT = new Intl.NumberFormat("pt-BR", {
  style: "currency",
  currency: "USD",
  minimumFractionDigits: 2,
});

const MONEY_COMPACT_FORMAT = new Intl.NumberFormat("pt-BR", {
  style: "currency",
  currency: "BRL",
  notation: "compact",
  // Sem o mínimo declarado, o número redondo sai "1 mi" ou "1,0 mi" conforme a versão do motor
  minimumFractionDigits: 0,
  maximumFractionDigits: 1,
});

const MONEY_COMPACT_WHOLE_FORMAT = new Intl.NumberFormat("pt-BR", {
  style: "currency",
  currency: "BRL",
  notation: "compact",
  minimumFractionDigits: 0,
  maximumFractionDigits: 0,
});

const MONEY_COMPACT_PRICE_FORMAT = new Intl.NumberFormat("pt-BR", {
  style: "currency",
  currency: "BRL",
  notation: "compact",
  minimumFractionDigits: 0,
  maximumFractionDigits: 1,
});

const MONEY_WHOLE_FORMAT = new Intl.NumberFormat("pt-BR", {
  style: "currency",
  currency: "BRL",
  maximumFractionDigits: 0,
});

/** Reais inteiros, sem centavos ("R$ 930.200"), para totais que o jogador lê de relance. */
export function displayMoneyWhole(value: Numeric) {
  return MONEY_WHOLE_FORMAT.format(value as Intl.StringNumericLiteral | number);
}

export function displayMoney(value: Numeric) {
  return MONEY_FORMAT.format(value as Intl.StringNumericLiteral | number);
}

/** Ganho ou perda com sinal ("+R$ 824,00", "−R$ 976,00"); com `whole`, em reais inteiros. */
export function displayResult(value: Numeric, { whole = false }: { whole?: boolean } = {}) {
  const amount = Number(value);
  const sign = amount > 0 ? "+" : amount < 0 ? "−" : "";
  return `${sign}${whole ? displayMoneyWhole(Math.abs(amount)) : displayMoney(Math.abs(amount))}`;
}

/** Dólares ("US$ 1.978,00"), o saldo da conta em dólar. */
export function displayDollars(value: Numeric) {
  return DOLLAR_FORMAT.format(value as Intl.StringNumericLiteral | number);
}

/** Reais com o sinal de menos tipográfico para negativos ("−R$ 2.340,00"), como as telas de saldo. */
export function displaySignedMoney(value: Numeric) {
  const amount = Number(value);
  return `${amount < 0 ? "−" : ""}${displayMoney(Math.abs(amount))}`;
}

export function displayMoneyCompact(value: Numeric): string {
  return MONEY_COMPACT_FORMAT.format(value as Intl.StringNumericLiteral | number);
}

// A partir deste valor o preço de um ativo sai curto, para caber na coluna da tabela
const SHORT_PRICE_FROM = 10_000;

/** Preço de ativo: completo abaixo de R$ 10.000 ("R$ 9.850,00") e curto a partir dele ("R$ 342,2 mil"). */
export function displayPrice(value: Numeric) {
  return Number(value) >= SHORT_PRICE_FROM
    ? MONEY_COMPACT_PRICE_FORMAT.format(value as Intl.StringNumericLiteral | number)
    : displayMoney(value);
}

/** Ponta de uma faixa de preços: completa abaixo de R$ 10.000 e, a partir dele, curta e sem casa decimal ("R$ 330 mil"). */
export function displayPriceShort(value: Numeric) {
  return Number(value) >= SHORT_PRICE_FROM
    ? MONEY_COMPACT_WHOLE_FORMAT.format(value as Intl.StringNumericLiteral | number)
    : displayMoney(value);
}

const LARGE_MONEY_FORMAT = new Intl.NumberFormat("pt-BR", { maximumSignificantDigits: 3 });
const LARGE_MONEY_UNITS = [
  { from: 1e12, suffix: "tri" },
  { from: 1e9, suffix: "bi" },
  { from: 1e6, suffix: "mi" },
] as const;

/** Reais na escala do orçamento do país, com 3 algarismos e o menos tipográfico (5.76e12 → "R$ 5,76 tri", −2.72e10 → "−R$ 27,2 bi"). */
export function displayMoneyLarge(value: Numeric) {
  const amount = Number(value);
  const magnitude = Math.abs(amount);
  const sign = amount < 0 ? "−" : "";
  if (magnitude < 1e6) return `${sign}${displayMoneyWhole(magnitude)}`;
  // A unidade sai do valor já arredondado: 999,6 milhões são "R$ 1 bi"
  const rounded = Number(magnitude.toPrecision(3));
  const unit = LARGE_MONEY_UNITS.find(({ from }) => rounded >= from)!;
  return `${sign}R$ ${LARGE_MONEY_FORMAT.format(rounded / unit.from)} ${unit.suffix}`;
}

/** Reais com centavos até a casa dos milhões; de 100 milhões para cima, na escala curta ("R$ 665,7 mi"). */
export function displayMoneyScaled(value: Numeric) {
  return Math.abs(Number(value)) >= 100_000_000 ? displayMoneyLarge(value) : displayMoney(value);
}

/** "+R$ 6.682,67" ou "−R$ 2.416,42": o sinal sempre aparece, para ganho e perda. */
export function displayGain(value: Numeric) {
  const amount = Number(value);
  return `${amount < 0 ? "−" : "+"}${displayMoneyScaled(Math.abs(amount))}`;
}

/** A fração como percentual (0.1234 → "12,34%"); com `trim`, as casas aparecem só quando há (0.4 → "40%", 0.0025 → "0,25%"). */
export function displayPercent(value: Numeric, digits = 2, { trim = false }: { trim?: boolean } = {}) {
  return new Intl.NumberFormat("pt-BR", {
    style: "percent",
    minimumFractionDigits: trim ? 0 : digits,
    maximumFractionDigits: digits,
  }).format(value as Intl.StringNumericLiteral | number);
}

/** Diferença em pontos percentuais com sinal (0.041 → "+4,10 p.p."); com `typographicMinus`, o negativo leva o "−" (−0.041 → "−4,10 p.p."). */
export function displayPercentagePoints(
  fraction: Numeric,
  digits = 2,
  { typographicMinus = false }: { typographicMinus?: boolean } = {},
) {
  const points = new Intl.NumberFormat("pt-BR", {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
    signDisplay: "exceptZero",
  }).format(Number(fraction) * 100);
  return `${typographicMinus ? points.replace("-", "−") : points} p.p.`;
}

/** Percentual com sinal explícito (0.0141 → "+1,41%"), para variações. */
export function displaySignedPercent(value: Numeric, digits = 2) {
  return new Intl.NumberFormat("pt-BR", {
    style: "percent",
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
    signDisplay: "exceptZero",
  }).format(value as Intl.StringNumericLiteral | number);
}

/** Número curto com sufixo pt-BR (48200000 → "48,2 mi"), para volumes. */
export function displayCompactNumber(value: Numeric) {
  return new Intl.NumberFormat("pt-BR", { notation: "compact", maximumFractionDigits: 1 }).format(
    value as Intl.StringNumericLiteral | number,
  );
}

/** Valor na forma curta, sem o "R$" ("600", "1,2 mil", "12 mil", "3,4 mi"), para eixos e colunas estreitas. */
export function displayCompactAmount(value: Numeric) {
  return new Intl.NumberFormat("pt-BR", { notation: "compact" }).format(value as Intl.StringNumericLiteral | number);
}

/** Número com casas fixas, lido da string decimal ("0.5432" → "0,54"). */
export function displayNumber(value: Numeric, digits = 2) {
  return new Intl.NumberFormat("pt-BR", {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  }).format(value as Intl.StringNumericLiteral | number);
}

/** Número com sinal explícito e casas fixas (0.3 → "+0,30"), para notas e votos. */
export function displaySignedNumber(value: Numeric, digits = 2) {
  return new Intl.NumberFormat("pt-BR", {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
    signDisplay: "exceptZero",
  }).format(value as Intl.StringNumericLiteral | number);
}

const QUANTITY_FORMAT = new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 8 });

/** Quantidade de ativo lida da string decimal, sem zeros à direita ("0.50000000" → "0,5", "10.00000000" → "10"). */
export function displayQuantity(value: string) {
  return QUANTITY_FORMAT.format(value as Intl.StringNumericLiteral);
}

/** Número em pt-BR, sem separador de milhar (0.02 → "0,02"). */
export function displayDecimal(value: number) {
  return new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 6, useGrouping: false }).format(value);
}

/** Valor em reais com 2 casas, sem separador de milhar ("1234.56"), truncado. */
export function toCentsString(value: string) {
  return new Intl.NumberFormat("en-US", {
    useGrouping: false,
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
    roundingMode: "trunc",
  }).format(value as Intl.StringNumericLiteral);
}

/** Valor negativo? Lê o sinal direto da string decimal. */
export function isLoss(value: string) {
  return value.trim().startsWith("-");
}

/** O indexador como o jogador lê: a chave "SELIC" aparece como "Selic"; os demais valem como vêm. */
export function displayRateIndex(rateIndex: RateIndex) {
  return rateIndex === "SELIC" ? "Selic" : rateIndex;
}

/** Taxa do título como o mercado escreve: "110,00% do CDI", "IPCA + 6,00%", "12,00% a.a.", "100,00% do juro americano". */
export function displayRateLabel(rateIndex: RateIndex, interestRate: string) {
  switch (rateIndex) {
    case "CDI":
      return `${displayPercent(interestRate)} do CDI`;
    case "IPCA":
      return `IPCA + ${displayPercent(interestRate)}`;
    case "SELIC":
      return `Selic + ${displayPercent(interestRate)}`;
    case "Prefixado":
      return `${displayPercent(interestRate)} a.a.`;
    case "Fed Funds":
      return `${displayPercent(interestRate)} do juro americano`;
  }
}

/** "2020-01-02" como meia-noite local: `new Date` leria UTC e voltaria um dia no Brasil. */
export function parseLocalDate(isoDate: string): Date {
  const [year = 0, month = 1, day = 1] = isoDate.split("-").map(Number);
  return new Date(year, month - 1, day);
}

export function displayDate(date: Date | string) {
  const d = typeof date === "string" ? new Date(date) : date;

  return new Intl.DateTimeFormat("pt-BR", {
    day: "2-digit",
    month: "2-digit",
    year: "numeric",
  }).format(d);
}

/** "em 2 anos", "em 8 meses": quanto falta para o vencimento, contado da data da simulação. */
export function timeToMaturity(maturity: string, today: string) {
  const months = differenceInCalendarMonths(parseLocalDate(maturity), parseLocalDate(today));
  if (months >= 12) {
    const years = Math.floor(months / 12);
    return `em ${years} ${years === 1 ? "ano" : "anos"}`;
  }
  return months > 0 ? `em ${months} ${months === 1 ? "mês" : "meses"}` : "este mês";
}

/** "2020-01-02" exibido como data local, sem o recuo de um dia do fuso. */
export const displayIsoDate = (isoDate: string) => displayDate(parseLocalDate(isoDate));

/** "2023-03-14" → "14 mar 2023", a data curta do topo. */
export function displayShortDate(date: Date | string) {
  const parts = new Intl.DateTimeFormat("pt-BR", { day: "2-digit", month: "short", year: "numeric" }).formatToParts(
    typeof date === "string" ? parseLocalDate(date) : date,
  );
  const part = (type: Intl.DateTimeFormatPartTypes) => parts.find((p) => p.type === type)?.value.replace(".", "") ?? "";
  return `${part("day")} ${part("month")} ${part("year")}`;
}

/** "2023-03-14" → "terça-feira, 14 de março de 2023", a data por extenso do cabeçalho do jornal. */
export function displayWeekdayDate(isoDate: string) {
  return new Intl.DateTimeFormat("pt-BR", { weekday: "long", day: "numeric", month: "long", year: "numeric" }).format(
    parseLocalDate(isoDate),
  );
}

/** "2023-03-14" → "14 mar", a data curta sem o ano, para vencimentos próximos. */
export function displayDayMonth(isoDate: string) {
  const parts = new Intl.DateTimeFormat("pt-BR", { day: "2-digit", month: "short" }).formatToParts(
    parseLocalDate(isoDate),
  );
  const part = (type: Intl.DateTimeFormatPartTypes) => parts.find((p) => p.type === type)?.value.replace(".", "") ?? "";
  return `${part("day")} ${part("month")}`;
}

/** "2023-03-14" → "14/03", o dia e o mês numéricos dos prazos das ofertas. */
export function displayNumericDayMonth(isoDate: string) {
  return new Intl.DateTimeFormat("pt-BR", { day: "2-digit", month: "2-digit" }).format(parseLocalDate(isoDate));
}

/** "2023-03-14" → "mar/2023", o período compacto de listas. */
export function displayMonthSlashYear(isoDate: string) {
  const d = parseLocalDate(isoDate);
  const month = new Intl.DateTimeFormat("pt-BR", { month: "short" }).format(d).replace(".", "");
  return `${month}/${d.getFullYear()}`;
}

/** "2022-04-01" → "abr/22", o mês curto de eixos e legendas. */
export function displayShortMonthYear(value: Date | string) {
  const d = typeof value === "string" ? parseLocalDate(value) : value;
  const month = new Intl.DateTimeFormat("pt-BR", { month: "short" }).format(d).replace(".", "");
  return `${month}/${String(d.getFullYear()).slice(-2)}`;
}

/** "2024-03-14" → "março"; com `monthsAhead`, o mês seguinte ("abril"). */
export function displayMonthName(isoDate: string, monthsAhead = 0) {
  const d = parseLocalDate(isoDate);
  d.setMonth(d.getMonth() + monthsAhead, 1);
  return new Intl.DateTimeFormat("pt-BR", { month: "long" }).format(d);
}

/** Só o mês curto ("abr"), para colunas em que o ano aparece uma vez. */
export function displayMonthShort(isoDate: string) {
  return new Intl.DateTimeFormat("pt-BR", { month: "short" }).format(parseLocalDate(isoDate)).replace(".", "");
}

/** "2014-01-02" → "jan 2014", o mês e o ano de uma data. */
export function displayMonthYear(isoDate: string) {
  return `${displayMonthShort(isoDate)} ${parseLocalDate(isoDate).getFullYear()}`;
}

/** "2026-12-31" → "dezembro de 2026". */
export function displayMonthNameYear(isoDate: string) {
  return `${displayMonthName(isoDate)} de ${parseLocalDate(isoDate).getFullYear()}`;
}

/** ["Ana", "Bia", "Lilo"] → "Ana, Bia e Lilo". */
export function displayList(items: string[]) {
  return new Intl.ListFormat("pt-BR", { style: "long", type: "conjunction" }).format(items);
}

/** Tempo em ms legível: "2,5 ms", "38 ms", "11,8 s", "1 min 31 s", "2 h 14 min". */
export function displayDuration(ms: number) {
  if (ms < 10) return `${new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 1 }).format(ms)} ms`;
  if (ms < 1000) return `${Math.round(ms)} ms`;
  const seconds = ms / 1000;
  if (seconds < 60) return `${new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 1 }).format(seconds)} s`;
  const minutes = Math.floor(seconds / 60);
  if (minutes < 60) return `${minutes} min ${String(Math.floor(seconds % 60)).padStart(2, "0")} s`;
  return `${Math.floor(minutes / 60)} h ${String(minutes % 60).padStart(2, "0")} min`;
}

/** Tamanho em bytes legível: "80 B", "5,2 KB", "120 KB", "1,55 MB". */
export function displayBytes(bytes: number) {
  if (bytes >= 1_000_000) {
    return `${new Intl.NumberFormat("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 }).format(bytes / 1_000_000)} MB`;
  }
  if (bytes >= 100) {
    const kb = bytes / 1000;
    return `${new Intl.NumberFormat("pt-BR", { maximumFractionDigits: kb < 100 ? 1 : 0 }).format(kb)} KB`;
  }
  return `${Math.round(bytes)} B`;
}
