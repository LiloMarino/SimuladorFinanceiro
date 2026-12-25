/** Contas dos exemplos de opções e futuros: a cena e os testes leem os mesmos números. */

/** O que a opção paga por ação no vencimento: a call, o que passou do preço combinado; a put, o que faltou para ele. */
export const callPays = (price: number, strike: number) => Math.max(0, price - strike);
export const putPays = (price: number, strike: number) => Math.max(0, strike - price);

// Opções: call e put

export const OPTION_EXAMPLE = {
  size: 100,
  price: 25,
  call: { strike: 27, premium: 0.8 },
  put: { strike: 23, premium: 0.6 },
} as const;

/** Os preços até hoje. */
export const OPTION_HISTORY = [24.3, 24.8, 24.5, 25.2, 24.9, 25.5, 25.3, 25.6, 25] as const;

/** Os três finais, de hoje ao vencimento: acima da call, entre os dois preços e abaixo da put. */
export const OPTION_PATHS = {
  above: [25.6, 25.2, 26.1, 26.8, 26.4, 27.5, 28.4, 28, 29.1, 29.9, 30.3, 31],
  between: [24.6, 25.1, 25.9, 26.5, 26.2, 26.7, 26.3, 25.6, 25.2, 25.8, 25.5, 26],
  below: [24.7, 25.3, 24.6, 23.9, 24.2, 23, 21.8, 22.1, 20.7, 19.6, 19.1, 18],
} as const;

const { call: CALL, put: PUT, size: OPTION_SIZE } = OPTION_EXAMPLE;

/** O resultado de quem comprou 100 opções, no vencimento, com a ação nesse preço. */
export const callResult = (price: number) => (callPays(price, CALL.strike) - CALL.premium) * OPTION_SIZE;
export const putResult = (price: number) => (putPays(price, PUT.strike) - PUT.premium) * OPTION_SIZE;

// Proteger as ações com uma put

export const HEDGE_EXAMPLE = { size: 100, price: 40, strike: 38, premium: 1 } as const;

/** Os preços até hoje. */
export const HEDGE_HISTORY = [38.9, 39.6, 39.1, 40.2, 39.7, 40.6, 40.1, 40.7, 40] as const;

/** Os dois finais: os preços depois de hoje até o vencimento, com o mesmo número de pontos. */
export const HEDGE_PATHS = {
  fall: [40.5, 39.9, 40.2, 39.1, 38.6, 38.9, 37.6, 36.4, 36.9, 35.2, 34.1, 34.6, 32.9, 31.6, 31.9, 30],
  rise: [39.6, 40.3, 40.1, 41, 41.7, 41.2, 42.1, 42.9, 42.5, 43.4, 43.1, 44, 44.8, 44.3, 45.3, 46],
} as const;

/**
 * O resultado no vencimento com a ação nesse preço. `without` é o das ações sozinhas; `kept`, a parte da variação que
 * continua com o jogador depois do que a put paga; `withPut` desconta dela o prêmio (`cost`), que sai em qualquer final.
 */
export function hedgeOutcome(last: number) {
  const { size, price, strike, premium } = HEDGE_EXAMPLE;
  const cost = premium * size;
  const without = (last - price) * size;
  const paid = putPays(last, strike) * size;
  const kept = without + paid;
  return { cost, without, paid, kept, withPut: kept - cost };
}

// Vender opções

export const WRITE_EXAMPLE = { size: 100, price: 40, strike: 42, premium: 1 } as const;

export const WRITE_HISTORY = [39.2, 39.7, 39.4, 40.1, 39.8, 40.5, 40.3, 40.6, 40] as const;

/** Os finais da venda da call, de hoje ao vencimento: abaixo do preço combinado, acima dele e a continuação da alta. */
export const WRITE_PATHS = {
  calm: [39.6, 40.2, 39.8, 40.7, 40.3, 41.1, 41.6, 41, 40.6, 41.2, 40.8, 41.5],
  rise: [40.6, 40.2, 41.1, 41.8, 41.4, 42.6, 43.5, 43, 44.4, 45.9, 46.7, 48],
  surge: [41, 42.6, 42.1, 44.3, 46.9, 46.2, 49.4, 51.8, 51, 54.7, 57.4, 60],
} as const;

/** O resultado de quem vendeu a call sem ter as ações, e o de quem as tinha. */
export const nakedResult = (price: number) =>
  (WRITE_EXAMPLE.premium - callPays(price, WRITE_EXAMPLE.strike)) * WRITE_EXAMPLE.size;
export const coveredResult = (price: number) => nakedResult(price) + (price - WRITE_EXAMPLE.price) * WRITE_EXAMPLE.size;

// Futuro: o acerto de cada dia

/** Um contrato do mini-índice, com 15% do valor em garantia, e o quanto o índice andou em cada dia. */
export const FUTURE_EXAMPLE = {
  points: 130_000,
  pointValue: 0.2,
  guaranteeRate: 0.15,
  cash: 7_500,
  moves: [1_000, -1_500, -800],
  /** Quanto o índice anda no exemplo da aposta e no da proteção. */
  bet: 0.06,
  hedge: 0.09,
} as const;

export const FUTURE_VALUE = FUTURE_EXAMPLE.points * FUTURE_EXAMPLE.pointValue;
export const FUTURE_GUARANTEE = FUTURE_VALUE * FUTURE_EXAMPLE.guaranteeRate;

/** O acerto de cada dia, em reais: os pontos do dia vezes o valor do ponto. */
export const FUTURE_DAILY = FUTURE_EXAMPLE.moves.map((move) => move * FUTURE_EXAMPLE.pointValue);

/** O índice no fechamento de cada dia, a partir do preço da compra. */
export const FUTURE_CLOSES = FUTURE_EXAMPLE.moves.reduce<number[]>(
  (closes, move) => [...closes, closes.at(-1)! + move],
  [FUTURE_EXAMPLE.points],
);

/** Os pontos e os reais que um movimento do índice (0,06 = 6%) vale em um contrato. */
export const futurePoints = (move: number) => Math.round(FUTURE_EXAMPLE.points * move);
export const futureResult = (move: number) => futurePoints(move) * FUTURE_EXAMPLE.pointValue;
