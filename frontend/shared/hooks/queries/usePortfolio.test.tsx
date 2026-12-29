import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { renderToStaticMarkup } from "react-dom/server";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { usePortfolio } from "./usePortfolio";

const subscribed = vi.hoisted(() => new Map<string, boolean>());
vi.mock("@/shared/hooks/useRealtime", () => ({
  useRealtime: (event: string, _callback: unknown, enabled = true) => {
    subscribed.set(event, enabled);
  },
}));
vi.mock("@/shared/hooks/useActiveAccount", () => ({ useActiveAccount: () => ({ accountKey: "personal" }) }));

function mount(options?: Parameters<typeof usePortfolio>[0]) {
  function Screen() {
    usePortfolio(options);
    return null;
  }
  renderToStaticMarkup(
    <QueryClientProvider client={new QueryClient()}>
      <Screen />
    </QueryClientProvider>,
  );
}

beforeEach(() => subscribed.clear());

describe("assinatura da carteira", () => {
  it("a tela que mostra a carteira assina o aviso do pregão", () => {
    mount();
    expect(subscribed.get("portfolio_update")).toBe(true);
  });

  it("o diálogo fechado não assina, e o servidor não monta a carteira por causa dele", () => {
    mount({ enabled: false });
    expect(subscribed.get("portfolio_update")).toBe(false);
  });
});
