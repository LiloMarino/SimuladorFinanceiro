import { QueryClientProvider } from "@tanstack/react-query";
import type { ReactElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";
import { findElements } from "@/layouts/partial/element-tree";
import { queryClient } from "@/shared/lib/queryClient";
import { TradeLockNotice } from "./trade-lock-notice";
import { TurnOffAutomaticButton } from "./turn-off-automatic-button";

// O botão tem a conta e as leituras dele; o aviso só decide o que entrega a ele
vi.mock("./turn-off-automatic-button", () => ({ TurnOffAutomaticButton: () => null }));

function renderNotice(lock: Parameters<typeof TradeLockNotice>[0]["lock"]) {
  let tree: ReactElement | null = null;
  function Probe() {
    tree = TradeLockNotice({ lock });
    return null;
  }
  renderToStaticMarkup(
    <QueryClientProvider client={queryClient}>
      <Probe />
    </QueryClientProvider>,
  );
  return findElements(tree, (element) => element.type === TurnOffAutomaticButton)[0];
}

describe("aviso de boleta travada pelo automático", () => {
  it("na conta pessoal o botão vem sem fim de mandato", () => {
    expect(renderNotice({ reason: "automatic" })?.props["mandateEnd"]).toBeNull();
  });

  it("na gestora o botão leva o fim do mandato que congela a carteira", () => {
    const button = renderNotice({ reason: "fund-automatic", name: "Aurora Gestão", until: "2027-03-31" });

    expect(button?.props["mandateEnd"]).toBe("2027-03-31");
  });

  it("os outros bloqueios não têm o botão", () => {
    expect(renderNotice({ reason: "president", until: "2027-03-31" })).toBeUndefined();
  });
});
