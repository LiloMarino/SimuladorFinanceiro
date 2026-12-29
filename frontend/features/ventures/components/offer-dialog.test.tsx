import type { ReactNode } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";
import type { VentureWords } from "../lib/words";
import { OfferDialog } from "./offer-dialog";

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

const words = {
  unit: "ação",
  units: "ações",
  holder: "acionista",
  inEntity: "no banco",
} as unknown as VentureWords;

describe("OfferDialog", () => {
  it("escreve a duração concordando com o número de pregões", () => {
    const html = renderToStaticMarkup(
      <OfferDialog
        open
        onOpenChange={() => {}}
        words={words}
        title="Oferta pública"
        description="Oferta"
        draft={{ text: "", deferred: 0, value: 0, valid: false, setText: () => {} }}
        totalQuotas={1000}
        nav={100}
        sessions={1}
        raised={null}
        control={null}
        pending={false}
        onSubmit={() => {}}
      />,
    );

    expect(html).toContain(">1 pregão<");
  });
});
