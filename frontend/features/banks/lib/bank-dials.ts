/** Um trecho de um controle de risco: de `from` até `to`, a cor e o que ficar ali quer dizer. */
export type DialZone = {
  from: number;
  to: number;
  className: string;
  phrase: string;
  /** O valor igual a `to` ainda é deste trecho */
  includesEnd?: boolean;
};

/** O juro do banco, em pontos ao ano sobre o de mercado. */
export const PRICE_ZONES: readonly DialZone[] = [
  { from: -2, to: -0.5, className: "bg-chart-3", phrase: "Barato: muita gente pede, e cada empréstimo rende pouco." },
  {
    from: -0.5,
    to: 0.5,
    className: "bg-success",
    phrase: "Perto do mercado: procura normal e margem normal.",
    includesEnd: true,
  },
  { from: 0.5, to: 2, className: "bg-destructive", phrase: "Caro: cada empréstimo rende mais, e pouca gente pede." },
];

/** A Basileia alvo, em %. */
export const BASEL_ZONES: readonly DialZone[] = [
  { from: 10.5, to: 12.5, className: "bg-destructive", phrase: "No limite: um mês de calote já trava o banco." },
  { from: 12.5, to: 14.5, className: "bg-chart-3", phrase: "Apertada: aguenta um mês ruim, não uma recessão." },
  { from: 14.5, to: 19, className: "bg-success", phrase: "Equilibrada: empresta bem e aguenta uma recessão leve." },
  { from: 19, to: 25, className: "bg-risk-base", phrase: "Folgada: mais segura, mas com dinheiro parado." },
];

/** O caixa guardado, em % do CDB de liquidez diária. */
export const CASH_ZONES: readonly DialZone[] = [
  { from: 0, to: 15, className: "bg-destructive", phrase: "Quase nada: uma onda de saques esvazia o caixa." },
  { from: 15, to: 30, className: "bg-chart-3", phrase: "Pouco: aguenta os saques de um mês normal." },
  { from: 30, to: 50, className: "bg-success", phrase: "Equilibrado: aguenta uma onda de saques." },
  { from: 50, to: 100, className: "bg-risk-base", phrase: "Muito: seguro, mas parado rende só a SELIC." },
];

/** Em que trecho o valor cai; o que passa do fim é do último. */
export function zoneIndex(zones: readonly DialZone[], value: number): number {
  const index = zones.findIndex((zone) => value < zone.to || (zone.includesEnd === true && value === zone.to));
  return index === -1 ? zones.length - 1 : index;
}

/** O juro do banco como o controle mostra: "igual ao mercado" ou "+0,5 pt". */
export function adjustmentText(points: number): string {
  if (points === 0) return "igual ao mercado";
  return `${points.toLocaleString("pt-BR", { maximumFractionDigits: 2, signDisplay: "exceptZero" })} pt`;
}
