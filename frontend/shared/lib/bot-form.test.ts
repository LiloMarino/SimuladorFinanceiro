import { describe, expect, it, vi } from "vitest";
import type { StrategyInfo } from "@/types";
import { addValues, botDraft, type BotFormValues } from "./bot-form";

const strategy = (key: string, names: string[], period: number) =>
  ({
    key,
    name: key,
    bot_names: names.map((name) => ({ name, params: {} })),
    params: [{ key: "period", kind: "int", default: period }],
  }) as unknown as StrategyInfo;

const hold = strategy("hold", ["Paciência"], 5);
const rsi = strategy("rsi", ["Gatilho"], 14);
const strategies = [hold, rsi];

/** A edição de um bot em "hold", com o que cada gravação recebe. */
function edit(overrides: Partial<BotFormValues> = {}) {
  const bot = { ...addValues(strategies, []), ...overrides };
  const setters = { setStrategyKey: vi.fn(), setNickname: vi.fn(), setDrafts: vi.fn() };
  return { ...botDraft({ strategies, strategy: hold, bot, takenNames: [], ...setters }), ...setters };
}

describe("botDraft", () => {
  it("abre cada estratégia nos parâmetros padrão dela", () => {
    expect(addValues(strategies, []).drafts).toEqual({ hold: { period: "5" }, rsi: { period: "14" } });
    expect(edit({ drafts: {} }).draft).toEqual({ period: "5" });
  });

  it("troca de estratégia sem mexer nos rascunhos, e o nome sorteado acompanha", () => {
    const { pickStrategy, setStrategyKey, setNickname, setDrafts } = edit();

    pickStrategy("rsi");

    expect(setStrategyKey).toHaveBeenCalledWith("rsi");
    expect(setNickname).toHaveBeenCalledWith("Gatilho");
    expect(setDrafts).not.toHaveBeenCalled();
  });

  it("mantém o nome digitado na troca", () => {
    const { pickStrategy, setStrategyKey, setNickname } = edit({ nickname: "Meu bot" });

    pickStrategy("rsi");

    expect(setStrategyKey).toHaveBeenCalledWith("rsi");
    expect(setNickname).not.toHaveBeenCalled();
  });

  it("ignora a estratégia que já está escolhida", () => {
    const { pickStrategy, setStrategyKey } = edit();

    pickStrategy("hold");

    expect(setStrategyKey).not.toHaveBeenCalled();
  });

  it("grava o rascunho só na estratégia em tela", () => {
    const { setDraft, setDrafts } = edit();

    setDraft({ period: "9" });

    expect(setDrafts).toHaveBeenCalledWith({ hold: { period: "9" }, rsi: { period: "14" } });
  });
});
