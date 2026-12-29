import type { ExpansionKey } from "@/shared/lib/expansions";
import type { SimulationData, VentureKind } from "@/types";

export type VentureKindInfo = {
  /** A expansão que dá a cor e o ícone */
  expansion: ExpansionKey;
  /** A regra da partida que liga este tipo */
  flag: keyof Pick<SimulationData, "funds_enabled" | "bank_enabled" | "company_enabled">;
  noun: string;
  plural: string;
  /** O começo da rota da página de cada entidade */
  path: string;
};

export const VENTURE_KIND: Record<VentureKind, VentureKindInfo> = {
  fund: { expansion: "funds", flag: "funds_enabled", noun: "Gestora", plural: "Gestoras", path: "/funds" },
  bank: { expansion: "bank", flag: "bank_enabled", noun: "Banco", plural: "Bancos", path: "/banks" },
  company: { expansion: "company", flag: "company_enabled", noun: "Empresa", plural: "Empresas", path: "/companies" },
};

export const VENTURE_KIND_LIST: VentureKind[] = ["fund", "bank", "company"];

/** A página de uma entidade. */
export const venturePath = (kind: VentureKind, id: number): string => `${VENTURE_KIND[kind].path}/${id}`;

/** A aba do tipo em Negócios da sala. */
export const roomPath = (kind: VentureKind): string => `/ventures?tab=${kind}`;

/** Os tipos que a partida liga, na ordem das abas e dos cards. */
export function enabledVentureKinds(match: SimulationData | null | undefined): VentureKind[] {
  return VENTURE_KIND_LIST.filter((kind) => match?.[VENTURE_KIND[kind].flag]);
}
