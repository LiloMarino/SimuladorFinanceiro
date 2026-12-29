import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { renderToStaticMarkup } from "react-dom/server";
import { afterEach, describe, expect, it, vi } from "vitest";
import { queryKeys } from "@/shared/lib/queryKeys";
import type { FixedIncomeListing, SimulationEvents } from "@/types";
import { useFixedIncomeAssets } from "./useFixedIncomeAssets";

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
const personalKey = queryKeys.fixedIncomeList("personal");
const fundKey = queryKeys.fixedIncomeList(4);

const offer = (name: string) => ({ asset_uuid: name, name }) as FixedIncomeListing;

function Subscriber() {
  useFixedIncomeAssets();
  return null;
}

const notify = (event: SimulationEvents["fixed_income_list_update"]) => {
  client.setQueryData(personalKey, [offer("CDB")]);
  client.setQueryData(fundKey, [offer("CDB")]);
  renderToStaticMarkup(
    <QueryClientProvider client={client}>
      <Subscriber />
    </QueryClientProvider>,
  );
  socket.notify?.(event as never);
};

const namesOf = (key: typeof personalKey) => client.getQueryData<FixedIncomeListing[]>(key)?.map((o) => o.name);

afterEach(() => client.clear());

describe("aviso da lista de renda fixa", () => {
  it("a lista da conta pessoal entra no cache dela, sem tocar na da gestora", async () => {
    notify({ offers: [offer("Debênture")], account: null });

    await vi.waitFor(() => expect(namesOf(personalKey)).toEqual(["Debênture"]));
    expect(namesOf(fundKey)).toEqual(["CDB"]);
  });

  it("a lista de uma gestora entra no cache da gestora", async () => {
    notify({ offers: [], account: 4 });

    await vi.waitFor(() => expect(namesOf(fundKey)).toEqual([]));
    expect(namesOf(personalKey)).toEqual(["CDB"]);
  });
});
