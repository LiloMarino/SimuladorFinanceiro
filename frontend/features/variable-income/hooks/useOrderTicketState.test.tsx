import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import type { OrderPrefill } from "../lib/order-ticket-state";
import { useOrderTicketState } from "./useOrderTicketState";

function Probe({ prefill }: { prefill?: OrderPrefill }) {
  const { ticket } = useOrderTicketState("STOCK", prefill, false);
  return (
    <output>
      {JSON.stringify({
        action: ticket.action,
        execution: ticket.execution,
        triggered: ticket.triggered,
        limit: ticket.limitPrice,
      })}
    </output>
  );
}

const read = (prefill?: OrderPrefill): unknown => {
  const html = renderToStaticMarkup(<Probe {...(prefill ? { prefill } : {})} />);
  return JSON.parse(html.replace(/<\/?output>/g, "").replaceAll("&quot;", '"')) as unknown;
};

describe("boleta aberta pelo hook", () => {
  it("sem clique no livro, abre comprando a mercado", () => {
    expect(read()).toEqual({ action: "buy", execution: "market", triggered: false, limit: null });
  });

  it("o clique do livro presente ao montar já conta como aplicado: a boleta abre limpa", () => {
    const prefill: OrderPrefill = { id: 1, action: "sell", limitPrice: 12.5, source: "Ana" };
    expect(read(prefill)).toEqual({ action: "buy", execution: "market", triggered: false, limit: null });
  });
});
