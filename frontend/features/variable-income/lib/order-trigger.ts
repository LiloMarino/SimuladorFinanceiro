import { displayMoney } from "@/shared/lib/utils/display";
import type { OrderAction, OrderValidity, TriggerDirection } from "@/types";

/** A validade como a tela a nomeia. */
export const VALIDITY_LABEL: Record<OrderValidity, string> = {
  until_canceled: "até cancelar",
  day: "vale hoje",
};

/** O lado do gatilho pelo preço de agora: abaixo dele dispara na queda, acima na alta; igual não é gatilho. */
export function triggerDirectionOf(trigger: number, current: number): TriggerDirection | null {
  if (trigger === current) return null;
  return trigger < current ? "fall" : "rise";
}

/** A frase da regra: "Vende se cair até R$ 18,00 (stop loss)". */
export function triggerSentence(action: OrderAction, direction: TriggerDirection, trigger: number) {
  const verb = action === "buy" ? "Compra" : "Vende";
  const move = direction === "fall" ? "cair" : "subir";
  const tag = action === "sell" ? (direction === "fall" ? " (stop loss)" : " (stop gain)") : "";
  return `${verb} se ${move} até ${displayMoney(trigger)}${tag}`;
}
