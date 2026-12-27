import type { FixedIncomeOffer } from "@/types";

/** A lista com os títulos de banco do aviso no lugar dos que ela tinha; o catálogo comum fica como está. */
export const withBankOffers = (offers: FixedIncomeOffer[], bankOffers: FixedIncomeOffer[]) => [
  ...offers.filter((offer) => offer.bank_id === null),
  ...bankOffers,
];
