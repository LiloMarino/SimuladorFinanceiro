import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { renderToStaticMarkup } from "react-dom/server";
import { afterEach, describe, expect, it, vi } from "vitest";
import { queryKeys } from "@/shared/lib/queryKeys";
import type { DebentureMarket } from "@/types";
import { MARKET } from "../../test/fixtures";
import { useDebentureMarket } from "./useDebentureMarket";

const socket = vi.hoisted(() => ({ notify: undefined as ((data: never) => void) | undefined }));
const account = vi.hoisted(() => ({ key: "personal" as "personal" | number }));
vi.mock("@/shared/hooks/useRealtime", () => ({
  useRealtime: (_event: string, callback: (data: never) => void) => {
    socket.notify = callback;
  },
}));
vi.mock("@/shared/hooks/useActiveAccount", () => ({
  useActiveAccount: () => ({ accountKey: account.key, fund: null }),
}));

const client = new QueryClient();
const key = queryKeys.debentures();

function Subscriber() {
  useDebentureMarket({ enabled: false });
  return null;
}

const notify = (market: DebentureMarket) => {
  client.setQueryData<DebentureMarket>(key, { offers: [], holdings: [], claims: [] });
  renderToStaticMarkup(
    <QueryClientProvider client={client}>
      <Subscriber />
    </QueryClientProvider>,
  );
  socket.notify?.(market as never);
};

afterEach(() => {
  client.clear();
  account.key = "personal";
});

describe("aviso das debêntures", () => {
  it("aplica o mercado novo no cache da conta pessoal", async () => {
    notify(MARKET);
    await vi.waitFor(() => expect(client.getQueryData<DebentureMarket>(key)?.offers).toHaveLength(2));
  });

  it("com uma gestora ativa, o aviso da conta pessoal não entra no cache", async () => {
    account.key = 4;
    notify(MARKET);
    await new Promise((resolve) => setTimeout(resolve, 10));
    expect(client.getQueryData<DebentureMarket>(key)?.offers).toHaveLength(0);
  });
});
