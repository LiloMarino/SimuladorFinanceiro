import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { renderToStaticMarkup } from "react-dom/server";
import { afterEach, describe, expect, it, vi } from "vitest";
import { newsLevelOf } from "@/shared/lib/news-level";
import { queryKeys } from "@/shared/lib/queryKeys";
import type { HeldTickers, News, NotificationSettings } from "@/types";
import { useHeldTickers } from "./useHeldTickers";

const socket = vi.hoisted(() => ({ notify: undefined as ((data: never) => void) | undefined }));
vi.mock("@/shared/hooks/useRealtime", () => ({
  useRealtime: (_event: string, callback: (data: never) => void) => {
    socket.notify = callback;
  },
}));

const client = new QueryClient();
const preferences = {
  news: { STRONG_MOVE: "WINDOW" },
  news_held_only: { STRONG_MOVE: true },
} as unknown as NotificationSettings;
const headline = { news_type: "STRONG_MOVE", tickers: ["PETR4"] } as unknown as News;

function levelOnScreen() {
  function Subscriber() {
    const held = useHeldTickers();
    return <>{newsLevelOf(preferences, headline, held)}</>;
  }
  return renderToStaticMarkup(
    <QueryClientProvider client={client}>
      <Subscriber />
    </QueryClientProvider>,
  );
}

afterEach(() => client.clear());

describe("ativos do jogador no noticiário", () => {
  it("o nível da manchete segue a lista leve de ativos", () => {
    client.setQueryData<HeldTickers>(queryKeys.heldTickers(), { tickers: ["VALE3"] });
    expect(levelOnScreen()).toBe("OFF");

    client.setQueryData<HeldTickers>(queryKeys.heldTickers(), { tickers: ["PETR4"] });
    expect(levelOnScreen()).toBe("WINDOW");
  });

  it("o aviso do servidor troca a lista", async () => {
    client.setQueryData<HeldTickers>(queryKeys.heldTickers(), { tickers: [] });
    expect(levelOnScreen()).toBe("OFF");

    socket.notify?.({ tickers: ["PETR4"] } as never);

    await vi.waitFor(() => expect(levelOnScreen()).toBe("WINDOW"));
  });
});
