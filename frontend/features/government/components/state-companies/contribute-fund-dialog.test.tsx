import type { ReactNode } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";
import type { House } from "../../lib/house";
import { ContributeFundDialog } from "./contribute-fund-dialog";

vi.mock("@/shared/components/ui/dialog", () => {
  const Pass = ({ children }: { children?: ReactNode }) => <div>{children}</div>;
  return {
    Dialog: Pass,
    DialogBody: Pass,
    DialogContent: Pass,
    DialogDescription: Pass,
    DialogFooter: Pass,
    DialogHeader: Pass,
    DialogTitle: Pass,
  };
});
vi.mock("../measure-budget-effect", () => ({ MeasureBudgetEffect: () => null }));
vi.mock("../../hooks/mutations/useProposeMeasure", () => ({
  useProposeMeasure: () => ({ isPending: false, isError: false, mutate: () => {} }),
}));
// A prévia chega pronta, como depois de o jogador digitar o valor
vi.mock("react-hook-form", async (original) => ({
  ...(await original<typeof import("react-hook-form")>()),
  useWatch: () => ({ value: "1.000,00" }),
}));
vi.mock("../../hooks/queries/useSovereignContributionPreview", () => ({
  useSovereignContributionPreview: () => ({
    isError: false,
    data: {
      cash_before: "0",
      cash_after: "1000",
      measure: { budget: null, vote_date: "2027-03-10", effective: "2027-04-09" },
    },
  }),
}));

describe("ContributeFundDialog", () => {
  it("diz a maioria e as cadeiras da casa que recebeu", () => {
    const html = renderToStaticMarkup(
      <ContributeFundDialog
        open
        onOpenChange={() => {}}
        vigenceDays={30}
        house={{ seats: 9, majority: 5, impeachment_votes: 7 } as House}
      />,
    ).replace(/<!-- -->/g, "");

    expect(html).toContain("Passa com 5 votos Sim de 9");
  });
});
