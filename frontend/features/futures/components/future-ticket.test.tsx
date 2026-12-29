import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import type { TradeLock } from "@/shared/hooks/useTradeLock";
import ApiError from "@/shared/lib/models/ApiError";
import { buttonClass, buttonOf, fundAccount, sovereignAccount, textOf } from "@/test/ticket-markup";
import type { FundAccount, FutureContractPreview, FutureContractsPage, OrderAction } from "@/types";
import { FutureTicket } from "./future-ticket";

const stage = vi.hoisted(() => ({
  fund: null as unknown,
  lock: null as unknown,
  result: {} as Record<string, unknown>,
}));

vi.mock("@/shared/hooks/useActiveAccount", () => ({
  useActiveAccount: () => ({ active: stage.fund ?? undefined, fund: stage.fund, accountKey: "personal" }),
}));
vi.mock("@/shared/hooks/useTradeLock", () => ({ useTradeLock: () => stage.lock }));
vi.mock("../hooks/queries/useFutureContractPreview", () => ({ useFutureContractPreview: () => stage.result }));

const quote: FutureContractsPage["contracts"][number] = {
  contract: "INDEX",
  code: "INDJ15",
  expiry: "2015-04-15",
  sessions_left: 30,
  price: "50000.00",
  buy_price: "50010.00",
  sell_price: "49990.00",
  unit_price: null,
  spot: "49500.00",
  contract_value: "10000.00",
  guarantee: "1500.00",
  per_percent: "100.00",
  held_quantity: "0",
};

const preview: FutureContractPreview = {
  order: { contract: "INDEX", expiry: "2015-04-15", action: "buy", quantity: "2" },
  code: "INDJ15",
  refusal: null,
  price: "50000.00",
  spot: "49500.00",
  contract_value: "20000.00",
  closing: "0",
  opening: "2",
  realized_result: null,
  guarantee_change: "3000.00",
  guarantee: "3000.00",
  cash_after: "7000.00",
  quantity_after: "2",
  rise_result: "200.00",
  fall_result: "-200.00",
  bearable_move: null,
  fund_room: null,
};

type Scene = {
  action?: OrderAction;
  fund?: FundAccount | null;
  lock?: TradeLock | null;
  result?: Record<string, unknown>;
};

const render = ({ action = "buy", fund = null, lock = null, result = {} }: Scene) => {
  stage.fund = fund;
  stage.lock = lock;
  stage.result = { data: preview, error: null, isPlaceholderData: false, refetch: () => {}, ...result };
  return renderToStaticMarkup(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter>
        <FutureTicket quote={quote} action={action} quantity={2} onAction={() => {}} onQuantity={() => {}} />
      </MemoryRouter>
    </QueryClientProvider>,
  );
};

const STATUS = '<p role="status" class="text-sm text-muted-foreground">Conferindo a ordem…</p>';
const BUY = "Comprar 2 contratos da bolsa";
const refused = { ...preview, refusal: "O caixa não cobre a garantia." };

describe("conferência da ordem na boleta de contratos futuros", () => {
  it("enquanto confere, avisa depois das contas, esconde a recusa antiga e apaga o botão", () => {
    const html = render({ result: { data: refused, isPlaceholderData: true } });

    expect(html).toContain(STATUS);
    expect(html.indexOf("Caixa depois")).toBeLessThan(html.indexOf(STATUS));
    expect(textOf(html)).not.toContain("O caixa não cobre a garantia.");
    expect(buttonOf(html, BUY).disabled).toBe(true);
  });

  it("no erro, mostra o texto fixo e a linha técnica no lugar das contas", () => {
    const text = textOf(render({ result: { data: undefined, error: new ApiError("falhou", 500, null) } }));

    expect(text).toContain(
      "Não deu para conferir a ordem Atualize a prévia antes de enviar. Erro 500 · o servidor falhou Tentar de novo",
    );
    expect(text).not.toContain("Caixa depois");
  });

  it("na recusa, o motivo aparece num alerta de atenção", () => {
    const html = render({ result: { data: refused } });

    expect(html).toContain('role="alert"');
    expect(textOf(html)).toContain("O caixa não cobre a garantia.");
    expect(buttonOf(html, BUY).disabled).toBe(true);
  });
});

describe("conta da boleta de contratos futuros", () => {
  it("na conta pessoal a compra é verde e a venda é vermelha", () => {
    const buying = buttonOf(render({}), BUY);
    const selling = buttonOf(render({ action: "sell" }), "Vender 2 contratos da bolsa");

    expect(buying).toEqual({
      className: buttonClass({ variant: "success", size: "lg-wrap" }),
      type: "button",
      disabled: false,
    });
    expect(selling.className).toBe(buttonClass({ variant: "destructive", size: "lg-wrap" }));
  });

  it("na gestora e no Fundo Soberano o botão leva a cor da conta", () => {
    const fund = buttonOf(render({ fund: fundAccount }), "Comprar 2 contratos pela gestora");
    const government = buttonOf(render({ fund: sovereignAccount }), "Comprar 2 contratos pela gestora");

    expect(fund.className).toBe(buttonClass({ variant: "fund", size: "lg-wrap" }));
    expect(government.className).toBe(buttonClass({ variant: "government", size: "lg-wrap" }));
  });

  it("travada, a boleta fica inerte e o botão apagado", () => {
    const html = render({ lock: { reason: "president", until: "2027-03-31" } });

    expect(textOf(html)).toContain("Você governa");
    expect(html).toContain('<div inert="" class="grid gap-4 opacity-55">');
    expect(buttonOf(html, BUY).disabled).toBe(true);
  });
});
