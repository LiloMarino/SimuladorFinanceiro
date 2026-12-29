import type {
  CompanyContracts,
  CompanyDebt,
  CompanyMonth,
  CompanyPanel,
  CompanyRoom,
  CompanySectorInfo,
  SupplyContract,
  CompanyShares,
  DebentureClaim,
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
  tax_rate: "0.34",
  tax_sector: "Consumo Cíclico",
  tax_segment: "Specialty Retail",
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
  liquidation: null,
  market_share: "0.0375",
  equity: "108233.33",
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
      liquidation: null,
      market_share: "0.0375",
      equity: "108233.33",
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
      liquidation: null,
      market_share: "0.081",
      equity: "250000.00",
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

/** O jogador dono da empresa do painel. */
export const OWNER_ID = 7;

/** As ações da empresa do painel antes de abrir o capital: o dono tem tudo. */
export const shares: CompanyShares = {
  id: 3,
  ticker: "LIPE3",
  name: "Lojas Ipê",
  owner_player_id: OWNER_ID,
  owner: "Ana",
  frozen_until: null,
  quotas: "1000",
  nav: "108.23",
  price: null,
  reference_price: null,
  contribution_price: "108.23",
  contribution_step: "0.00",
  roe: null,
  roe_months: 2,
  selic: "0.1225",
  premium: "0",
  rules: {
    offer_sessions: 10,
    preference_sessions: 5,
    leftover_sessions: 5,
    assembly_sessions: 5,
    invite_sessions: 5,
    premium_factor: "2",
    premium_limit: "0.5",
    premium_min_months: 6,
  },
  holders: [{ kind: "player", player_id: OWNER_ID, nickname: "Ana", color: null, quotas: "1000", share: "1" }],
  my_quotas: "1000",
  listed_on: null,
  offer_quotas: null,
  offer_sold: null,
  offer_price: null,
  offer_raised: null,
  offer_session: null,
  offer_ends_on: null,
  offer_closed_on: null,
  offer_buyers: null,
  issuance: null,
  buyback: null,
  buyback_room: "0.00",
  investor_money: {
    total: "500000.00",
    free: "500000.00",
    offer_quotas_covered: null,
    groups: [],
    bank_shares: false,
    company_shares: false,
  },
  assembly: {
    options: [],
    convene_quotas: "0",
    my_quotas: "1000",
    blocked_founding_until: null,
    current: [],
    history: [],
  },
};

/** A dívida da empresa do painel: uma emissão de R$ 50.000 e R$ 150.000 de folga. */
export const debt: CompanyDebt = {
  grade: "BBB",
  debt: "50000.00",
  limit: "200000.00",
  available: "150000.00",
  issue_block: null,
  spread: "0.025",
  next_maturity: {
    on: "2018-02-01",
    amount: "71230.45",
    cash: "80000.00",
    shortfall: "0.00",
    before_revenue: true,
  },
  issuances: [
    {
      asset_uuid: "5c1b4f1e-2f43-4a77-9d3a-6f1f3c8d2a10",
      issued_on: "2015-02-02",
      maturity_date: "2018-02-01",
      spread: "0.025",
      volume: "50000.00",
      sold: "50000.00",
      sold_to_room: "32000.00",
      sold_to_investors: "18000.00",
    },
  ],
};

/** O que um credor tinha a receber da Aço Serra, antes e depois de a liquidação pagar. */
export const claim: DebentureClaim = {
  claim_id: 21,
  issuer: { name: "Aço Serra", ticker: null, company_id: 4 },
  defaulted_on: "2015-06-30",
  owed: "10000.00",
  cash_offer: null,
  cash_offer_until: null,
  settles_on: "2016-06-30",
  min_recovery: null,
  max_recovery: null,
  paid: null,
  tax: null,
};
