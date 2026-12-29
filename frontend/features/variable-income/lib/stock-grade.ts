import type { StockGrade } from "@/types";

const wholePercent = (fraction: string | number) => `${Math.round(Number(fraction) * 100)}%`;

/**
 * A leitura da nota de uma ação em uma frase, com os dois números da conta:
 * "A ação oscila 30% ao ano e está 15% abaixo do pico de 12 meses: 30 + 15 = 45, nota A."
 */
export function gradeReading(stock: Pick<StockGrade, "grade" | "volatility" | "drawdown">) {
  const { grade, volatility, drawdown } = stock;
  if (grade === null || volatility === null || drawdown === null) return null;
  const points = Math.round(Number(volatility) * 100);
  const fall = Math.round(Number(drawdown) * 100);
  const where = fall === 0 ? "está no pico de 12 meses" : `está ${wholePercent(drawdown)} abaixo do pico de 12 meses`;
  return `A ação oscila ${wholePercent(volatility)} ao ano e ${where}: ${points} + ${fall} = ${points + fall}, nota ${grade}.`;
}
