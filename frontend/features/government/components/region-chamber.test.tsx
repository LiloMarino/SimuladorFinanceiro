import type { ReactNode } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";
import type { House } from "../lib/house";
import { ElectedHouse } from "./elected-house";
import { RegionChamber } from "./region-chamber";

vi.mock("@/shared/components/info-hint", () => ({
  InfoHint: ({ children }: { children: ReactNode }) => <p>{children}</p>,
}));
vi.mock("@/shared/components/ui/popover", () => ({
  Popover: ({ children }: { children: ReactNode }) => <div>{children}</div>,
  PopoverTrigger: ({ children }: { children: ReactNode }) => <div>{children}</div>,
  PopoverContent: ({ children }: { children: ReactNode }) => <div>{children}</div>,
}));

const text = (node: ReactNode) =>
  renderToStaticMarkup(node)
    .replace(/<!-- -->/g, "")
    .replace(/<[^>]+>/g, " ")
    .replace(/\s+/g, " ");

const blocs = [
  { abbr: "UPR", color: null, seats: 8 },
  { abbr: "PRL", color: "#15803D", seats: 5 },
];

describe("a região no Mapa", () => {
  it("diz quantas cadeiras ela vale e quantas cada partido leva", () => {
    const shown = text(<RegionChamber seats={13} blocs={blocs} elected="2021-10-07" />);

    expect(shown).toContain("13 de 101");
    expect(shown).toContain("UPR 8");
    expect(shown).toContain("PRL 5");
    expect(shown).toContain("Eleitos em");
    expect(shown).toContain("O Norte vale mais no Congresso do que na urna");
  });

  it("antes da 1ª eleição, mostra as cadeiras dos partidos do computador", () => {
    expect(text(<RegionChamber seats={13} blocs={blocs} elected={null} />)).toContain("Antes da 1ª eleição");
  });

  it("avisa quando a casa de hoje foi eleita no país inteiro", () => {
    expect(text(<RegionChamber seats={13} blocs={[]} elected="2021-10-07" />)).toContain("eleita no país inteiro");
  });
});

const bloc = {
  key: 1,
  abbr: "PRL",
  color: "#15803D",
  votes: "100",
  seats: 101,
  previous_seats: null,
  region_seats: { SOUTHEAST: 35, NORTH: 13 },
};

const house = {
  seats: 101,
  blocs: [bloc],
  below: [],
  slates: [],
  barrier: "0.05",
  takes_office: null,
  last_quotient: "2.50",
  next_quotient: "2.47",
  next_region: "NORTH",
  regions: [
    { region: "SOUTHEAST", name: "Sudeste", seats: 35 },
    { region: "NORTH", name: "Norte", seats: 13 },
  ],
} as unknown as House;

describe("como os votos viraram cadeiras", () => {
  it("mostra as cadeiras por região e a cadeira mais disputada", () => {
    const shown = text(<ElectedHouse house={house} />);

    expect(shown).toContain("Sudeste 35 35");
    expect(shown).toContain("A cadeira mais disputada foi no Norte");
    expect(shown).toContain("0,03 ponto");
  });

  it("na casa apurada no país inteiro, explica a conta do país", () => {
    const whole = { ...house, regions: [], next_region: null } as House;

    const shown = text(<ElectedHouse house={whole} />);

    expect(shown).toContain("As 101 maiores divisões");
    expect(shown).not.toContain("região");
  });
});
