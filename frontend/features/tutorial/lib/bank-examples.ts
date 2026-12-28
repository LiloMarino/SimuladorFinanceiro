/**
 * Os números dos tópicos de banco. As cenas e os testes leem as mesmas contas. O juro de cada nota, o calote, o custo
 * e os limites da Basileia e do FGC têm a ordem de grandeza do jogo (backend: features/banks/rules.py e
 * features/credit/rules.py).
 */

/** O que o banco paga ao ano a quem aplica nele, e o que custa operar, sobre o crédito. */
export const BANK_RATES = { paid: 0.12, cost: 0.015 } as const;

// De onde vem o lucro do banco

export const BANK_PROFIT = {
  depositors: 5,
  deposit: 20_000,
  borrowers: 25,
  loan: 4_000,
  rate: 0.17,
  /** Quantas pessoas deixam de pagar no ano ruim. */
  unpaid: 1,
  /** O juro que o banco pode cobrar e quanta gente pega emprestado a cada preço. */
  prices: {
    known: { rate: 0.17, borrowers: 25 },
    high: { rate: 0.2, borrowers: 8 },
    low: { rate: 0.15, borrowers: 42 },
  },
} as const;

/** O ano de um banco que empresta `loan` a cada pessoa, a `rate`, e em que `unpaid` delas não devolvem nada. */
function bankYear({
  borrowers,
  loan,
  rate,
  unpaid,
}: {
  borrowers: number;
  loan: number;
  rate: number;
  unpaid: number;
}) {
  const lent = borrowers * loan;
  const received = Math.round((borrowers - unpaid) * loan * rate);
  const paid = Math.round(lent * BANK_RATES.paid);
  const cost = Math.round(lent * BANK_RATES.cost);
  const lost = unpaid * loan;
  return { lent, received, paid, cost, lost, spread: received - paid, result: received - paid - cost - lost };
}

/** O que cada empréstimo deixa no banco a esse juro, e o lucro com toda a gente que pega. */
function priceOutcome({ rate, borrowers }: { rate: number; borrowers: number }) {
  const { loan } = BANK_PROFIT;
  const year = bankYear({ borrowers, loan, rate, unpaid: 0 });
  return {
    rate,
    borrowers,
    interest: Math.round(loan * rate),
    each: year.result / borrowers,
    result: year.result,
  };
}

export function bankProfitExample() {
  const { borrowers, loan, rate, unpaid, prices } = BANK_PROFIT;
  return {
    good: bankYear({ borrowers, loan, rate, unpaid: 0 }),
    bad: bankYear({ borrowers, loan, rate, unpaid }),
    /** O que o CDB e o custo levam de cada empréstimo. */
    paidEach: loan * BANK_RATES.paid,
    costEach: loan * BANK_RATES.cost,
    prices: {
      known: priceOutcome(prices.known),
      high: priceOutcome(prices.high),
      low: priceOutcome(prices.low),
    },
  };
}

// Basileia

export const BASEL = {
  minimum: 0.105,
  critical: 0.08,
  /** Quanto de cada real emprestado conta como risco. */
  weights: { personal: 0.75, mortgage: 0.3 },
  credit: 800_000,
  /** O dinheiro próprio de cada banco. */
  thick: 96_000,
  thin: 64_000,
  /** O tamanho de cada um dos dois calotes, e o lucro do ano sem nenhum. */
  loss: 12_000,
  profit: 19_200,
} as const;

/** O índice com esse dinheiro próprio, depois de `losses` calotes: a perda sai dele e do crédito. */
function baselIndex(capital: number, losses = 0) {
  const lost = BASEL.loss * losses;
  return (capital - lost) / ((BASEL.credit - lost) * BASEL.weights.personal);
}

export function baselExample() {
  const { credit, weights, thick, thin, profit } = BASEL;
  const bank = (capital: number) => ({
    capital,
    deposits: credit - capital,
    /** O índice antes dos calotes, depois do primeiro e depois do segundo. */
    indexes: [baselIndex(capital), baselIndex(capital, 1), baselIndex(capital, 2)] as const,
    /** O lucro do ano sem calote para cada R$ 100 do próprio banco. */
    perHundred: (profit / capital) * 100,
  });
  return { weighted: credit * weights.personal, thick: bank(thick), thin: bank(thin) };
}

// Notas boas e notas ruins

export const BANK_GRADES = {
  people: 100,
  loan: 2_500,
  /** O juro da nota e quantas pessoas deixam de pagar em cada ano, a cada 100. */
  good: { grade: "A", rate: 0.17, boom: 1, recession: 2 },
  bad: { grade: "B", rate: 0.22, boom: 4, recession: 13 },
} as const;

export function bankGradesExample() {
  const { people, loan, good, bad } = BANK_GRADES;
  const bank = ({ rate, boom, recession }: { rate: number; boom: number; recession: number }) => {
    const year = (unpaid: number) => bankYear({ borrowers: people, loan, rate, unpaid });
    const years = { boom: year(boom), recession: year(recession) };
    return {
      ...years,
      interest: Math.round(loan * rate),
      full: Math.round(people * loan * rate),
      total: years.boom.result + years.recession.result,
    };
  };
  return { good: bank(good), bad: bank(bad) };
}

// Corrida para sacar e FGC

export const BANK_RUN = {
  deposits: 2_000_000,
  /** O saque de cada pessoa da fila, que é também o valor de cada nota desenhada no cofre. */
  withdrawal: 40_000,
  queue: 7,
  cash: 160_000,
  /** O cofre do banco que guardou mais. */
  biggerCash: 400_000,
  fgcLimit: 250_000,
  /** Quanto a venda às pressas rende de cada real emprestado. */
  salePrice: 0.8,
  clients: [
    { name: "Ana", balance: 70_000 },
    { name: "Davi", balance: 180_000 },
    { name: "Lia", balance: 570_000 },
  ],
  loanRate: 0.17,
  /** O que o dinheiro do cofre rende, aplicado em títulos do governo. */
  cashRate: 0.12,
} as const;

export function bankRunExample() {
  const { deposits, withdrawal, queue, cash, biggerCash, fgcLimit, salePrice, clients, loanRate, cashRate } = BANK_RUN;
  const lent = deposits - cash;
  const served = Math.min(queue, Math.floor(cash / withdrawal));
  const owed = deposits - served * withdrawal;
  const sale = Math.round(lent * salePrice);
  /** Quanto o rateio paga por real que o banco ainda devia. */
  const share = sale / owed;
  const spare = biggerCash - cash;
  const spareLent = Math.round(spare * loanRate);
  const spareKept = Math.round(spare * cashRate);
  return {
    lent,
    wanted: queue * withdrawal,
    served,
    owed,
    sale,
    share,
    clients: clients.map(({ name, balance }) => {
      const covered = Math.min(balance, fgcLimit);
      const uncovered = balance - covered;
      const shared = Math.round(uncovered * share);
      return { name, balance, covered, uncovered, shared, received: covered + shared, lost: uncovered - shared };
    }),
    bigger: {
      lent: deposits - biggerCash,
      left: biggerCash - queue * withdrawal,
      spare,
      spareLent,
      spareKept,
      /** O que o dono deixa de ganhar no ano por guardar mais. */
      forgone: spareLent - spareKept,
    },
  };
}
