import { describe, expect, it } from "vitest";
import { alignToDays, logButton, mergeIbovespaPoint, scaleChoice } from "./chart-compare";

describe("alinhamento da comparação", () => {
  it("fica só com os dias em que o ativo principal tem pregão", () => {
    const other = [
      { time: "2020-01-02", value: 100 },
      { time: "2020-01-03", value: 101 },
      { time: "2020-01-06", value: 103 },
    ];
    expect(alignToDays(other, ["2020-01-02", "2020-01-06", "2020-01-07"])).toEqual([
      { time: "2020-01-02", value: 100 },
      { time: "2020-01-06", value: 103 },
    ]);
  });
});

describe("escala: log e comparação", () => {
  it("a comparação usa a escala em % e trava o botão do log", () => {
    const state = { logPreferred: true, comparing: true };
    expect(scaleChoice(state)).toBe("percentage");
    expect(logButton(state)).toEqual({ pressed: false, locked: true });
  });

  it("ao desligar a comparação o log volta ao estado de antes", () => {
    expect(scaleChoice({ logPreferred: true, comparing: false })).toBe("log");
    expect(logButton({ logPreferred: true, comparing: false })).toEqual({ pressed: true, locked: false });
    expect(scaleChoice({ logPreferred: false, comparing: false })).toBe("normal");
  });
});

describe("aviso do Ibovespa", () => {
  const point = (date: string, value: number) => ({ date, value });

  it("acrescenta o pregão novo, troca o do mesmo dia e ignora aviso atrasado", () => {
    const series = [point("2020-01-02", 1), point("2020-01-03", 2)];
    expect(mergeIbovespaPoint(series, point("2020-01-06", 3))).toEqual([...series, point("2020-01-06", 3)]);
    expect(mergeIbovespaPoint(series, point("2020-01-03", 9))).toEqual([series[0], point("2020-01-03", 9)]);
    expect(mergeIbovespaPoint(series, point("2020-01-02", 7))).toBe(series);
  });

  it("não cria a série antes da leitura da tela", () => {
    expect(mergeIbovespaPoint(undefined, point("2020-01-02", 1))).toBeNull();
  });
});
