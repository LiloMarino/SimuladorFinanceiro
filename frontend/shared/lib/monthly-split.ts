/** Um mês de um total que se divide: a parte destacada e o resto dele. */
export type MonthlyValue = {
  /** O primeiro dia do mês, em ISO */
  month: string;
  total: number | null;
  part: number | null;
  /** Um terceiro número do mês, fora da barra (o calote) */
  extra?: number | null;
  /** O que a dica diz além dos dois números, uma frase por linha */
  note?: string;
};

export type MonthlySlot = MonthlyValue & {
  // Os trechos da barra: o total negativo vira um trecho só, para baixo
  stackedPart: number | null;
  stackedRest: number | null;
  stackedLoss: number | null;
};

/** O mês com os trechos da barra dele. */
export function splitSlot(value: MonthlyValue): MonthlySlot {
  const { total } = value;
  const gain = total !== null && total >= 0;
  const part = value.part ?? 0;
  return {
    ...value,
    stackedPart: gain ? part : null,
    stackedRest: gain ? Math.max(total - part, 0) : null,
    stackedLoss: total !== null && total < 0 ? total : null,
  };
}

/** Os doze meses do ano na ordem, cada um com os trechos da barra; o mês sem dado fica vazio. */
export function monthlySlots(year: number, values: MonthlyValue[]): MonthlySlot[] {
  return Array.from({ length: 12 }, (_, index) => {
    const month = `${year}-${String(index + 1).padStart(2, "0")}-01`;
    return splitSlot(values.find((item) => item.month === month) ?? { month, total: null, part: null });
  });
}
