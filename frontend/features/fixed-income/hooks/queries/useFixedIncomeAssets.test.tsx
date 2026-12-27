import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { renderToStaticMarkup } from "react-dom/server";
import { afterEach, describe, expect, it, vi } from "vitest";
import { queryKeys } from "@/shared/lib/queryKeys";
import type { FixedIncomeOffer, SimulationEvents } from "@/types";
import { useFixedIncomeAssets } from "./useFixedIncomeAssets";

const socket = vi.hoisted(() => ({ notify: undefined as ((data: never) => void) | undefined }));
vi.mock("@/shared/hooks/useRealtime", () => ({
  useRealtime: (_event: string, callback: (data: never) => void) => {
    socket.notify = callback;
  },
}));

const client = new QueryClient();
const key = queryKeys.fixedIncomeList();

const offer = (name: string, bankId: number | null, available: string | null) =>
  ({ asset_uuid: name, name, bank_id: bankId, available }) as FixedIncomeOffer;

function Subscriber() {
  useFixedIncomeAssets();
  return null;
}

const notify = (bankOffers: FixedIncomeOffer[] | null) => {
  client.setQueryData(key, [offer("Tesouro", null, null), offer("CDB do banco", 1, "5000")]);
  renderToStaticMarkup(
    <QueryClientProvider client={client}>
      <Subscriber />
    </QueryClientProvider>,
  );
  const data: SimulationEvents["fixed_assets_update"] = { assets: [], bank_offers: bankOffers };
  socket.notify?.(data as never);
};

afterEach(() => client.clear());

describe("aviso dos títulos de renda fixa", () => {
  it("aplica os títulos de banco na lista sem ler o catálogo de novo", async () => {
    const invalidate = vi.spyOn(client, "invalidateQueries");

    notify([offer("CDB do banco", 1, "1200")]);

    await vi.waitFor(() =>
      expect(client.getQueryData<FixedIncomeOffer[]>(key)?.map((o) => [o.name, o.available])).toEqual([
        ["Tesouro", null],
        ["CDB do banco", "1200"],
      ]),
    );
    expect(invalidate).not.toHaveBeenCalled();
    invalidate.mockRestore();
  });

  it("sem os títulos de banco, o catálogo mudou e a lista é lida de novo", () => {
    const invalidate = vi.spyOn(client, "invalidateQueries");

    notify(null);

    expect(invalidate).toHaveBeenCalledWith({ queryKey: key });
    invalidate.mockRestore();
  });
});
