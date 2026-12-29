import type { ReactNode } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";
import type { GovernmentPanel } from "@/types";
import { ImpeachmentAlert } from "./impeachment-alert";
import { ImpeachmentFloor } from "./impeachment-floor";
import { ImpeachmentRequestCard } from "./impeachment-request-card";
import { RequestImpeachmentCard } from "./request-impeachment-card";

vi.mock("@/shared/components/info-hint", () => ({
  InfoHint: ({ children }: { children: ReactNode }) => <p>{children}</p>,
}));
vi.mock("./vote-dialog", () => ({ VoteDialog: () => null }));
vi.mock("../hooks/mutations/useRequestImpeachment", () => ({
  useRequestImpeachment: () => ({ isPending: false, mutate: () => {} }),
}));

// Uma casa de 9 cadeiras: os números do texto só podem ter vindo do painel
const house = { seats: 9, majority: 5, impeachment_votes: 7 } as GovernmentPanel["congress"]["house"];

const panel = {
  congress: { house },
  term: null,
  approval: {
    value: 30,
    target: 28,
    floor: 35,
    low_streak: 1,
    impeachment_months: 6,
    in_grace: false,
    floor_applies: true,
    grace_until: "2027-01-31",
    closes_on: "2027-03-31",
    history: [{ date: "2027-01-31" }, { date: "2027-02-28" }],
  },
} as unknown as GovernmentPanel;

const request = {
  president: "Rui",
  party: null,
  opened: "2027-03-01",
  vote_day: "2027-03-10",
  vote: { needed: 7, pass_chance: null },
} as unknown as NonNullable<GovernmentPanel["congress"]["impeachment_request"]>;

const text = (node: ReactNode) =>
  renderToStaticMarkup(node)
    .replace(/<!-- -->/g, "")
    .replace(/<[^>]+>/g, "");

describe("os votos do impeachment vêm do painel", () => {
  it("no aviso ao presidente", () => {
    expect(text(<ImpeachmentAlert panel={panel} />)).toContain("com 7 de 9 votos Sim");
  });

  it("na regra do piso", () => {
    expect(text(<ImpeachmentFloor panel={panel} />)).toContain("que a casa vota com 7 de 9 cadeiras");
  });

  it("no pedido aberto", () => {
    expect(text(<ImpeachmentRequestCard request={request} seats={house.seats} />)).toContain(
      "7 das 9 cadeiras precisam votar Sim",
    );
  });

  it("no cartão que abre o pedido", () => {
    expect(text(<RequestImpeachmentCard canRequest block={null} house={house} />)).toContain(
      "7 das 9 cadeiras precisam votar Sim",
    );
  });
});
