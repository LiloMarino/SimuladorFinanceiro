import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import type { TradeLock } from "@/shared/hooks/useTradeLock";
import ApiError from "@/shared/lib/models/ApiError";
import { buttonClass, buttonOf, fundAccount, sovereignAccount, textOf } from "@/test/ticket-markup";
import type { FundAccount, OrderPreview } from "@/types";
import type { OrderPrefill } from "../lib/order-ticket-state";
import { OrderTicket } from "./order-ticket";

const stage = vi.hoisted(() => ({
  fund: null as unknown,
  lock: null as unknown,
  result: {} as Record<string, unknown>,
}));

vi.mock("@/shared/hooks/useActiveAccount", () => ({
  useActiveAccount: () => ({ active: stage.fund ?? undefined, fund: stage.fund, accountKey: "personal" }),
}));
vi.mock("@/shared/hooks/useTradeLock", () => ({ useTradeLock: () => stage.lock }));
vi.mock("@/shared/hooks/useAuth", () => ({ useAuth: () => ({ user: { nickname: "Ana" } }) }));
vi.mock("@/shared/hooks/useRealtime", () => ({ useRealtime: () => {} }));
vi.mock("../hooks/queries/usePortfolioPosition", () => ({ usePortfolioPosition: () => ({ data: undefined }) }));
vi.mock("../hooks/queries/useOrderPreview", () => ({ useOrderPreview: () => stage.result }));

const preview: OrderPreview = {
  price: "10.00",
  quantity: "5",
  total: "50.00",
  cash_before: "1000.00",
  cash_after: "950.00",
  max_quantity: "100",
  held: "100",
  reserved: "0",
  lent: "0",
  held_after: "95",
  max_short_quantity: null,
  networth_share_after: "0.01",
  profit: null,
  tax: null,
  tax_parts: [],
  tax_free_cause: null,
  month_sales_before: null,
  month_sales_after: null,
  exemption_limit: "20000.00",
  tax_due_date: null,
  sovereign: null,
  leverage: null,
  fund_leverage: null,
};

const sell: OrderPrefill = { id: 1, action: "sell", kind: "close", quantity: "5" };

type Scene = {
  fund?: FundAccount | null;
  lock?: TradeLock | null;
  result?: Record<string, unknown>;
  prefill?: OrderPrefill;
  compact?: boolean;
};

const render = ({ fund = null, lock = null, result = {}, prefill, compact = false }: Scene) => {
  stage.fund = fund;
  stage.lock = lock;
  stage.result = { preview, refused: null, error: null, isLoading: false, refetch: () => {}, ...result };
  return renderToStaticMarkup(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter>
        <OrderTicket ticker="PETR4" assetClass="STOCK" todayPrice={10} prefill={prefill} compact={compact} />
      </MemoryRouter>
    </QueryClientProvider>,
  );
};

describe("conferência da ordem na boleta de ação", () => {
  it("enquanto confere, avisa e deixa o botão apagado", () => {
    const html = render({ result: { preview: undefined, isLoading: true } });

    expect(html).toContain('<p role="status" class="text-sm text-muted-foreground">Conferindo a ordem…</p>');
    expect(textOf(html)).not.toContain("Não deu para conferir a ordem");
    expect(buttonOf(html, "Comprar PETR4").disabled).toBe(true);
  });

  it("no erro, mostra o texto fixo, a linha técnica e o botão de tentar de novo", () => {
    const error = new ApiError("falhou", 500, null);
    const text = textOf(render({ result: { preview: undefined, error } }));

    expect(text).toContain(
      "Não deu para conferir a ordem Atualize a prévia antes de enviar. Erro 500 · o servidor falhou Tentar de novo",
    );
    expect(text).not.toContain("Conferindo a ordem…");
  });

  it("na recusa, o motivo do servidor entra no lugar do texto fixo, sem linha técnica", () => {
    const text = textOf(render({ result: { preview: undefined, refused: "O mercado está fechado." } }));

    expect(text).toContain("Não deu para conferir a ordem O mercado está fechado. Tentar de novo");
    expect(text).not.toContain("Atualize a prévia antes de enviar.");
  });
});

describe("conta da boleta de ação", () => {
  it("na conta pessoal a compra é verde e a venda é vermelha", () => {
    const buying = buttonOf(render({}), "Comprar PETR4");
    const selling = buttonOf(render({ prefill: sell }), "Vender 5 PETR4 · R$ 50,00");

    expect(buying.className).toBe(buttonClass({ variant: "success", size: "lg-wrap" }));
    expect(selling).toEqual({
      className: buttonClass({ variant: "destructive", size: "lg-wrap" }),
      type: "submit",
      disabled: false,
    });
  });

  it("na gestora o botão leva a cor e o nome da conta", () => {
    const html = render({ fund: fundAccount, prefill: sell });

    expect(buttonOf(html, "Vender PETR4 pela gestora").className).toBe(
      buttonClass({ variant: "fund", size: "lg-wrap" }),
    );
    expect(textOf(html)).toContain("Aurora Gestão");
  });

  it("no Fundo Soberano o botão leva a cor do Governo", () => {
    const html = render({ fund: sovereignAccount, compact: true });

    expect(buttonOf(html, "Comprar pelo Fundo Soberano").className).toBe(
      buttonClass({ variant: "government", size: "default" }),
    );
  });

  it("travada, a boleta fica inerte e o botão apagado", () => {
    const html = render({ lock: { reason: "president", until: "2027-03-31" }, prefill: sell });

    expect(textOf(html)).toContain("Você governa");
    expect(html).toContain('<div inert="" class="grid gap-4 mt-4 opacity-55">');
    expect(buttonOf(html, "Vender 5 PETR4 · R$ 50,00").disabled).toBe(true);
  });
});
