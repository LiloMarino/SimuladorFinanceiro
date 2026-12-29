import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import type { TradeLock } from "@/shared/hooks/useTradeLock";
import ApiError from "@/shared/lib/models/ApiError";
import { buttonClass, buttonOf, fundAccount, sovereignAccount, textOf } from "@/test/ticket-markup";
import type { FundAccount, OptionPreview, OrderAction } from "@/types";
import type { OptionChoice } from "../../lib/option-goals";
import { OptionTicket } from "./option-ticket";

const stage = vi.hoisted(() => ({ fund: null as unknown, lock: null as unknown }));

vi.mock("@/shared/hooks/useActiveAccount", () => ({
  useActiveAccount: () => ({ active: stage.fund ?? undefined, fund: stage.fund, accountKey: "personal" }),
}));
vi.mock("@/shared/hooks/useTradeLock", () => ({ useTradeLock: () => stage.lock }));

const orderOf = (action: OrderAction) => ({
  ticker: "PETR4",
  kind: "CALL" as const,
  strike: "30.00",
  expiry: "2015-03-16",
  action,
  quantity: "100",
});

const choiceOf = (action: OrderAction) =>
  ({
    order: orderOf(action),
    chosen: { code: "PETRC30" },
    quantity: 100,
    lot: 100,
    goal: action === "buy" ? "rise" : "earn",
    kind: "CALL",
    unprotected: 0,
  }) as unknown as OptionChoice;

const previewOf = (action: OrderAction, overrides: Partial<OptionPreview> = {}): OptionPreview => ({
  order: orderOf(action),
  code: "PETRC30",
  refusal: null,
  spot: "28.00",
  price: "1.50",
  premium: action === "buy" ? "-150.00" : "150.00",
  closing: "0",
  opening: "100",
  realized_result: null,
  covered: "100",
  naked: "0",
  guarantee_change: "0.00",
  guarantee: "0.00",
  cash_after: "850.00",
  exercise_chance: "0.30",
  gain_chance: "0.30",
  quantity_after: "100",
  payoff: null,
  with_shares: null,
  held_series: null,
  fund_room: null,
  ...overrides,
});

type Scene = {
  action?: OrderAction;
  fund?: FundAccount | null;
  lock?: TradeLock | null;
  preview?: OptionPreview | undefined;
  checking?: boolean;
  error?: ApiError | null;
};

const render = (scene: Scene) => {
  const { action = "buy", fund = null, lock = null, checking = false, error = null } = scene;
  const preview = "preview" in scene ? scene.preview : previewOf(action);
  stage.fund = fund;
  stage.lock = lock;
  return renderToStaticMarkup(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter>
        <OptionTicket
          ticker="PETR4"
          choice={choiceOf(action)}
          shares={{ total: "100", free: "0" }}
          preview={preview}
          checking={checking}
          error={error}
          onRetry={() => {}}
          onQuantity={() => {}}
        />
      </MemoryRouter>
    </QueryClientProvider>,
  );
};

const STATUS = '<p role="status" class="text-sm text-muted-foreground">Conferindo a ordem…</p>';

describe("conferência da ordem na boleta de opções", () => {
  it("enquanto confere, avisa depois das contas, esconde a recusa antiga e apaga o botão", () => {
    const html = render({ checking: true, preview: previewOf("buy", { refusal: "O caixa não paga." }) });

    expect(html).toContain(STATUS);
    expect(html.indexOf("Caixa depois")).toBeLessThan(html.indexOf(STATUS));
    expect(textOf(html)).not.toContain("O caixa não paga.");
    expect(buttonOf(html, "Comprar 100 por R$ 150,00").disabled).toBe(true);
  });

  it("no erro, mostra o texto fixo e a linha técnica no lugar das contas", () => {
    const text = textOf(render({ error: new ApiError("falhou", 500, null) }));

    expect(text).toContain(
      "Não deu para conferir a ordem Atualize a prévia antes de enviar. Erro 500 · o servidor falhou Tentar de novo",
    );
    expect(text).not.toContain("Caixa depois");
  });

  it("na recusa, o motivo aparece num alerta de atenção", () => {
    const html = render({ preview: previewOf("buy", { refusal: "O caixa não paga." }) });

    expect(html).toContain('role="alert"');
    expect(textOf(html)).toContain("O caixa não paga.");
    expect(buttonOf(html, "Comprar 100 por R$ 150,00").disabled).toBe(true);
  });

  it("a venda descoberta avisa antes da recusa", () => {
    const text = textOf(
      render({ action: "sell", preview: previewOf("sell", { naked: "100", refusal: "Sem saldo." }) }),
    );

    expect(text.indexOf("Você não tem ações livres")).toBeGreaterThan(-1);
    expect(text.indexOf("Você não tem ações livres")).toBeLessThan(text.indexOf("Sem saldo."));
  });
});

describe("conta da boleta de opções", () => {
  it("na conta pessoal a compra é verde e a venda é vermelha", () => {
    const buying = buttonOf(render({}), "Comprar 100 por R$ 150,00");
    const selling = buttonOf(render({ action: "sell" }), "Vender 100 e receber R$ 150,00");

    expect(buying).toEqual({
      className: buttonClass({ variant: "success", size: "lg-wrap" }),
      type: "button",
      disabled: false,
    });
    expect(selling.className).toBe(buttonClass({ variant: "destructive", size: "lg-wrap" }));
  });

  it("na gestora e no Fundo Soberano o botão leva a cor da conta", () => {
    const fund = buttonOf(render({ fund: fundAccount }), "Comprar 100 pela gestora");
    const government = buttonOf(render({ fund: sovereignAccount }), "Comprar 100 pela gestora");

    expect(fund.className).toBe(buttonClass({ variant: "fund", size: "lg-wrap" }));
    expect(government.className).toBe(buttonClass({ variant: "government", size: "lg-wrap" }));
  });

  it("travada, a boleta fica inerte e o botão apagado", () => {
    const html = render({ lock: { reason: "president", until: "2027-03-31" } });

    expect(textOf(html)).toContain("Você governa");
    expect(html).toContain('<div inert="" class="grid gap-4 opacity-55">');
    expect(buttonOf(html, "Comprar 100 por R$ 150,00").disabled).toBe(true);
  });
});
