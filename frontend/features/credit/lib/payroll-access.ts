import type { LifeStatus } from "@/types";

/** O consignado é da conta pessoal do Servidor: a conta da gestora (`fundName` preenchido) fica só com o empréstimo comum. */
export function offersPayroll(profession: LifeStatus["profession"] | undefined, fundName: string | null): boolean {
  return profession === "PUBLIC_SERVANT" && fundName === null;
}
