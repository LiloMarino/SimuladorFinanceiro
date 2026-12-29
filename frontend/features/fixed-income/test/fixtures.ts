import type { DebentureClaim, DebentureHolding, DebentureMarket, DebentureOffer, FixedIncomeListing } from "@/types";

// Dados montados a partir dos tipos gerados, enquanto o servidor das debêntures não responde

export const VALE_OFFER: DebentureOffer = {
  asset_uuid: "0b7f8f8e-1111-4c1e-9d0a-000000000001",
  name: "Debênture Vale 2027",
  issuer: { name: "Vale", ticker: "VALE3", company_id: null },
  kind: "COMMON",
  grade: "A",
  rate_index: "CDI",
  spread: "0.015",
  effective_annual_rate: "0.1165",
  maturity_date: "2027-03-15",
  income_tax_rate_at_start: "0.225",
  income_tax_rate_at_maturity: "0.15",
  volume: "3000000.00",
  available: "1250000.00",
  min_amount: "1000.00",
  offered_until: "2024-03-29",
};

const ENERGY_OFFER: DebentureOffer = {
  ...VALE_OFFER,
  asset_uuid: "0b7f8f8e-1111-4c1e-9d0a-000000000002",
  name: "Debênture Taesa 2029",
  issuer: { name: "Taesa", ticker: "TAEE11", company_id: null },
  kind: "INCENTIVIZED",
  grade: "AA",
  rate_index: "IPCA",
  spread: "0.0634",
  effective_annual_rate: "0.1072",
  maturity_date: "2029-03-15",
  income_tax_rate_at_start: "0",
  income_tax_rate_at_maturity: "0",
};

export const DOWNGRADED_HOLDING: DebentureHolding = {
  asset_uuid: "0b7f8f8e-1111-4c1e-9d0a-000000000003",
  name: "Debênture Gol 2025",
  issuer: { name: "Gol", ticker: "GOLL4", company_id: null },
  kind: "COMMON",
  grade_at_purchase: "A",
  grade: "CCC",
  rate_index: "CDI",
  spread: "0.015",
  maturity_date: "2025-12-15",
  invested: "10000.00",
  curve_value: "10000.00",
  market_value: "9168.97",
  net_sale_value: "9168.97",
};

export const CLAIM_WITH_OFFER: DebentureClaim = {
  claim_id: 7,
  issuer: { name: "Oi", ticker: "OIBR3", company_id: null },
  defaulted_on: "2020-03-12",
  owed: "10000.00",
  cash_offer: "2000.00",
  cash_offer_until: "2020-04-12",
  settles_on: "2021-03-12",
  min_recovery: "1000.00",
  max_recovery: "7000.00",
  paid: null,
  tax: null,
};

export const PLAYER_COMPANY_CLAIM: DebentureClaim = {
  ...CLAIM_WITH_OFFER,
  claim_id: 8,
  issuer: { name: "Padaria do Zé", ticker: null, company_id: 3 },
  cash_offer: null,
  cash_offer_until: null,
  settles_on: "2020-03-12",
  min_recovery: null,
  max_recovery: null,
  paid: "4000.00",
  tax: "0.00",
};

export const MARKET: DebentureMarket = {
  offers: [VALE_OFFER, ENERGY_OFFER],
  holdings: [DOWNGRADED_HOLDING],
  claims: [CLAIM_WITH_OFFER],
};

export const CDB_LISTING: FixedIncomeListing = {
  asset_uuid: "0b7f8f8e-2222-4c1e-9d0a-000000000001",
  name: "CDB Banco Cometa 2027",
  issuer: "Banco Cometa",
  investment_type: "CDB",
  rate_index: "CDI",
  interest_rate: "1.18",
  maturity_date: "2027-03-15",
  daily_liquidity: false,
  player_cap: null,
  offered_until: null,
  risk_premium: null,
  index_rate: "0.10",
  effective_annual_rate: "0.118",
  tax_exempt: false,
  income_tax_rate_at_start: "0.225",
  income_tax_rate_at_maturity: "0.15",
  fx_rate: null,
  fx_iof_rate: null,
  profession_offer: false,
  bank_id: null,
  available: null,
  in_catalog: true,
  fgc_covered: true,
  credit_grade: null,
  ticker: null,
  min_amount: null,
  defaulted_on: null,
  held_value: null,
};

export const ENERGY_LISTING: FixedIncomeListing = {
  ...CDB_LISTING,
  asset_uuid: ENERGY_OFFER.asset_uuid,
  name: ENERGY_OFFER.name,
  issuer: ENERGY_OFFER.issuer.name,
  investment_type: "Debênture incentivada",
  rate_index: "IPCA",
  interest_rate: ENERGY_OFFER.spread,
  maturity_date: ENERGY_OFFER.maturity_date,
  offered_until: ENERGY_OFFER.offered_until,
  effective_annual_rate: ENERGY_OFFER.effective_annual_rate,
  tax_exempt: true,
  income_tax_rate_at_start: "0",
  income_tax_rate_at_maturity: "0",
  available: ENERGY_OFFER.available,
  fgc_covered: false,
  credit_grade: ENERGY_OFFER.grade,
  ticker: ENERGY_OFFER.issuer.ticker,
  min_amount: ENERGY_OFFER.min_amount,
};

/** Um CDB de um mês anterior que o jogador ainda tem */
export const OLD_HELD_LISTING: FixedIncomeListing = {
  ...CDB_LISTING,
  asset_uuid: "0b7f8f8e-2222-4c1e-9d0a-000000000002",
  name: "CDB Banco Antigo 2026",
  issuer: "Banco Antigo",
  effective_annual_rate: "0.105",
  in_catalog: false,
  held_value: "5231.40",
};
