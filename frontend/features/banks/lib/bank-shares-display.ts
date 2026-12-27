import { BASEL } from "@/shared/lib/bank-metrics";

/** A Basileia por extenso; sem crédito dado não há índice. */
export const baselText = (basel: string | null) => (basel === null ? "sem crédito" : BASEL.format(basel));
