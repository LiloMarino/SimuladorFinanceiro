import type { CompanyMonth, CompanyPanel, CompanyRoom, CompanySectorInfo } from "@/types";

/** O mercado do varejo num mês de procura um pouco abaixo da normal. */
export const retail: CompanySectorInfo = {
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
  factories: [
    { factory_id: 11, opened_on: "2015-01-02", ready_on: "2015-01-02", book_value: "39333.33", ready: true },
  ],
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
