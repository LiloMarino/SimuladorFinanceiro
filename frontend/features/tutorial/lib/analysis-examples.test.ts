import { describe, expect, it } from "vitest";
import {
  matchScoreExample,
  portfolioReturnsExample,
  portfolioTurnoverExample,
  returnSourcesExample,
  sharpeSortinoExample,
  YEAR_SESSIONS,
} from "./analysis-examples";

describe("retorno sobre o aportado, acumulado e anual", () => {
  const example = portfolioReturnsExample();

  it("dá ganhos diferentes a quem comprou as mesmas ações em dias diferentes", () => {
    expect(example.ana.at(-1)).toBeCloseTo(24_000, 2);
    expect(example.anaGain).toBeCloseTo(0.2, 3);
    expect(example.beto.at(-1)).toBeCloseTo(20_705.08, 2);
    expect(example.betoGain).toBeCloseTo(0.035, 3);
    expect(Math.round(example.bought)).toBe(15_254);
  });

  it("leva a cota a 1,18 no dia do aporte e a 1,20 no fim do ano", () => {
    expect(example.share).toHaveLength(YEAR_SESSIONS + 1);
    expect(example.share[221]).toBeCloseTo(1.18, 2);
    expect(example.share.at(-1)).toBeCloseTo(1.2, 2);
    expect(example.accumulated).toBeCloseTo(0.2, 3);
  });

  it("anualiza 2% em 3 meses como 8,2%", () => {
    expect(example.annual).toBeCloseTo(0.082, 3);
  });
});

describe("Sharpe e Sortino", () => {
  const { wild, calm } = sharpeSortinoExample();

  it("desenha duas carteiras que renderam 18% com balanços diferentes", () => {
    for (const portfolio of [wild, calm]) expect(portfolio.line.at(-1)).toBeCloseTo(1.18, 2);
    expect(wild.volatility).toBeCloseTo(0.16, 2);
    expect(calm.volatility).toBeCloseTo(0.08, 2);
    expect(wild.downside).toBeCloseTo(0.1, 2);
  });

  it("divide o ganho acima do CDI pelo balanço", () => {
    expect(wild.sharpe).toBeCloseTo(0.5, 2);
    expect(calm.sharpe).toBeCloseTo(1, 2);
    expect(wild.sortino).toBeCloseTo(0.8, 2);
  });
});

describe("giro da carteira", () => {
  const example = portfolioTurnoverExample();

  it("soma o que foi comprado e vendido sobre o patrimônio médio", () => {
    expect(example.traded).toBe(318_500);
    expect(example.turnover).toBeCloseTo(3, 2);
    expect(example.style).toBe(2);
  });

  it("recompra só ações inteiras com o que sobrou do IR", () => {
    expect(example.tax).toBe(1_500);
    expect(example.left).toBe(108_500);
    expect(example.afterFall).toBe(1_095);
    expect(example.afterRise).toBe(943);
    expect(example.breakeven).toBeCloseTo(108.5, 2);
    expect(example.breakevenDrop).toBeCloseTo(0.014, 3);
  });

  it("cobra da troca sem motivo só o IR adiantado", () => {
    expect(example.idle.net).toBeCloseTo(117_850, 2);
    expect(example.churned.net).toBeCloseTo(117_722.5, 2);
    expect(example.gap).toBeCloseTo(127.5, 2);
  });
});

describe("nota da partida", () => {
  const { match, crashed } = matchScoreExample();

  it("lê da linha do ano as medidas citadas", () => {
    expect(match.total).toBeCloseTo(0.262, 3);
    expect(match.volatility).toBeCloseTo(0.19, 3);
    expect(match.drawdown).toBeCloseTo(0.157, 3);
    expect(match.under).toBe(74);
    expect(match.above).toBe(8);
    expect(match.positive).toBe(10);
    expect(match.sharpe).toBeCloseTo(0.72, 2);
    expect(match.sortino).toBeCloseTo(1.04, 2);
  });

  it("soma os quatro eixos", () => {
    expect(match.axes.map(Math.round)).toEqual([122, 59, 75, 54]);
    expect(Math.round(match.score)).toBe(310);
  });

  it("tira pontos do risco quando a queda do meio é mais funda, com o mesmo fim", () => {
    expect(crashed.total).toBeCloseTo(match.total, 6);
    expect(crashed.drawdown).toBeCloseTo(0.33, 2);
    expect(crashed.under).toBe(97);
    expect(crashed.axes.map(Math.round)).toEqual([122, 36, 75, 51]);
    expect(Math.round(crashed.score)).toBe(284);
  });
});

describe("de onde veio o retorno", () => {
  it("fecha as origens no valor final", () => {
    const example = returnSourcesExample();

    expect(example.final).toBe(112_480);
    expect(example.rate).toBeCloseTo(0.125, 3);
    expect(example.incomeShare).toBeCloseTo(0.19, 2);
    expect(example.incomeRate).toBeCloseTo(0.023, 3);
  });
});
