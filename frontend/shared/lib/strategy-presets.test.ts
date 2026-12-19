import { describe, expect, it } from "vitest";
import type { ParamValues } from "@/shared/lib/strategy-params";
import type { StrategyInfo, StrategyPreset } from "@/types";
import {
  DEFAULT_DRAW,
  drawProblem,
  emptyLevelHint,
  matchingPreset,
  presetLevels,
  presetPool,
  scoreRangeText,
  scoreText,
} from "./strategy-presets";

const preset = (
  key: string,
  level: StrategyPreset["level"],
  score: number,
  params: StrategyPreset["params"],
): StrategyPreset => ({ key, name: key, params, level, score, score_low: score - 4.6, score_high: score + 4.4 });

const param = (key: string, extra: object = {}) => ({ key, kind: "int", default: 0, ...extra });

const rsi = {
  key: "rsi",
  name: "IFR",
  params: [
    param("period", { default: 14 }),
    param("asset_rule", { kind: "choice", default: "custom" }),
    param("tickers", { kind: "tickers", enabled_by: "asset_rule", enabled_when: ["custom"] }),
  ],
  presets: [
    preset("rsi.best", "hard", 16.1, { period: 7, asset_rule: "most_traded", tickers: ["A"] }),
    preset("rsi.default", "easy", 8.3, { period: 14, asset_rule: "custom", tickers: ["A"] }),
  ],
} as unknown as StrategyInfo;

const hold = {
  key: "buy_and_hold",
  name: "Comprar e segurar",
  params: [],
  presets: [preset("buy_and_hold.default", "medium", 12, {})],
} as unknown as StrategyInfo;

describe("scoreText", () => {
  it("escreve a nota com uma casa decimal", () => {
    expect(scoreText(preset("x", "hard", 17.64, {}))).toBe("Nota 17,6");
    expect(scoreText(preset("x", "hard", 18, {}))).toBe("Nota 18,0");
  });

  it("escreve a faixa de 95 em 100 medições com uma casa decimal", () => {
    // 17,6 - 4,6 = 13,0 e 17,6 + 4,4 = 22,0
    expect(scoreRangeText(preset("x", "hard", 17.64, {}))).toBe("entre 13,0 e 22,0");
  });
});

describe("matchingPreset", () => {
  it("acha o preset cujos parâmetros são os do formulário", () => {
    const values = { period: 7, asset_rule: "most_traded", tickers: ["A"] };

    expect(matchingPreset(rsi, values)?.key).toBe("rsi.best");
  });

  it("ignora o parâmetro que a escolha atual esconde", () => {
    const values = { period: 7, asset_rule: "most_traded", tickers: ["B", "C"] };

    expect(matchingPreset(rsi, values)?.key).toBe("rsi.best");
  });

  it("não acha preset quando um parâmetro à mostra foi ajustado", () => {
    expect(matchingPreset(rsi, { period: 8, asset_rule: "custom", tickers: ["A"] })).toBeUndefined();
  });

  it("não acha preset quando o formulário ainda não tem valores válidos", () => {
    expect(matchingPreset(rsi, null)).toBeUndefined();
  });

  it("compara os alvos sem depender da ordem dos campos", () => {
    const targets = {
      key: "target_rebalance",
      params: [param("targets", { kind: "targets" })],
      presets: [
        preset("target_rebalance.best", "hard", 14, {
          targets: [{ kind: "rule_stocks", rule: "most_traded", count: 4, target_pct: 63 }],
        }),
      ],
    } as unknown as StrategyInfo;
    const values: ParamValues = { targets: [{ target_pct: 63, count: 4, rule: "most_traded", kind: "rule_stocks" }] };

    expect(matchingPreset(targets, values)?.key).toBe("target_rebalance.best");
  });
});

describe("presetPool", () => {
  it("com o nível Todos, junta os presets de todas as estratégias", () => {
    expect(presetPool([rsi, hold], DEFAULT_DRAW).map((e) => e.preset.key)).toEqual([
      "rsi.best",
      "rsi.default",
      "buy_and_hold.default",
    ]);
  });

  it("pelo nível, fica só com o nível escolhido", () => {
    const pool = presetPool([rsi, hold], { ...DEFAULT_DRAW, level: "easy" });

    expect(pool.map((e) => e.preset.key)).toEqual(["rsi.default"]);
  });

  it("pelo nível Lendário, não sorteia nada enquanto nenhum preset chega lá", () => {
    expect(presetPool([rsi, hold], { ...DEFAULT_DRAW, level: "legendary" })).toEqual([]);
  });

  it("pela nota, filtra pela nota que a tela mostra, com os dois extremos dentro", () => {
    // 16,1 aparece como 16,1; 8,3 como 8,3 e 12 como 12,0
    const pool = presetPool([rsi, hold], { ...DEFAULT_DRAW, by: "score", min: 8.3, max: 12 });

    expect(pool.map((e) => e.preset.key)).toEqual(["rsi.default", "buy_and_hold.default"]);
  });

  it("pela nota, a décima mostrada decide: 16,04 aparece como 16,0 e entra na faixa até 16,0", () => {
    const edge = { key: "edge", name: "Borda", params: [], presets: [preset("edge.p", "very_hard", 16.04, {})] };
    const draw = { ...DEFAULT_DRAW, by: "score", min: 10, max: 16 } as const;

    expect(presetPool([edge as unknown as StrategyInfo], draw)).toHaveLength(1);
  });

  it("cada sorteável leva a estratégia dona do preset", () => {
    const [entry] = presetPool([hold], DEFAULT_DRAW);

    expect(entry?.strategy.key).toBe("buy_and_hold");
  });
});

describe("presetLevels", () => {
  it("junta os níveis que têm preset, e só eles", () => {
    expect(presetLevels([rsi, hold])).toEqual(new Set(["easy", "medium", "hard"]));
  });
});

describe("emptyLevelHint", () => {
  it("diz a nota que nenhum preset alcança ainda", () => {
    expect(emptyLevelHint("legendary")).toBe("Nenhum preset chega a nota 20 ainda");
    expect(emptyLevelHint("very_hard")).toBe("Nenhum preset chega a nota 16 ainda");
  });

  it("no nível sem nota de entrada, diz o nome do nível", () => {
    expect(emptyLevelHint("easy")).toBe("Nenhum preset de nível Fácil ainda");
  });
});

describe("drawProblem", () => {
  it("é nulo quando há com o que sortear", () => {
    expect(drawProblem(DEFAULT_DRAW, [rsi, hold])).toBeNull();
  });

  it("na faixa sem preset, diz a faixa e cita o preset de nota mais alta", () => {
    const draw = { ...DEFAULT_DRAW, by: "score", min: 20, max: 25 } as const;

    expect(drawProblem(draw, [rsi, hold])).toBe(
      "Nenhuma configuração tem nota entre 20,0 e 25,0. A mais alta é IFR · rsi.best, com 16,1.",
    );
  });

  it("diz o nível que não tem bot", () => {
    expect(drawProblem({ ...DEFAULT_DRAW, level: "legendary" }, [rsi, hold])).toBe("Nenhum bot de nível Lendário.");
  });

  it("pede as duas notas quando uma está em branco", () => {
    expect(drawProblem({ ...DEFAULT_DRAW, by: "score", min: Number.NaN, max: 25 }, [rsi])).toBe(
      "Informe a nota mínima e a máxima.",
    );
  });

  it("recusa a nota mínima acima da máxima", () => {
    expect(drawProblem({ ...DEFAULT_DRAW, by: "score", min: 20, max: 18 }, [rsi])).toBe(
      "A nota mínima não pode passar da máxima.",
    );
  });
});
