import type { CompanySalesLimit } from "@/types";

type LimitInfo = {
  /** O que segurou a venda, em poucas palavras */
  title: string;
  /** O que o dono pode fazer a respeito */
  action: string;
};

/** O que segurou a venda do mês e o que mexer para vender mais. */
export const SALES_LIMIT: Record<CompanySalesLimit, LimitInfo> = {
  DEMAND: {
    title: "A procura.",
    action:
      "A empresa vendeu tudo o que o mercado quis ao preço dela. Baixar o preço ou gastar mais com qualidade puxa mais venda.",
  },
  CAPACITY: {
    title: "A fábrica.",
    action:
      "O estoque acabou antes da procura: havia quem comprasse e faltou produto. Produzir mais ou abrir uma fábrica deixa vender mais.",
  },
  CASH: {
    title: "O caixa.",
    action:
      "Faltou dinheiro para comprar o material de tudo o que o plano pedia. Um aporte ou um plano menor destravam a produção.",
  },
};

/** O selo do que segurou a venda, para as tabelas. */
export const SALES_LIMIT_SHORT: Record<CompanySalesLimit, string> = {
  DEMAND: "Procura",
  CAPACITY: "Fábrica",
  CASH: "Caixa",
};
