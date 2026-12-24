// A linha do tempo de "Aplicar em renda fixa": os trechos da animação e o passo do texto de cada um.

/** Dias corridos que o relógio do título conta no primeiro resgate. */
export const EARLY_CLOCK_DAYS = 10;
/** Meses do ano de aplicação que o relógio percorre no segundo resgate: de março a março. */
export const LATE_CLOCK_MONTHS = 13;

/** A lista de ofertas, com a taxa e o prazo do título do exemplo em destaque. */
export const LIST = 0;
/** Clique em Investir na linha do título. */
export const OPEN = 1;
/** Clique no campo de valor e digitação dos R$ 5.000. */
export const AMOUNT = 2;
/** Clique em Investir na boleta. */
export const INVEST = 3;
/** O relógio do título: o trecho `EARLY_CLOCK + n` mostra o dia n, de 0 a 10. */
export const EARLY_CLOCK = 4;
/** Dez dias depois: o valor do resgate de tudo é digitado. */
export const EARLY_FIELD = EARLY_CLOCK + EARLY_CLOCK_DAYS + 1;
/** Dez dias depois: o IOF e o IR do resgate. */
export const EARLY_TAXES = EARLY_FIELD + 1;
/** O relógio vira um ano: o trecho `LATE_CLOCK` mostra o dia 10 e `LATE_CLOCK + n`, o fim do n-ésimo mês. */
export const LATE_CLOCK = EARLY_TAXES + 1;
/** Um ano depois: o valor do resgate de tudo é digitado. */
export const LATE_FIELD = LATE_CLOCK + LATE_CLOCK_MONTHS + 1;
/** Um ano depois: o IOF zerado e o IR menor. */
export const LATE_TAXES = LATE_FIELD + 1;
/** Clique em Resgatar tudo. */
export const CASHOUT = LATE_TAXES + 1;
/** A conta do resgate, peça por peça: quanto o título valia. */
export const DONE_VALUE = CASHOUT + 1;
/** O imposto que sai dele. */
export const DONE_TAX = DONE_VALUE + 1;
/** O que caiu no caixa, na confirmação. */
export const DONE_CASH = DONE_TAX + 1;

const seconds = (value: number) => Math.round(value * 100) / 100;

const EARLY_CLOCK_START = 11;
const EARLY_CLOCK_EVERY = 0.4;
const LATE_CLOCK_START = 22.4;
const LATE_CLOCK_EVERY = 0.3;

/** Quando cada trecho entra e a que passo do texto pertence. */
export const APPLY_TIMELINE = [
  { start: 0, step: 0 },
  { start: 2.8, step: 1 },
  { start: 5.4, step: 1 },
  { start: 8.8, step: 1 },
  ...Array.from({ length: EARLY_CLOCK_DAYS + 1 }, (_, day) => ({
    start: seconds(EARLY_CLOCK_START + day * EARLY_CLOCK_EVERY),
    step: 2,
  })),
  { start: 16.4, step: 2 },
  { start: 19.6, step: 2 },
  ...Array.from({ length: LATE_CLOCK_MONTHS + 1 }, (_, month) => ({
    start: seconds(LATE_CLOCK_START + month * LATE_CLOCK_EVERY),
    step: 3,
  })),
  { start: 28, step: 3 },
  { start: 31.2, step: 3 },
  { start: 34.2, step: 4 },
  { start: 36.6, step: 4 },
  { start: 39.2, step: 4 },
  { start: 41.8, step: 4 },
];
