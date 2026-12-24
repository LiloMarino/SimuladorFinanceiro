import { describe, expect, it } from "vitest";
import type { ElectionRound } from "@/types";
import {
  belowBarrierSentence,
  closeEdition,
  editionState,
  firstRoundLine,
  INITIAL_EDITION,
  runoffLine,
  stillCanDeclare,
} from "./result-edition";

describe("editionState", () => {
  it("cada pausa por notícia abre a sua edição", () => {
    for (const reason of ["FIRST_ROUND_RESULT", "RUNOFF_RESULT", "IMPEACHMENT"] as const) {
      expect(editionState(INITIAL_EDITION, reason).open).toBe(reason);
    }
  });

  it("outra pausa ou a partida correndo não abrem nada", () => {
    expect(editionState(INITIAL_EDITION, null)).toBe(INITIAL_EDITION);
    expect(editionState(INITIAL_EDITION, "HOST").open).toBeNull();
    expect(editionState(INITIAL_EDITION, undefined)).toBe(INITIAL_EDITION);
  });

  it("recarregar com a partida pausada pelo impeachment reabre a edição", () => {
    expect(editionState(INITIAL_EDITION, "IMPEACHMENT").open).toBe("IMPEACHMENT");
  });

  it("o play de outro jogador e uma nova pausa não fecham o que está na tela", () => {
    const open = editionState(INITIAL_EDITION, "FIRST_ROUND_RESULT");
    const running = editionState(open, null);
    expect(running.open).toBe("FIRST_ROUND_RESULT");
    expect(editionState(running, "HOST").open).toBe("FIRST_ROUND_RESULT");
  });

  it("fechada, só volta com a próxima notícia", () => {
    const closed = closeEdition(editionState(INITIAL_EDITION, "FIRST_ROUND_RESULT"));
    expect(editionState(closed, "FIRST_ROUND_RESULT").open).toBeNull();
    expect(editionState(closed, null).open).toBeNull();
    expect(editionState(closed, "RUNOFF_RESULT").open).toBe("RUNOFF_RESULT");
    expect(editionState(editionState(closed, null), "FIRST_ROUND_RESULT").open).toBe("FIRST_ROUND_RESULT");
  });
});

describe("stillCanDeclare", () => {
  const transfer = (party_id: number, declared: boolean) => ({ party_id, declared });
  const party = (id: number, founder: string | null) => ({ id, abbr: `P${id}`, founder });
  const panel = (canDeclare: boolean) =>
    ({
      runoff_race: { can_declare: canDeclare, transfers: [transfer(1, false), transfer(2, true), transfer(3, false)] },
      parties: [party(1, "Duda"), party(2, "Lia"), party(3, null)],
      my_party: { party_id: 1 },
    }) as unknown as Parameters<typeof stillCanDeclare>[0];

  it("lista o partido de jogador que ainda não declarou; quem declarou e o do computador ficam fora", () => {
    expect(stillCanDeclare(panel(false)).map((item) => item.id)).toEqual([1]);
  });

  it("o partido de quem vê e pode declarar fica na linha própria", () => {
    expect(stillCanDeclare(panel(true))).toEqual([]);
  });
});

describe("firstRoundLine", () => {
  const places = { best: { name: "Sergipe", value: 14.8 }, worst: { name: "Santa Catarina", value: 2.1 } };

  it("conta os votos, o destino e os lugares", () => {
    expect(firstRoundLine({ share: "0.057", millions: 8.9, out: true, ...places })).toEqual({
      lead: "Seu partido teve 5,7%",
      rest: ", ou 8,9 milhões de votos, e ficou fora do 2º turno. Foi melhor em Sergipe (14,8%) e pior em Santa Catarina (2,1%).",
    });
  });

  it("sem o mapa, fica a fatia e o destino", () => {
    expect(firstRoundLine({ share: "0.057", millions: null, out: true, best: null, worst: null }).rest).toBe(
      " e ficou fora do 2º turno.",
    );
  });
});

describe("runoffLine", () => {
  const row = (party_id: number, abbr: string, share: string, name: string) => ({
    party_id,
    abbr,
    share,
    candidate: { name, nickname: name, color: null },
  });
  const result = (winner: number, declarations: ElectionRound["declarations"] = []) =>
    ({
      winner,
      finalists: [1, 2],
      parties: [row(1, "PXV", "0.491", "Rafa"), row(2, "FDC", "0.509", "Bia")],
      declarations,
    }) as unknown as ElectionRound;
  const first = { parties: [row(3, "VIA", "0.057", "Duda")] } as unknown as ElectionRound;
  const line = (round: ElectionRound, partyId: number, isFounder = true) =>
    runoffLine({ result: round, first, partyId, isFounder, nickname: "Duda", millions: 70 });

  it("diz o resultado ao finalista", () => {
    expect(line(result(2), 2)).toBe("Seu partido venceu o 2º turno com 50,9% dos votos válidos, ou 70 milhões.");
    expect(line(result(2), 1)).toBe("Seu partido teve 49,1%, ou 70 milhões de votos, e perdeu o 2º turno.");
  });

  it("diz ao eliminado o que ele declarou", () => {
    const declared = (endorsed_party_id: number | null) => [
      { date: "2022-10-10", party_id: 3, nickname: "Duda", endorsed_party_id },
    ];
    expect(line(result(2, declared(2)), 3)).toBe(
      "Seu partido ficou fora do 2º turno. Você declarou apoio a Bia (FDC).",
    );
    expect(line(result(2, declared(null)), 3)).toBe(
      "Seu partido ficou fora do 2º turno. Você declarou neutralidade, e os eleitores dele se dividiram.",
    );
    expect(line(result(2), 3, false)).toBe(
      "Seu partido ficou fora do 2º turno. O VIA não declarou apoio, e os eleitores dele se dividiram.",
    );
  });

  it("quem não disputou o 1º turno não tem linha", () => {
    expect(line(result(2), 9)).toBeNull();
  });
});

describe("belowBarrierSentence", () => {
  it("nomeia quem ficou abaixo da cláusula e as cadeiras perdidas", () => {
    expect(belowBarrierSentence([{ abbr: "ACI", previous_seats: 6 }], "0.05")).toBe(
      "O ACI teve menos de 5% dos votos e perdeu as 6 cadeiras.",
    );
    expect(
      belowBarrierSentence(
        [
          { abbr: "ACI", previous_seats: 0 },
          { abbr: "UPR", previous_seats: null },
        ],
        "0.05",
      ),
    ).toBe("ACI e UPR tiveram menos de 5% dos votos e ficaram fora da casa.");
    expect(belowBarrierSentence([], "0.05")).toBeNull();
  });
});
