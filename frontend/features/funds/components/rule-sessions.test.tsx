import type { ReactNode } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";
import type { FundDetails } from "@/types";
import { ConveneCard } from "./convene-card";
import { ConveneDialog } from "./convene-dialog";
import { OfferDialog } from "./offer-dialog";

vi.mock("@/features/ventures/components/convene-dialog", () => ({
  ConveneDialog: ({ description, inviteSessions }: { description: ReactNode; inviteSessions: number }) => (
    <p>
      {description} convite={inviteSessions}
    </p>
  ),
}));
vi.mock("@/features/ventures/components/offer-dialog", () => ({
  OfferDialog: ({ description, sessions }: { description: ReactNode; sessions: number }) => (
    <p>
      {description} prazo={sessions}
    </p>
  ),
}));
vi.mock("@/shared/hooks/useAuth", () => ({ useAuth: () => ({ user: { nickname: "Ana" } }) }));
vi.mock("@/shared/hooks/queries/useRoomPlayers", () => ({ useRoomPlayers: () => ({ data: [] }) }));
vi.mock("../hooks/mutations/useConveneAssembly", () => ({ useConveneAssembly: () => ({ isPending: false }) }));
vi.mock("../hooks/mutations/useOpenFundOffer", () => ({ useOpenFundOffer: () => ({ isPending: false }) }));

const fund = {
  quotas: "1000",
  share_rules: { invite_sessions: 7 },
  assembly: { my_quotas: "0", options: [] },
} as unknown as FundDetails;

const nothing = () => {};

describe("os prazos da gestora vêm das regras da partida", () => {
  it("o do convite, na pauta da troca de gestor", () => {
    const html = renderToStaticMarkup(
      <ConveneCard
        fund={fund}
        onConveneSwap={nothing}
        onProposeFee={nothing}
        onProposeRiskType={nothing}
        onProposeMerge={nothing}
      />,
    );

    expect(html).toContain("aceita o convite em até 7 pregões");
  });

  it("o da votação, no diálogo que convoca a assembleia", () => {
    const html = renderToStaticMarkup(
      <ConveneDialog
        open
        onOpenChange={nothing}
        fundId={1}
        fundName="Aurora"
        managerNickname="Bia"
        sessions={8}
        inviteSessions={3}
      />,
    );

    expect(html).toContain("Os cotistas votam por 8 pregões");
    expect(html.replace(/<!-- -->/g, "")).toContain("convite=3");
  });

  it("o da oferta, no diálogo que abre a oferta, concordando no singular", () => {
    const html = renderToStaticMarkup(
      <OfferDialog
        open
        onOpenChange={nothing}
        fundId={1}
        fundName="Aurora"
        nav={100}
        sessions={1}
        managerQuotas={600}
        totalQuotas={1000}
        investorMoney={null}
        riskType="CONSERVATIVE"
      />,
    ).replace(/<!-- -->/g, "");

    expect(html).toContain("A sala tem 1 pregão para comprar");
    expect(html).toContain("prazo=1");
  });
});
