import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { renderToStaticMarkup } from "react-dom/server";
import { afterEach, describe, expect, it, vi } from "vitest";
import { queryKeys } from "@/shared/lib/queryKeys";
import type { DebentureMarket, SimulationEvents } from "@/types";
import { MARKET } from "../../test/fixtures";
import { useDebentureMarket } from "./useDebentureMarket";

const socket = vi.hoisted(() => ({ notify: undefined as ((data: never) => void) | undefined }));
vi.mock("@/shared/hooks/useRealtime", () => ({
  useRealtime: (_event: string, callback: (data: never) => void) => {
    socket.notify = callback;
  },
}));
vi.mock("@/shared/hooks/useActiveAccount", () => ({
  useActiveAccount: () => ({ accountKey: "personal", fund: null }),
}));

const client = new QueryClient();
const personalKey = queryKeys.debentureMarket("personal");
const fundKey = queryKeys.debentureMarket(4);
const EMPTY: DebentureMarket = { offers: [], holdings: [], claims: [] };

function Subscriber() {
  useDebentureMarket({ enabled: false });
  return null;
}

const notify = (event: SimulationEvents["debentures_update"]) => {
  client.setQueryData<DebentureMarket>(personalKey, EMPTY);
  client.setQueryData<DebentureMarket>(fundKey, EMPTY);
  renderToStaticMarkup(
    <QueryClientProvider client={client}>
      <Subscriber />
    </QueryClientProvider>,
  );
  socket.notify?.(event as never);
};

const offersOf = (key: typeof personalKey) => client.getQueryData<DebentureMarket>(key)?.offers;

afterEach(() => client.clear());

describe("aviso das debêntures", () => {
  it("sem gestora no aviso, o mercado novo entra na conta pessoal", async () => {
    notify({ market: MARKET, account: null });
    await vi.waitFor(() => expect(offersOf(personalKey)).toHaveLength(2));
    expect(offersOf(fundKey)).toHaveLength(0);
  });

  it("o mercado da gestora entra só na conta dela", async () => {
    notify({ market: MARKET, account: 4 });
    await vi.waitFor(() => expect(offersOf(fundKey)).toHaveLength(2));
    expect(offersOf(personalKey)).toHaveLength(0);
  });
});
