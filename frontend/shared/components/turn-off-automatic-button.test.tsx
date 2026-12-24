import { QueryClientProvider } from "@tanstack/react-query";
import type { ReactElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { afterEach, describe, expect, it, vi } from "vitest";
import { click, findElements } from "@/layouts/partial/element-tree";
import { StrategyModeDialog } from "@/shared/components/strategy-mode-dialog";
import { Button } from "@/shared/components/ui/button";
import { queryClient } from "@/shared/lib/queryClient";
import type { FundAccount } from "@/types";
import { TurnOffAutomaticButton } from "./turn-off-automatic-button";

const personal: FundAccount = {
  fund_id: null,
  name: "Conta pessoal",
  ticker: null,
  cash: "1000.00",
  frozen_until: null,
  automatic: false,
  eliminated_on: null,
  eliminated_by_break: false,
  role: null,
};
const aurora: FundAccount = {
  fund_id: 3,
  name: "Aurora Gestão",
  ticker: "AURO11",
  cash: "96300.00",
  frozen_until: null,
  automatic: true,
  eliminated_on: null,
  eliminated_by_break: false,
  role: "manager",
};

// A conta no topo é a que o teste escolhe; o resto do hook (partida, lista de contas) não entra na conta
const topAccount = vi.hoisted(() => ({ current: undefined as unknown }));
vi.mock("@/shared/hooks/useActiveAccount", () => ({
  useActiveAccount: () => {
    const active = topAccount.current as FundAccount;
    return { active, fund: active.fund_id === null ? null : active };
  },
}));

afterEach(() => {
  queryClient.clear();
  vi.unstubAllGlobals();
});

/** Renderiza o botão com a conta escolhida e devolve a árvore dele, como o jogador a vê. */
function renderButton(account: FundAccount, mandateEnd: string | null = null) {
  topAccount.current = account;

  let tree: ReactElement | null = null;
  function Probe() {
    tree = TurnOffAutomaticButton({ mandateEnd });
    return null;
  }
  renderToStaticMarkup(
    <QueryClientProvider client={queryClient}>
      <Probe />
    </QueryClientProvider>,
  );
  return tree;
}

const dialogOf = (tree: ReactElement | null) =>
  findElements(tree, (element) => element.type === StrategyModeDialog)[0] as ReactElement<
    Parameters<typeof StrategyModeDialog>[0]
  >;

describe("botão de desligar o automático", () => {
  it("o clique só pede a confirmação: nada vai ao servidor até ela", () => {
    const fetch = vi.fn();
    vi.stubGlobal("fetch", fetch);
    const tree = renderButton(personal);

    click(findElements(tree, (element) => element.type === Button)[0]);

    expect(fetch).not.toHaveBeenCalled();
    expect(dialogOf(tree).props.change).toBeNull();
  });

  it("na gestora o diálogo leva a gestora e o fim do mandato", () => {
    const tree = renderButton(aurora, "2027-03-31");

    expect(dialogOf(tree).props.fund).toEqual(aurora);
    expect(dialogOf(tree).props.mandateEnd).toBe("2027-03-31");
  });

  it("confirmar na gestora desliga o automático da gestora", async () => {
    const fetch = vi.fn().mockResolvedValue(new Response(null, { status: 204 }));
    vi.stubGlobal("fetch", fetch);
    const tree = renderButton(aurora);

    dialogOf(tree).props.onConfirm({ kind: "manual" });

    await vi.waitFor(() => expect(fetch).toHaveBeenCalled());
    const [url, init] = fetch.mock.calls[0] as [string, RequestInit];
    expect({ url, method: init.method, body: JSON.parse(init.body as string) as unknown }).toEqual({
      url: "/api/funds/3/strategy",
      method: "PUT",
      body: { key: null, params: {} },
    });
  });

  it("confirmar na conta pessoal desliga o automático pessoal", async () => {
    const fetch = vi.fn().mockResolvedValue(new Response(null, { status: 204 }));
    vi.stubGlobal("fetch", fetch);
    const tree = renderButton(personal);

    dialogOf(tree).props.onConfirm({ kind: "manual" });

    await vi.waitFor(() => expect(fetch).toHaveBeenCalled());
    const [url, init] = fetch.mock.calls[0] as [string, RequestInit];
    expect({ url, method: init.method, body: JSON.parse(init.body as string) as unknown }).toEqual({
      url: "/api/strategies/me",
      method: "PUT",
      body: { key: null, params: {} },
    });
  });
});
