import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { OrderLimitField, OrderTriggerField } from "./order-ticket-fields";

/** O dinheiro sai com espaço fixo; o texto se compara com espaço comum. */
const text = (markup: string) =>
  markup
    .replace(/<[^>]+>/g, "")
    .replace(/&nbsp;|\s/g, " ")
    .replace(/\s+/g, " ");

const noop = () => undefined;

const trigger = (execution: "market" | "limit") =>
  text(
    renderToStaticMarkup(
      <OrderTriggerField
        execution={execution}
        action="buy"
        value="22,00"
        triggerPrice={22}
        direction="rise"
        todayPrice={20}
        dispatch={noop}
      />,
    ),
  );

const limit = (afterTrigger: boolean, selling: boolean) =>
  text(
    renderToStaticMarkup(
      <OrderLimitField
        value="22,50"
        limitPrice={22.5}
        selling={selling}
        todayPrice={20}
        pickSource={null}
        afterTrigger={afterTrigger}
        dispatch={noop}
      />,
    ),
  );

describe("campos do gatilho e do limite", () => {
  it("a stop limitada diz o gatilho e que depois ele vira uma ordem limitada; a stop a mercado, que executa a mercado", () => {
    expect(trigger("limit")).toContain("Compra se subir até R$ 22,00");
    expect(trigger("limit")).toContain("a ordem vira uma ordem limitada");
    expect(trigger("market")).toContain("a ordem executa a mercado");
  });

  it("depois do gatilho o campo se chama 'Preço limite depois do gatilho' e diz o limite da compra e da venda", () => {
    expect(limit(true, false)).toContain("Preço limite depois do gatilho");
    expect(limit(true, false)).toContain("Depois do gatilho, compra a R$ 22,50 ou menos.");
    expect(limit(true, true)).toContain("Depois do gatilho, vende a R$ 22,50 ou mais.");
  });

  it("sem gatilho o campo é só 'Preço limite'", () => {
    const plain = limit(false, false);
    expect(plain).toContain("Preço limite");
    expect(plain).not.toContain("depois do gatilho");
  });
});
