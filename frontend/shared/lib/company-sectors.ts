import { displayMoney, displayPercent } from "@/shared/lib/utils/display";
import type { CompanySector } from "@/types";

type SectorInfo = {
  label: string;
  /** O indicador da economia que move a procura do setor */
  driver: string;
  /** O mesmo indicador no meio de uma frase */
  driverInline: string;
  /** Uma frase: o que mexe com a venda do setor */
  moves: string;
  /** O indicador como ele aparece na tela */
  formatDriver: (value: string) => string;
};

export const SECTORS: Record<CompanySector, SectorInfo> = {
  RETAIL: {
    label: "Varejo",
    driver: "Desemprego",
    driverInline: "desemprego",
    moves: "Vende menos quando o desemprego sobe.",
    formatDriver: (value) => displayPercent(value, 1),
  },
  BUILDER: {
    label: "Construtora",
    driver: "Juro real",
    driverInline: "juro real",
    moves: "Vende menos quando o juro real (Selic menos inflação) sobe.",
    formatDriver: (value) => displayPercent(value, 1),
  },
  EXPORTER: {
    label: "Exportadora",
    driver: "Dólar",
    driverInline: "dólar",
    moves: "Vende sempre o mesmo volume em dólar: ganha quando o dólar sobe, porque gasta em real.",
    formatDriver: (value) => displayMoney(value),
  },
  INDUSTRY: {
    label: "Indústria",
    driver: "PIB de 12 meses",
    driverInline: "PIB de 12 meses",
    moves: "Vende mais quando o PIB cresce, e pode fornecer ao varejo e à construtora por contrato.",
    formatDriver: (value) => displayPercent(value, 1),
  },
};

export const SECTOR_ORDER: CompanySector[] = ["RETAIL", "BUILDER", "EXPORTER", "INDUSTRY"];
