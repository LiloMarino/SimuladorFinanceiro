import { displayMonthName } from "@/shared/lib/utils/display";
import type { CashflowEventType, StatementRow } from "@/types";

export type StatementGroupId =
  | "TRADING"
  | "FIXED_INCOME"
  | "INCOME"
  | "LIFE"
  | "CREDIT"
  | "LEVERAGE"
  | "MANAGER"
  | "BANK"
  | "COMPANY"
  | "OTHER";

/** Os grupos do filtro de tipo, na ordem em que aparecem na coluna. */
export const STATEMENT_GROUP_LABELS: Record<StatementGroupId, string> = {
  TRADING: "Negociação",
  FIXED_INCOME: "Renda fixa",
  INCOME: "Proventos",
  LIFE: "Vida",
  CREDIT: "Crédito e cheque especial",
  LEVERAGE: "Alavancagem",
  MANAGER: "Gestora e profissão",
  BANK: "Banco",
  COMPANY: "Empresa",
  OTHER: "Outros",
};

const GROUP_ORDER = Object.keys(STATEMENT_GROUP_LABELS) as StatementGroupId[];

type TypeInfo = {
  /** O que a linha diz quando o lançamento não traz quantidade nem nome próprio */
  label: string;
  group: StatementGroupId;
  /** O subtipo do filtro; tipos que dizem a mesma coisa para o jogador dividem o mesmo subtipo */
  subtype?: string;
};

// Um registro por tipo da API: tipo novo sem grupo e rótulo não compila
const TYPE_INFO: Record<CashflowEventType, TypeInfo> = {
  STOCK_BUY: { label: "Compra", group: "TRADING", subtype: "Compras" },
  STOCK_BUY_FORCED: { label: "Compra", group: "TRADING", subtype: "Compras" },
  FUND_SUBSCRIPTION: { label: "Compra", group: "TRADING", subtype: "Compras" },
  BANK_SUBSCRIPTION: { label: "Compra", group: "TRADING", subtype: "Compras" },
  COMPANY_SUBSCRIPTION: { label: "Compra", group: "TRADING", subtype: "Compras" },
  STOCK_COVER: { label: "Recompra", group: "TRADING", subtype: "Compras" },
  STOCK_SELL: { label: "Venda", group: "TRADING", subtype: "Vendas" },
  STOCK_SHORT_SELL: { label: "Venda a descoberto", group: "TRADING", subtype: "Vendas" },
  STOCK_SELL_FORCED: { label: "Venda", group: "TRADING", subtype: "Vendas" },
  SPLIT_FRACTION_SALE: { label: "Venda da fração do desdobramento", group: "TRADING", subtype: "Vendas" },
  ORDER_RESERVE: { label: "Caixa reservado para ordem", group: "TRADING", subtype: "Reservas" },
  ORDER_RESERVE_REFUND: { label: "Reserva da ordem devolvida", group: "TRADING", subtype: "Reservas" },
  OPTION_BUY: { label: "Compra de opção", group: "TRADING", subtype: "Compras" },
  OPTION_BUY_FORCED: { label: "Recompra de opção", group: "TRADING", subtype: "Compras" },
  OPTION_SELL: { label: "Venda de opção", group: "TRADING", subtype: "Vendas" },
  OPTION_EXPIRY_RECEIVED: {
    label: "Recebido no vencimento de opção",
    group: "TRADING",
    subtype: "Vencimentos de opção",
  },
  OPTION_EXPIRY_PAID: { label: "Pago no vencimento de opção", group: "TRADING", subtype: "Vencimentos de opção" },

  FIXED_INCOME_INVEST: { label: "Aplicação em renda fixa", group: "FIXED_INCOME" },
  FIXED_INCOME_REDEEM: { label: "Resgate de renda fixa", group: "FIXED_INCOME" },
  FIXED_INCOME_MATURITY: { label: "Vencimento de renda fixa", group: "FIXED_INCOME" },
  FIXED_INCOME_AUTO_REDEEM: { label: "Resgate automático para cobrir o caixa", group: "FIXED_INCOME" },
  BANK_FGC_PAYMENT: { label: "Garantia do FGC de banco quebrado", group: "FIXED_INCOME" },
  BANK_LIQUIDATION_PAYMENT: { label: "Rateio de banco quebrado", group: "FIXED_INCOME" },
  DEBENTURE_CLAIM_PAYMENT: { label: "Recebido de debênture em calote", group: "FIXED_INCOME" },

  DIVIDEND: { label: "Dividendo", group: "INCOME" },

  INITIAL_DEPOSIT: { label: "Caixa inicial da partida", group: "LIFE" },
  CONTRIBUTION: { label: "Aporte", group: "LIFE" },
  SALARY: { label: "Salário", group: "LIFE" },
  THIRTEENTH_SALARY: { label: "13º salário", group: "LIFE" },
  EXPENSE: { label: "Despesa", group: "LIFE" },
  UNEXPECTED_EXPENSE: { label: "Imprevisto", group: "LIFE", subtype: "Imprevistos" },
  UNEXPECTED_INCOME: { label: "Imprevisto", group: "LIFE", subtype: "Imprevistos" },
  TAX: { label: "Imposto de renda", group: "LIFE" },

  OVERDRAFT_INTEREST: { label: "Juro do cheque especial", group: "CREDIT" },
  LOAN_PROCEEDS: { label: "Empréstimo recebido", group: "CREDIT" },
  LOAN_PAYMENT: { label: "Parcela do empréstimo", group: "CREDIT" },
  PAYROLL_PAYMENT: { label: "Parcela do consignado", group: "CREDIT" },

  LEVERAGE_COLLATERAL_LOCK: { label: "Garantia depositada", group: "LEVERAGE" },
  LEVERAGE_COLLATERAL_RELEASE: { label: "Garantia devolvida", group: "LEVERAGE" },
  LEVERAGE_LOAN_PROCEEDS: { label: "Empréstimo da margem", group: "LEVERAGE" },
  LEVERAGE_LOAN_PAYMENT: { label: "Pagamento do empréstimo da margem", group: "LEVERAGE" },
  SHORT_RENTAL_PAID: { label: "Aluguel das ações vendidas", group: "LEVERAGE" },
  SHORT_RENTAL_INCOME: { label: "Aluguel recebido", group: "LEVERAGE" },
  MARGIN_INTEREST: { label: "Juro da margem", group: "LEVERAGE" },
  SHORT_DIVIDEND_PAID: { label: "Provento pago pela posição vendida", group: "LEVERAGE" },
  LEVERAGE_FI_BLOCK: { label: "Renda fixa bloqueada como garantia", group: "LEVERAGE" },
  LEVERAGE_FI_UNBLOCK: { label: "Renda fixa liberada da garantia", group: "LEVERAGE" },
  LEVERAGE_LOAN_CAPITALIZED: { label: "Juro da margem somado ao empréstimo", group: "LEVERAGE" },
  LEVERAGE_FORCED_BUYBACK: { label: "Corte forçado: recompra da posição vendida", group: "LEVERAGE" },
  LEVERAGE_FORCED_SALE: { label: "Corte forçado: venda da posição", group: "LEVERAGE" },
  DERIVATIVE_GUARANTEE_LOCK: { label: "Garantia de opções e futuros depositada", group: "LEVERAGE" },
  DERIVATIVE_GUARANTEE_RELEASE: { label: "Garantia de opções e futuros devolvida", group: "LEVERAGE" },
  FUTURE_GAIN: { label: "Ganho do dia no contrato futuro", group: "LEVERAGE" },
  FUTURE_LOSS: { label: "Perda do dia no contrato futuro", group: "LEVERAGE" },

  FUND_TRANSFER_OUT: { label: "Integralização na gestora", group: "MANAGER" },
  FUND_TRANSFER_IN: { label: "Integralização recebida pela gestora", group: "MANAGER" },
  FUND_MANAGEMENT_FEE: { label: "Taxa de administração", group: "MANAGER" },
  FUND_PERFORMANCE_FEE: { label: "Taxa de performance", group: "MANAGER" },
  FUND_MANAGEMENT_FEE_INCOME: { label: "Taxa de administração recebida", group: "MANAGER" },
  FUND_PERFORMANCE_FEE_INCOME: { label: "Taxa de performance recebida", group: "MANAGER" },
  FUND_OFFER_PROCEEDS: { label: "Venda da oferta de cotas", group: "MANAGER" },
  OFFER_COMMISSION: { label: "Comissão da oferta", group: "MANAGER" },
  FUND_MAKER_SUBSCRIPTION: { label: "Subscrição do formador de mercado", group: "MANAGER" },
  FUND_DISTRIBUTION: { label: "Rendimento distribuído aos cotistas", group: "MANAGER" },
  FUND_BUYBACK: { label: "Recompra de cotas pela gestora", group: "MANAGER" },
  FUND_MERGE_EXIT: { label: "Saída do cotista na fusão", group: "MANAGER" },
  FUND_MERGE_OUT: { label: "Caixa enviado na fusão", group: "MANAGER" },
  FUND_MERGE_IN: { label: "Caixa recebido na fusão", group: "MANAGER" },
  PROFESSION_SWITCHED: { label: "Troca de profissão", group: "MANAGER" },
  PROFESSION_ACTION: { label: "Ação da profissão", group: "MANAGER" },
  PROFESSION_EXPENSE: { label: "Despesa da profissão", group: "MANAGER" },
  FGTS_WITHDRAWAL: { label: "FGTS e multa da demissão", group: "MANAGER" },
  CAPITAL_INCOME: { label: "Renda do capital da empresa", group: "MANAGER" },
  CAPITAL_REINVESTMENT: { label: "Lucro reinvestido na empresa", group: "MANAGER" },
  CAMPAIGN_CONTRIBUTION: { label: "Contribuição de campanha", group: "MANAGER" },
  CAMPAIGN_DONATION: { label: "Doação de campanha", group: "MANAGER" },
  CAMPAIGN_ACTION: { label: "Ação de campanha", group: "MANAGER" },
  PRESIDENT_LEGACY: { label: "Legado da presidência", group: "MANAGER" },

  BANK_CAPITAL_OUT: { label: "Aporte no seu banco", group: "BANK" },
  BANK_CAPITAL_IN: { label: "Aporte recebido pelo banco", group: "BANK" },
  BANK_DEPOSIT_RECEIVED: { label: "Dinheiro captado do público", group: "BANK" },
  BANK_DEPOSIT_PAID: { label: "Resgate pago ao público", group: "BANK" },
  BANK_LOAN_GRANTED: { label: "Empréstimo concedido pelo banco", group: "BANK" },
  BANK_LOAN_REPAID: { label: "Empréstimo devolvido ao banco", group: "BANK" },
  BANK_INTEREST_INCOME: { label: "Juro recebido pelo banco", group: "BANK" },
  BANK_OPERATING_COST: { label: "Custo de funcionamento do banco", group: "BANK" },
  BANK_TAX: { label: "Imposto sobre o lucro do banco", group: "BANK" },
  BANK_DIVIDEND: { label: "Lucro pago pelo banco aos sócios", group: "BANK" },
  BANK_OFFER_PROCEEDS: { label: "Venda da oferta de ações do banco", group: "BANK" },
  BANK_MAKER_SUBSCRIPTION: { label: "Subscrição do formador de mercado no banco", group: "BANK" },
  BANK_BUYBACK: { label: "Recompra de ações pelo banco", group: "BANK" },

  COMPANY_CAPITAL_OUT: { label: "Aporte na sua empresa", group: "COMPANY" },
  COMPANY_CAPITAL_IN: { label: "Aporte recebido pela empresa", group: "COMPANY" },
  COMPANY_REVENUE: { label: "Venda da empresa", group: "COMPANY" },
  COMPANY_MATERIAL: { label: "Material comprado pela empresa", group: "COMPANY" },
  COMPANY_PAYROLL: { label: "Salários pagos pela empresa", group: "COMPANY" },
  COMPANY_QUALITY: { label: "Gasto da empresa em qualidade", group: "COMPANY" },
  COMPANY_FACTORY_BUILT: { label: "Fábrica construída pela empresa", group: "COMPANY" },
  COMPANY_FACTORY_CLOSED: { label: "Fábrica vendida pela empresa", group: "COMPANY" },
  COMPANY_SEVERANCE: { label: "Rescisões pagas pela empresa", group: "COMPANY" },
  COMPANY_FINE_PAID: { label: "Multa de contrato paga pela empresa", group: "COMPANY" },
  COMPANY_FINE_RECEIVED: { label: "Multa de contrato recebida pela empresa", group: "COMPANY" },
  COMPANY_TAX: { label: "Imposto sobre o lucro da empresa", group: "COMPANY" },
  COMPANY_DIVIDEND: { label: "Lucro pago pela empresa aos sócios", group: "COMPANY" },
  COMPANY_DEBT_RAISED: { label: "Debênture vendida pela empresa", group: "COMPANY" },
  COMPANY_DEBT_PAID: { label: "Debênture paga pela empresa", group: "COMPANY" },
  COMPANY_OFFER_PROCEEDS: { label: "Venda da oferta de ações da empresa", group: "COMPANY" },
  COMPANY_MAKER_SUBSCRIPTION: { label: "Subscrição do formador de mercado na empresa", group: "COMPANY" },
  COMPANY_BUYBACK: { label: "Recompra de ações pela empresa", group: "COMPANY" },

  DEBUG_DEPOSIT: { label: "Ajuste do modo debug", group: "OTHER" },
  DEBUG_WITHDRAW: { label: "Ajuste do modo debug", group: "OTHER" },
  SOVEREIGN_FUND_CONTRIBUTION: { label: "Aporte do Tesouro ao fundo soberano", group: "OTHER" },
  SOVEREIGN_FUND_RETURN: { label: "Retorno do fundo soberano ao Tesouro", group: "OTHER" },
  FUND_DEBT_ABSORBED: { label: "Dívida assumida pela corretora na quebra", group: "MANAGER" },
  FUND_CASH_SEIZED: { label: "Caixa recolhido pela corretora na quebra", group: "MANAGER" },
};

/** Compra e venda que o corte forçado fez: levam o selo "corte forçado". */
const FORCED_TYPES: readonly CashflowEventType[] = ["STOCK_BUY_FORCED", "STOCK_SELL_FORCED", "OPTION_BUY_FORCED"];

/** Os tipos que descrevem a negociação de um ativo com a quantidade negociada. */
const TRADE_VERBS: Partial<Record<CashflowEventType, string>> = {
  STOCK_BUY: "Compra",
  STOCK_BUY_FORCED: "Compra",
  FUND_SUBSCRIPTION: "Compra",
  BANK_SUBSCRIPTION: "Compra",
  COMPANY_SUBSCRIPTION: "Compra",
  STOCK_COVER: "Recompra",
  STOCK_SELL: "Venda",
  STOCK_SELL_FORCED: "Venda",
  STOCK_SHORT_SELL: "Venda a descoberto",
};

/** O nome do tipo na linha mensal, quando o do rótulo comum não cabe no "em <mês>". */
const MONTHLY_LABELS: Partial<Record<CashflowEventType, string>> = {
  FIXED_INCOME_AUTO_REDEEM: "Resgate automático",
};

/** O que o lançamento de sinal zero esclarece ao lado do "sem efeito no caixa". */
const NO_CASH_NOTES: Partial<Record<CashflowEventType, string>> = {
  LEVERAGE_FI_BLOCK: "o título não pode ser resgatado enquanto servir de garantia",
  LEVERAGE_FI_UNBLOCK: "o título volta a poder ser resgatado",
  LEVERAGE_LOAN_CAPITALIZED: "a dívida da margem subiu",
  LEVERAGE_FORCED_BUYBACK: "a posição vendida foi zerada",
  LEVERAGE_FORCED_SALE: "a posição comprada foi vendida",
};

export const typeGroup = (type: CashflowEventType) => TYPE_INFO[type].group;

export const isForcedCut = (type: CashflowEventType) => FORCED_TYPES.includes(type);

function unitOf(row: StatementRow, plural: boolean) {
  if (row.asset_class === "FUND" || row.asset_class === "FII") return plural ? "cotas" : "cota";
  if (row.asset_class === "CRYPTO") return plural ? "unidades" : "unidade";
  return plural ? "ações" : "ação";
}

/** A linha que soma um mês de encargo diário: "Aluguel recebido de PETR4 em abril · 21 pregões". */
function monthlyDescription(row: StatementRow, sessions: number) {
  const label = MONTHLY_LABELS[row.event_type] ?? TYPE_INFO[row.event_type].label;
  const asset = row.ticker ? ` de ${row.ticker}` : "";
  return `${label}${asset} em ${displayMonthName(row.date)} · ${sessions} ${sessions === 1 ? "pregão" : "pregões"}`;
}

/** O texto da linha: "Compra de 100 ações", "Imprevisto: Carro quebrou" ou o rótulo do tipo. */
export function statementDescription(row: StatementRow, formatQuantity: (value: string) => string) {
  if (row.sessions !== null) return monthlyDescription(row, row.sessions);
  const verb = TRADE_VERBS[row.event_type];
  if (verb && row.quantity !== null) {
    return `${verb} de ${formatQuantity(row.quantity)} ${unitOf(row, Number(row.quantity) !== 1)}`;
  }
  const label = TYPE_INFO[row.event_type].label;
  if (row.detail && TYPE_INFO[row.event_type].subtype === "Imprevistos") return `${label}: ${row.detail}`;
  return label;
}

/** A nota de uma linha que não mexeu no caixa; `null` nas linhas que mexeram. */
export function noCashNote(row: StatementRow) {
  if (Number(row.delta) !== 0) return null;
  const detail = NO_CASH_NOTES[row.event_type];
  return detail ? `Sem efeito no caixa · ${detail}` : "Sem efeito no caixa";
}

type StatementSubtype = { label: string; types: CashflowEventType[] };
export type StatementGroup = { id: StatementGroupId; label: string; subtypes: StatementSubtype[] };

/** Os grupos e subtipos do filtro, só com os tipos que a carteira tem. */
export function statementGroups(presentTypes: readonly CashflowEventType[]): StatementGroup[] {
  const present = new Set(presentTypes);
  return GROUP_ORDER.flatMap((id) => {
    const subtypes = new Map<string, CashflowEventType[]>();
    for (const type of Object.keys(TYPE_INFO) as CashflowEventType[]) {
      const info = TYPE_INFO[type];
      if (info.group !== id || !present.has(type)) continue;
      const label = info.subtype ?? info.label;
      subtypes.set(label, [...(subtypes.get(label) ?? []), type]);
    }
    if (subtypes.size === 0) return [];
    return [
      {
        id,
        label: STATEMENT_GROUP_LABELS[id],
        subtypes: [...subtypes].map(([label, types]) => ({ label, types })),
      },
    ];
  });
}

export type CheckState = "checked" | "partial" | "unchecked";

/** Marcado quando todos os tipos estão escolhidos, parcial quando só alguns estão. */
export function checkState(selected: readonly CashflowEventType[], types: readonly CashflowEventType[]): CheckState {
  const chosen = types.filter((type) => selected.includes(type)).length;
  if (chosen === 0) return "unchecked";
  return chosen === types.length ? "checked" : "partial";
}

/** Clicar num grupo ou subtipo marca tudo o que ele tem; já marcado por inteiro, desmarca. */
export function toggleTypes(
  selected: readonly CashflowEventType[],
  types: readonly CashflowEventType[],
): CashflowEventType[] {
  if (checkState(selected, types) === "checked") return selected.filter((type) => !types.includes(type));
  return [...selected, ...types.filter((type) => !selected.includes(type))];
}
