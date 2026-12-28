import type {
  CompanyContracts,
  CompanyMonth,
  CompanyPanel,
  CompanyRoom,
  CompanySectorInfo,
  SupplyContract,
} from "@/types";

/** O mercado do varejo num mês de procura um pouco abaixo da normal. */
const retail: CompanySectorInfo = {
  sector: "RETAIL",
  driver_value: "0.104",
  demand_factor: "0.958",
  market_units: 24000,
  average_price: "100.00",
  material_price: "40.00",
  factory_cost: "40000.00",
  factory_capacity: 1200,
  factory_wages: "25000.00",
  computer_share: "0.62",
};

/** O mês do exemplo da conta: 1.000 produzidas, 900 vendidas a R$ 100. */
export const closedMonth: CompanyMonth = {
  month: "2015-03-01",
  produced: 1000,
  sold: 900,
  stock_units: 100,
  price: "100.00",
  material_cost_per_unit: "40.00",
  revenue: "90000.00",
  cost_of_goods: "58500.00",
  quality_cost: "8000.00",
  depreciation: "5000.00",
  interest: "3500.00",
  fines: "0.00",
  severance: "0.00",
  payout: "0.00",
  tax: "5100.00",
  profit: "9900.00",
  cash_change: "8400.00",
  equity: "108400.00",
  market_share: "0.0375",
  limit: "DEMAND",
};

export const panel: CompanyPanel = {
  company_id: 3,
  name: "Lojas Ipê",
  ticker: "LIPE3",
  owner_nickname: "Ana",
  sector: "RETAIL",
  founded_on: "2015-01-02",
  listed: false,
  broken_on: null,
  market_share: "0.0375",
  grade: "BBB",
  is_mine: true,
  plan: { price: "100.00", production: 1000, quality_budget: "8000.00", payout: "0.2500" },
  next_plan: null,
  quality: "1.04",
  balance: {
    cash: "62400.00",
    stock_units: 100,
    stock_value: "6500.00",
    factories_value: "39333.33",
    debt: "0.00",
    equity: "108233.33",
  },
  factories: [{ factory_id: 11, opened_on: "2015-01-02", ready_on: "2015-01-02", book_value: "39333.33", ready: true }],
  last_month: closedMonth,
  months_of_cash: null,
  sector_info: retail,
};

export const room: CompanyRoom = {
  companies: [
    {
      company_id: 3,
      name: "Lojas Ipê",
      ticker: "LIPE3",
      owner_nickname: "Ana",
      sector: "RETAIL",
      founded_on: "2015-01-02",
      listed: false,
      broken_on: null,
      market_share: "0.0375",
      grade: "BBB",
      is_mine: true,
    },
    {
      company_id: 4,
      name: "Aço Serra",
      ticker: "ASER3",
      owner_nickname: "Bruno",
      sector: "INDUSTRY",
      founded_on: "2015-02-02",
      listed: true,
      broken_on: null,
      market_share: "0.081",
      grade: null,
      is_mine: false,
    },
  ],
  sectors: [retail],
  min_capital: "100000.00",
  blocked_until: null,
};

const lojasIpe = { company_id: 3, name: "Lojas Ipê", owner_nickname: "Ana" };
const acoSerra = { company_id: 4, name: "Aço Serra", owner_nickname: "Bruno" };
const metalRio = { company_id: 5, name: "Metalúrgica Rio", owner_nickname: "Caio" };

/** O contrato em vigor do varejo: 500 unidades por mês a R$ 36, com o mercado a R$ 40 e 4 meses pela frente. */
export const activeContract: SupplyContract = {
  contract_id: 21,
  supplier: acoSerra,
  buyer: lojasIpe,
  price: "36.00",
  units_per_month: 500,
  market_price: "40.00",
  starts_on: "2015-03-01",
  ends_on: "2015-08-31",
  closed_on: null,
  months_left: 4,
  status: "ACTIVE",
  proposed_by_me: true,
  // 20% de 500 × R$ 36 × 4 meses
  break_fine: "14400.00",
};

/** A proposta que a Metalúrgica Rio mandou e espera resposta. */
export const receivedProposal: SupplyContract = {
  contract_id: 22,
  supplier: metalRio,
  buyer: lojasIpe,
  price: "39.00",
  units_per_month: 300,
  market_price: "40.00",
  starts_on: null,
  ends_on: null,
  closed_on: null,
  months_left: 6,
  status: "PROPOSED",
  proposed_by_me: false,
  break_fine: "0.00",
};

/** A proposta que a Lojas Ipê mandou à Aço Serra. */
export const sentProposal: SupplyContract = {
  ...receivedProposal,
  contract_id: 23,
  supplier: acoSerra,
  price: "37.00",
  units_per_month: 200,
  proposed_by_me: true,
};

/** Os contratos do varejo, com o mercado a R$ 40 e o fornecedor do computador a R$ 43,20. */
export const contracts: CompanyContracts = {
  contracts: [
    activeContract,
    receivedProposal,
    sentProposal,
    {
      ...receivedProposal,
      contract_id: 20,
      price: "30.00",
      status: "REFUSED",
      closed_on: "2015-02-10",
      proposed_by_me: true,
    },
  ],
  partners: [acoSerra, metalRio],
  market_price: "40.00",
  computer_price: "43.20",
  min_price: "28.00",
  max_price: "52.00",
};
