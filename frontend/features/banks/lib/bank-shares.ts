/** O preço de cada ação nova num aporte de `amount`, ao centavo acima, como o servidor cobra. */
export function contributionPrice(base: string, step: string, amount: number): number {
  const cents = (Number(base) + Number(step) * amount) * 100;
  return Math.ceil(cents - 1e-6) / 100;
}
