import { MutationObserver, QueryClient, QueryObserver } from "@tanstack/react-query";
import { toast } from "sonner";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import * as api from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { submitOrderOptions } from "./useSubmitOrder";

const client = new QueryClient();

describe("envio da ordem", () => {
  beforeEach(() => {
    vi.spyOn(api, "apiFetch").mockResolvedValue({ order_id: "a", status: "OPEN", quantity: "0", total: "0" });
    vi.spyOn(toast, "info").mockImplementation(() => "");
  });
  afterEach(() => vi.restoreAllMocks());

  it("libera a mutation quando o servidor confirma, com a releitura ainda em andamento", async () => {
    const refetchStarted = vi.fn();
    // Uma query ativa cuja releitura nunca termina
    const query = new QueryObserver(client, {
      initialData: "anterior",
      queryKey: queryKeys.orderPreview("PETR4"),
      queryFn: () => {
        refetchStarted();
        return new Promise(() => undefined);
      },
    });
    const unsubscribe = query.subscribe(() => undefined);
    refetchStarted.mockClear();

    const mutation = new MutationObserver(client, submitOrderOptions(client, "PETR4"));
    await expect(
      mutation.mutate({
        action: "buy",
        type: "limit",
        quantity: "1",
        limit_price: 10,
        validity: "until_canceled",
        leveraged: false,
      }),
    ).resolves.toBeDefined();

    expect(mutation.getCurrentResult().isPending).toBe(false);
    await vi.waitFor(() => expect(refetchStarted).toHaveBeenCalled());
    unsubscribe();
  });
});
