import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";
import { queryKeys } from "@/shared/lib/queryKeys";
import { companyKeys } from "../company-keys";
import { useContributeToCompany } from "./useContributeToCompany";

vi.mock("@/shared/lib/api/apiFetch", () => ({ apiFetch: async () => ({}) }));

describe("aporte na empresa", () => {
  it("renova o painel, a carteira e a renda variável, onde as ações novas aparecem", async () => {
    const queryClient = new QueryClient();
    const invalidate = vi.spyOn(queryClient, "invalidateQueries");
    let contribute: ReturnType<typeof useContributeToCompany> | undefined;
    function Probe() {
      contribute = useContributeToCompany(3);
      return null;
    }
    renderToStaticMarkup(
      <QueryClientProvider client={queryClient}>
        <Probe />
      </QueryClientProvider>,
    );

    await contribute?.mutateAsync({ amount: "100.00" });

    expect(invalidate.mock.calls.map(([filters]) => filters?.queryKey)).toEqual([
      companyKeys.panel(3),
      queryKeys.portfolio(),
      queryKeys.variableIncome(),
    ]);
  });
});
