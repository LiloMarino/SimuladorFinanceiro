import { describe, expect, it } from "vitest";
import {
  bySeats,
  causeLabel,
  chanceLabel,
  followsPartner,
  outlook,
  outlookLabel,
  partySeats,
  rangeLabel,
  resultLabel,
  seatChange,
  seatShare,
  shareOfVotes,
  unguidedCount,
  unguidedDeadline,
  voteSeats,
  type Bloc,
  type Vote,
} from "./house";

const bloc = (overrides: Partial<Bloc>): Bloc => ({
  key: 1,
  party_id: 1,
  abbr: "PRL",
  name: "Partido",
  color: "#15803D",
  is_computer: false,
  votes: "25",
  seats: 3,
  previous_seats: null,
  governing: false,
  votes_cast: 0,
  yes_share: null,
  defection_share: null,
  is_mine: false,
  federation_id: null,
  orienting_party_id: null,
  ...overrides,
});

const blocVote = (overrides: Partial<Vote["blocs"][number]>): Vote["blocs"][number] => ({
  key: 1,
  abbr: "PRL",
  color: "#15803D",
  seats: 4,
  orientation: true,
  guided: false,
  expected_defectors: 1,
  yes: null,
  no: null,
  defected: null,
  cause: null,
  cause_share: null,
  by_deal: false,
  ...overrides,
});

const vote = (blocs: Vote["blocs"], overrides: Partial<Vote> = {}): Vote => ({
  blocs,
  needed: 51,
  yes: null,
  no: null,
  defected: null,
  low: null,
  high: null,
  pass_chance: null,
  guide: null,
  own_bloc: null,
  ...overrides,
});

describe("rangeLabel", () => {
  it("mostra a faixa, ou um número só quando ela fecha", () => {
    expect(rangeLabel(53, 60)).toBe("53 a 60");
    expect(rangeLabel(55, 55)).toBe("55");
    expect(rangeLabel(null, null)).toBe("—");
  });
});

describe("outlook", () => {
  it("passa a partir de 90 em cada 100 e cai até 10", () => {
    expect(outlook({ pass_chance: 0.9 })).toBe("passes");
    expect(outlook({ pass_chance: 0.89 })).toBe("open");
    expect(outlook({ pass_chance: 0.11 })).toBe("open");
    expect(outlook({ pass_chance: 0.1 })).toBe("falls");
    expect(outlook({ pass_chance: null })).toBe("open");
  });
});

describe("chanceLabel", () => {
  it("diz a chance em cada 100", () => {
    expect(chanceLabel(0.8)).toBe("Passa em 80 de cada 100");
    expect(chanceLabel(0.99)).toBe("Passa em 99 de cada 100");
    expect(chanceLabel(0.01)).toBe("Passa em 1 de cada 100");
    expect(outlookLabel({ pass_chance: 0.8 })).toBe("Passa em 80 de cada 100");
  });

  it("só diz que passa ou cai com a chance exata", () => {
    expect(chanceLabel(1)).toBe("Passa");
    expect(chanceLabel(0)).toBe("Cai");
    expect(chanceLabel(0.999999999999)).toBe("Passa em mais de 99 de cada 100");
    expect(chanceLabel(0.991)).toBe("Passa em mais de 99 de cada 100");
    expect(chanceLabel(1e-12)).toBe("Passa em menos de 1 de cada 100");
    expect(chanceLabel(0.009)).toBe("Passa em menos de 1 de cada 100");
  });
});

describe("resultLabel", () => {
  it("põe o lado vencedor primeiro", () => {
    expect(resultLabel({ yes: 54, no: 47 }, true)).toBe("Aprovada por 54 a 47");
    expect(resultLabel({ yes: 44, no: 57 }, false)).toBe("Rejeitada por 57 a 44");
  });
});

describe("seatShare", () => {
  it("põe os votos na barra em % das 101 cadeiras", () => {
    expect(seatShare(0)).toBe(0);
    expect(seatShare(101)).toBe(100);
    expect(seatShare(51)).toBeCloseTo(50.5);
  });

  it("segura a barra entre 0 e 100", () => {
    expect(seatShare(-3)).toBe(0);
    expect(seatShare(120)).toBe(100);
  });
});

describe("seatChange", () => {
  it("assina a mudança e some na primeira casa", () => {
    expect(seatChange({ seats: 33, previous_seats: 27 })).toBe("+6");
    expect(seatChange({ seats: 28, previous_seats: 31 })).toBe("-3");
    expect(seatChange({ seats: 11, previous_seats: 11 })).toBe("0");
    expect(seatChange({ seats: 11, previous_seats: null })).toBeNull();
  });
});

describe("causeLabel", () => {
  it("diz que grupo da bancada quer o voto contrário", () => {
    const text = causeLabel({ abbr: "MRC", cause: "INVESTORS", cause_share: "0.4", orientation: true }, "a medida");
    expect(text).toContain("40% dos eleitores do MRC");
    expect(text).toContain("rejeitam a medida");
  });

  it("não inventa causa quando ninguém quer o voto contrário", () => {
    expect(causeLabel({ abbr: "MRC", cause: null, cause_share: null, orientation: true }, "a medida")).toBeNull();
  });
});

describe("shareOfVotes", () => {
  it("vem sempre com o tamanho da amostra", () => {
    expect(shareOfVotes("75", 8)).toBe("75% de 8");
    expect(shareOfVotes(null, 0)).toBe("—");
  });
});

describe("partySeats", () => {
  it("preenche as 101 cadeiras, deixando vazias as que faltam", () => {
    const seats = partySeats([bloc({ seats: 3 })]);
    expect(seats).toHaveLength(101);
    expect(seats.filter((seat) => seat.tone === "solid")).toHaveLength(3);
    expect(seats.filter((seat) => seat.tone === "empty")).toHaveLength(98);
  });
});

describe("voteSeats", () => {
  it("antes da votação, enche a bancada que orienta Sim e põe anel em quem deve desobedecer", () => {
    const seats = voteSeats(vote([blocVote({ seats: 4, orientation: true, expected_defectors: 1 })]));
    expect(seats.slice(0, 4).map((seat) => seat.tone)).toEqual(["solid", "solid", "solid", "solid"]);
    expect(seats.slice(0, 4).map((seat) => seat.ring)).toEqual([false, false, false, true]);
  });

  it("depois da votação, enche quem votou Sim e põe anel em quem votou contra o líder", () => {
    const seats = voteSeats(vote([blocVote({ seats: 4, orientation: true, yes: 3, no: 1, defected: 1 })]));
    expect(seats.slice(0, 4).map((seat) => seat.tone)).toEqual(["solid", "solid", "solid", "light"]);
    expect(seats.filter((seat) => seat.ring)).toHaveLength(1);
  });
});

describe("unguidedCount", () => {
  const guide = { bloc_key: 1 } as NonNullable<Vote["guide"]>;
  const queue = (guided: boolean) =>
    [{ vote: vote([blocVote({ key: 1, guided })], { guide }) }] as Parameters<typeof unguidedCount>[1];

  it("conta a votação em que o líder ainda não orientou", () => {
    expect(unguidedCount({ impeachment_request: null } as Parameters<typeof unguidedCount>[0], queue(false))).toBe(1);
  });

  it("não conta a da federação que o partido parceiro decide", () => {
    const locked = [
      { vote: vote([blocVote({ key: 1, guided: false })], { guide: { ...guide, led_by: "UNB" } }) },
    ] as Parameters<typeof unguidedCount>[1];
    expect(unguidedCount({ impeachment_request: null } as Parameters<typeof unguidedCount>[0], locked)).toBe(0);
  });

  it("não conta a que ele já orientou", () => {
    expect(unguidedCount({ impeachment_request: null } as Parameters<typeof unguidedCount>[0], queue(true))).toBe(0);
  });
});

describe("unguidedDeadline", () => {
  const guide = { bloc_key: 1 } as NonNullable<Vote["guide"]>;
  const measure = (guided: boolean, voteDate: string) => ({
    vote: vote([blocVote({ key: 1, guided })], { guide }),
    vote_date: voteDate,
  });

  it("devolve o dia da votação sem orientação que vem primeiro", () => {
    const queue = [measure(false, "2016-10-30"), measure(false, "2016-09-30"), measure(true, "2016-08-30")];

    expect(unguidedDeadline(queue as Parameters<typeof unguidedDeadline>[0])).toBe("2016-09-30");
  });

  it("sem votação sem orientação, não há dia", () => {
    expect(unguidedDeadline([measure(true, "2016-09-30")] as Parameters<typeof unguidedDeadline>[0])).toBeNull();
  });
});

describe("bySeats", () => {
  it("põe os dois partidos da federação lado a lado, ordenando a lista pela soma das cadeiras", () => {
    const blocs = [
      bloc({ key: 1, abbr: "AAA", seats: 20 }),
      bloc({ key: 2, abbr: "BBB", seats: 15, federation_id: 7 }),
      bloc({ key: 3, abbr: "CCC", seats: 8, federation_id: 7 }),
      bloc({ key: 4, abbr: "DDD", seats: 0 }),
    ];

    expect(bySeats(blocs).map((item) => item.abbr)).toEqual(["BBB", "CCC", "AAA"]);
  });
});

describe("followsPartner", () => {
  it("só segue o parceiro quem está numa federação orientada por outro partido", () => {
    expect(followsPartner({ party_id: 2, orienting_party_id: 1, federation_id: 7 })).toBe(true);
    expect(followsPartner({ party_id: 1, orienting_party_id: 1, federation_id: 7 })).toBe(false);
    expect(followsPartner({ party_id: 3, orienting_party_id: 3, federation_id: null })).toBe(false);
  });
});
