import type { BankPanel } from "@/types";

type Cash = Pick<BankPanel, "free_cash" | "reserved_cash" | "maturing_securities">;

/** O caixa repartido no que dá para emprestar e no que fica guardado para pagar quem aplicou. */
export function cashSplit({ free_cash, reserved_cash, maturing_securities }: Cash) {
  const free = Math.max(Number(free_cash), 0);
  const kept = Math.min(Number(reserved_cash) + Number(maturing_securities), free);
  return { spare: free - kept, kept };
}
