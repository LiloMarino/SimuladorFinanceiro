import type { VoterGroup } from "@/types";

/** O nome de cada grupo de eleitores, por extenso e curto. */
export const GROUP_INFO: Record<VoterGroup, { label: string; short: string }> = {
  INVESTORS: { label: "Investidores", short: "Investidores" },
  ENTREPRENEURS: { label: "Empreendedores", short: "Empreendedores" },
  FORMAL_WORKERS: { label: "Trabalhadores com carteira", short: "Carteira" },
  PUBLIC_SERVANTS: { label: "Servidores", short: "Servidores" },
  RETIREES: { label: "Aposentados", short: "Aposentados" },
  WELFARE: { label: "Quem depende de auxílio", short: "Auxílio" },
};
