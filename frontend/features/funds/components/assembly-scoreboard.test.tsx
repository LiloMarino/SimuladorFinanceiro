import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import type { AssemblyCurrent } from "../lib/fund-assembly";
import { AssemblyScoreboard } from "./assembly-scoreboard";

type AutoVote = NonNullable<AssemblyCurrent["bots"]>;

// A linha leva o nome no title; o nome solto também aparece no rótulo da dica
const BOTS_LABEL = 'title="Bots cotistas"';
const MARKET_LABEL = 'title="Formador de mercado"';
const HINT_LABEL = 'aria-label="Como os bots e o formador de mercado votam"';

const autoVote = (overrides: Partial<AutoVote> = {}): AutoVote => ({
  quotas: "300",
  share: "0.3",
  stance: "favor",
  ...overrides,
});

const tally = (): NonNullable<AssemblyCurrent["tally"]> => ({
  in_favor: "400",
  against: "100",
  abstention: "500",
  total: "1000",
  missing_to_win: "0",
});

const assembly = (overrides: Partial<AssemblyCurrent> = {}): AssemblyCurrent => ({
  id: 1,
  agenda: "FEE_INCREASE",
  status: "VOTING",
  convener_player_id: 2,
  convener_nickname: "Ana",
  candidate_player_id: null,
  candidate_nickname: null,
  fee: {
    management_from: "0.015000",
    management_to: "0.020000",
    performance_from: "0.200000",
    performance_to: "0.200000",
  },
  risk_type_change: null,
  merge: null,
  called_on: "2026-11-18",
  started_on: "2026-11-18",
  ends_on: "2026-11-24",
  session: 1,
  sessions: 5,
  tally: tally(),
  voters: [],
  non_voting: "0",
  bots: autoVote(),
  market: autoVote({ quotas: "200", share: "0.2", stance: "against" }),
  my_vote: null,
  can_vote: true,
  ...overrides,
});

const render = (current: AssemblyCurrent) =>
  renderToStaticMarkup(<AssemblyScoreboard assembly={current} tally={current.tally ?? tally()} />);

describe("AssemblyScoreboard", () => {
  it("no aumento de taxa mostra Bots cotistas e formador de mercado em linhas separadas e a dica da regra", () => {
    const html = render(assembly());

    expect(html).toContain(BOTS_LABEL);
    expect(html).toContain(MARKET_LABEL);
    expect(html).toContain(HINT_LABEL);
  });

  it("sem cotas de bots, some a linha dos bots e a do formador de mercado fica", () => {
    const html = render(assembly({ bots: autoVote({ quotas: "0", share: "0" }) }));

    expect(html).not.toContain(BOTS_LABEL);
    expect(html).toContain(MARKET_LABEL);
  });

  it("sem cotas do formador de mercado, some a linha do formador de mercado e a dos bots fica", () => {
    const html = render(assembly({ market: autoVote({ quotas: "0", share: "0" }) }));

    expect(html).toContain(BOTS_LABEL);
    expect(html).not.toContain(MARKET_LABEL);
  });

  it("a dica aparece enquanto o painel traz os dois grupos, mesmo com as cotas de um deles em zero", () => {
    const html = render(assembly({ bots: autoVote({ quotas: "0", share: "0" }) }));

    expect(html).toContain(HINT_LABEL);
  });

  it("sem os grupos no painel não há linhas, nem dica, e o texto diz que bots e formador não votam", () => {
    const html = render(assembly({ bots: null, market: null }));

    expect(html).not.toContain(BOTS_LABEL);
    expect(html).not.toContain(MARKET_LABEL);
    expect(html).not.toContain(HINT_LABEL);
    expect(html).toContain("O formador de mercado e os bots não votam.");
  });

  it("na troca de gestor e na fusão o painel não traz bots nem formador de mercado e as linhas não aparecem", () => {
    for (const agenda of ["REPLACE_MANAGER", "MERGE"] as const) {
      const html = render(assembly({ agenda, fee: null, bots: null, market: null }));

      expect(html).not.toContain(BOTS_LABEL);
      expect(html).not.toContain(MARKET_LABEL);
      expect(html).not.toContain(HINT_LABEL);
    }
  });
});
