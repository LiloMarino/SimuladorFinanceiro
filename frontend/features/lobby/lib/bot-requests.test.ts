import { describe, expect, it } from "vitest";
import { RANDOM_STRATEGY } from "@/shared/lib/bot-form";
import { DEFAULT_DRAW, type PresetDraw } from "@/shared/lib/strategy-presets";
import type { StrategyInfo, StrategyPreset } from "@/types";
import { batchRequests } from "./bot-requests";

const preset = (
  key: string,
  level: StrategyPreset["level"],
  score: number,
  params: StrategyPreset["params"] = {},
): StrategyPreset => ({
  key,
  name: key,
  params,
  level,
  score,
  score_low: score - 2,
  score_high: score + 2,
});

const strategy = (key: string, names: string[], presets: StrategyPreset[] = []) => {
  const bot_names = names.map((name) => ({ name, params: {} }));
  return { key, name: key, bot_names, params: [], presets } as unknown as StrategyInfo;
};

const quotas = {
  key: "fund_quotas",
  name: "Cotas de gestoras",
  bot_names: [
    { name: "Cotista", params: { audience: "growth" } },
    { name: "Dona Cota", params: { audience: "income" } },
  ],
  params: [{ key: "audience", default: "performance" }],
  presets: [preset("fund_quotas.income", "easy", 8, { audience: "income" })],
} as unknown as StrategyInfo;

const hold = strategy(
  "buy_and_hold",
  ["Tio Patinhas", "Paciência"],
  [preset("buy_and_hold.default", "easy", 8.7), preset("buy_and_hold.best", "hard", 17.6)],
);
const rsi = strategy("rsi", ["Gatilho"], [preset("rsi.default", "easy", 8.3), preset("rsi.best", "medium", 12)]);
const leveraged = strategy(
  "momentum",
  ["Impulso"],
  [preset("momentum.levered", "hard", 20, { leverage: true, target_debt: 11 })],
);

const choice = (overrides: Partial<Parameters<typeof batchRequests>[2]> = {}) => ({
  strategyKey: "buy_and_hold",
  params: {},
  quantity: 1,
  profession: null,
  draw: DEFAULT_DRAW,
  ...overrides,
});

/** Cada bot sorteado gasta dois números: o preset (0 → o 1º, 0,99 → o último) e depois o nome. */
const rolls =
  (...values: number[]) =>
  () =>
    values.shift() ?? 0;

describe("batchRequests", () => {
  it("dá nomes diferentes aos bots do lote, fora dos que a sala já tem", () => {
    const requests = batchRequests([hold], ["tio patinhas"], choice({ quantity: 3 }));

    const names = requests.map((r) => r.nickname);
    expect(names).toHaveLength(3);
    expect(new Set(names.map((n) => n.toLowerCase())).size).toBe(3);
    expect(names).not.toContain("Tio Patinhas");
    // A lista da estratégia acaba no segundo bot: o terceiro vira "<estratégia> 2"
    expect(names).toContain("buy_and_hold 2");
  });

  it("leva os parâmetros do formulário quando a estratégia é escolhida", () => {
    const requests = batchRequests([hold, rsi], [], choice({ strategyKey: "rsi", params: { period: 7 }, quantity: 2 }));

    expect(requests.map((r) => [r.strategy_key, r.params])).toEqual([
      ["rsi", { period: 7 }],
      ["rsi", { period: 7 }],
    ]);
  });

  it("deixa cor e equipe para o servidor", () => {
    const [request] = batchRequests([hold], [], choice());

    expect(request).not.toHaveProperty("color");
    expect(request).not.toHaveProperty("team");
  });

  it("leva a profissão escolhida a todos os bots do lote", () => {
    const requests = batchRequests([hold], [], choice({ quantity: 3, profession: "BANKER" }));

    expect(requests.map((r) => r.profession)).toEqual(["BANKER", "BANKER", "BANKER"]);
  });

  it("deixa a profissão nula para o servidor sortear uma por bot", () => {
    const requests = batchRequests([hold], [], choice({ quantity: 2 }));

    expect(requests.map((r) => r.profession)).toEqual([null, null]);
  });

  it("o nome sorteado é o que pede os parâmetros do bot, do formulário ou do preset", () => {
    const [chosen] = batchRequests(
      [quotas],
      [],
      choice({ strategyKey: "fund_quotas", params: { audience: "growth" } }),
    );
    const [drawn] = batchRequests([quotas], [], choice({ strategyKey: RANDOM_STRATEGY }), () => 0);

    expect(chosen?.nickname).toBe("Cotista");
    expect(drawn?.nickname).toBe("Dona Cota");
  });

  describe("sorteio de presets", () => {
    const drawn = (draw: PresetDraw, ...numbers: number[]) =>
      batchRequests(
        [hold, rsi, leveraged],
        [],
        choice({ strategyKey: RANDOM_STRATEGY, quantity: numbers.length / 2, draw }),
        rolls(...numbers),
      );

    it("pelo nível, só sorteia presets daquele nível", () => {
      const requests = drawn({ ...DEFAULT_DRAW, level: "easy" }, 0, 0, 0.5, 0, 0.99, 0);

      expect(requests.map((r) => r.strategy_key)).toEqual(["buy_and_hold", "rsi", "rsi"]);
    });

    it("pelo nível Todos, sorteia entre os presets de todas as estratégias", () => {
      const requests = drawn(DEFAULT_DRAW, 0, 0, 0.99, 0);

      expect(requests.map((r) => r.strategy_key)).toEqual(["buy_and_hold", "momentum"]);
    });

    it("pela nota, só sorteia presets com a nota na faixa", () => {
      const draw: PresetDraw = { ...DEFAULT_DRAW, by: "score", min: 17, max: 30 };
      const requests = drawn(draw, 0, 0, 0.99, 0);

      // Notas 17,6 (buy_and_hold.best, vale 18) e 20 (momentum.levered)
      expect(requests.map((r) => r.strategy_key)).toEqual(["buy_and_hold", "momentum"]);
    });

    it("o bot sorteado recebe a estratégia e os parâmetros do preset", () => {
      const [request] = drawn({ ...DEFAULT_DRAW, by: "score", min: 12, max: 12 }, 0, 0);

      expect(request).toMatchObject({ strategy_key: "rsi", params: {} });
    });

    it("o preset alavancado chega alavancado", () => {
      const [request] = drawn({ ...DEFAULT_DRAW, level: "hard" }, 0.99, 0);

      expect(request).toMatchObject({ strategy_key: "momentum", params: { leverage: true, target_debt: 11 } });
    });

    it("o nome sai da lista da estratégia do preset sorteado", () => {
      const [request] = drawn({ ...DEFAULT_DRAW, by: "score", min: 20, max: 20 }, 0, 0);

      expect(request?.nickname).toBe("Impulso");
    });

    it("sem preset na faixa, não cria bot", () => {
      expect(drawn({ ...DEFAULT_DRAW, by: "score", min: 40, max: 50 }, 0, 0)).toEqual([]);
    });
  });
});
