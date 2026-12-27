import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { renderToStaticMarkup } from "react-dom/server";
import { afterEach, describe, expect, it, vi } from "vitest";
import type { SimulationEvents } from "@/types";
import { DebentureClaimNotifications } from "./debenture-claim-notifications";

const socket = vi.hoisted(() => ({ listeners: new Map<string, (data: never) => void>() }));
vi.mock("@/shared/hooks/useRealtime", () => ({
  useRealtime: (event: string, callback: (data: never) => void) => {
    socket.listeners.set(event, callback);
  },
}));
const toasts = vi.hoisted(() => ({ warning: vi.fn(), info: vi.fn() }));
vi.mock("sonner", () => ({ toast: toasts }));

const client = new QueryClient();

function notify<E extends "debenture_default" | "debenture_claim_paid">(event: E, data: SimulationEvents[E]) {
  renderToStaticMarkup(
    <QueryClientProvider client={client}>
      <DebentureClaimNotifications />
    </QueryClientProvider>,
  );
  socket.listeners.get(event)?.(data as never);
}

// O formato de reais usa espaço que não quebra a linha; aqui ele vira espaço comum
const shown = (call: unknown) => JSON.stringify(call).replace(/\u00a0/g, " ");

afterEach(() => {
  client.clear();
  vi.clearAllMocks();
});

describe("aviso do calote de debênture", () => {
  const lost: SimulationEvents["debenture_default"] = {
    issuer: "Oi",
    owed: "10000.00",
    cash_offer: "2000.00",
    cash_offer_until: "2020-04-12",
    settles_on: "2021-03-12",
    received: null,
    account: null,
  };

  it("diz quanto se perdeu e as duas escolhas, com as datas", () => {
    notify("debenture_default", lost);

    const text = shown(toasts.warning.mock.calls[0]);
    expect(text).toContain("Calote da Oi: R$ 10.000,00 que você tinha");
    expect(text).toContain("R$ 2.000,00 agora, até 12/04/2020");
    expect(text).toContain("o acordo em 12/03/2021");
  });

  it("no título da gestora, diz que era dela", () => {
    notify("debenture_default", { ...lost, account: 4 });

    expect(shown(toasts.warning.mock.calls[0])).toContain("que a gestora tinha");
  });

  it("na quebra da empresa de um jogador, diz o que ela devia e o que entrou", () => {
    notify("debenture_default", {
      ...lost,
      issuer: "Aura",
      cash_offer: null,
      cash_offer_until: null,
      received: "4000.00",
    });

    const text = shown(toasts.warning.mock.calls[0]);
    expect(text).toContain("A Aura quebrou");
    expect(text).toContain("Dos R$ 10.000,00 que ela te devia, você recebeu R$ 4.000,00.");
  });

  it("o acordo diz o que entrou no caixa e o imposto retido", () => {
    notify("debenture_claim_paid", { issuer: "Oi", received: "3500.00", tax: "120.00", account: null });

    const text = shown(toasts.info.mock.calls[0]);
    expect(text).toContain("Acordo da Oi: R$ 3.500,00 no caixa");
    expect(text).toContain("Já sem R$ 120,00 de imposto");
  });
});
