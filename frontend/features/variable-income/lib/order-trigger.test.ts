import { describe, expect, it } from "vitest";
import type { OrderType } from "@/types";
import { triggerDirectionOf, triggerSentence } from "./order-trigger";
import { hasLimit, hasTrigger, orderKindOf } from "@/shared/lib/order-kind";

describe("lado do gatilho", () => {
  it("abaixo do preço atual dispara na queda, acima dispara na alta", () => {
    expect(triggerDirectionOf(18, 20)).toBe("fall");
    expect(triggerDirectionOf(25, 20)).toBe("rise");
  });

  it("gatilho igual ao preço atual não é gatilho", () => {
    expect(triggerDirectionOf(20, 20)).toBeNull();
  });
});

/** O dinheiro sai com espaço fixo; a frase se compara com espaço comum. */
const plain = (text: string) => text.replace(/\s/g, " ");

describe("frase da regra", () => {
  it("venda na queda é stop loss", () => {
    expect(plain(triggerSentence("sell", "fall", 18))).toBe("Vende se cair até R$ 18,00 (stop loss)");
  });

  it("venda na alta é stop gain", () => {
    expect(plain(triggerSentence("sell", "rise", 25))).toBe("Vende se subir até R$ 25,00 (stop gain)");
  });

  it("compra na alta", () => {
    expect(plain(triggerSentence("buy", "rise", 22))).toBe("Compra se subir até R$ 22,00");
  });

  it("compra na queda", () => {
    expect(plain(triggerSentence("buy", "fall", 15))).toBe("Compra se cair até R$ 15,00");
  });
});

describe("tipos de ordem", () => {
  it("só a stop tem gatilho, e só a limitada e a stop limitada têm limite", () => {
    const kinds: OrderType[] = ["market", "limit", "stop", "stop_limit"];
    expect(kinds.map(hasTrigger)).toEqual([false, false, true, true]);
    expect(kinds.map(hasLimit)).toEqual([false, true, false, true]);
  });

  it("a execução e a chave do gatilho formam o tipo da ordem, e o tipo volta às duas", () => {
    const combos = [
      ["market", false, "market"],
      ["limit", false, "limit"],
      ["market", true, "stop"],
      ["limit", true, "stop_limit"],
    ] as const;
    for (const [execution, triggered, kind] of combos) {
      expect(orderKindOf(execution, triggered)).toBe(kind);
      expect(hasTrigger(kind)).toBe(triggered);
      expect(hasLimit(kind)).toBe(execution === "limit");
    }
  });
});
