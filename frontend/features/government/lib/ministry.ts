import { SPENDING_LABEL, type SpendingKind } from "@/shared/lib/spending-kinds";
import { displayList } from "@/shared/lib/utils/display";
import type { GovernmentPanel, MeasureKind, Ministry } from "@/types";

type MinistryInfo = { name: string; title: string; kinds: SpendingKind[] };

/** O nome de cada pasta e as medidas que o ministro propõe nela. */
export const MINISTRY: Record<Ministry, MinistryInfo> = {
  INFRASTRUCTURE: { name: "Infraestrutura", title: "Ministério da Infraestrutura", kinds: ["PUBLIC_WORKS"] },
  SOCIAL_DEVELOPMENT: {
    name: "Desenvolvimento Social",
    title: "Ministério do Desenvolvimento Social",
    kinds: ["WELFARE_SPENDING"],
  },
  MANAGEMENT: { name: "Gestão", title: "Ministério da Gestão", kinds: ["OPERATING_COST", "SERVANT_RAISE"] },
  PENSIONS: { name: "Previdência", title: "Ministério da Previdência", kinds: ["RETIREE_RAISE"] },
};

/** "custeio e reajuste dos servidores": o que o ministro da pasta propõe, por extenso. */
export const ministryProposes = (ministry: Ministry) =>
  displayList(MINISTRY[ministry].kinds.map((kind) => SPENDING_LABEL[kind].toLowerCase()));

/** O ministro que responde hoje por um tipo de medida, quando a pasta dele está entregue. */
export const ministerOf = (ministers: GovernmentPanel["ministers"], kind: MeasureKind) =>
  ministers.find((minister) => MINISTRY[minister.ministry].kinds.some((ceded) => ceded === kind));

/** A fatia dos pontos da presidência que o ministro leva: "15%". */
export const shareOfPoints = (share: string) => `${Math.round(Number(share) * 100)}%`;

/** Os pontos do mês que passam ao ministro na aprovação de hoje: "cerca de 8 pontos". */
export function ministryPointsLabel(points: string): string {
  const whole = Math.round(Number(points));
  return `cerca de ${whole} ${whole === 1 ? "ponto" : "pontos"}`;
}
