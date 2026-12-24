import { describe, expect, it } from "vitest";
import { displayMoney as formatMoney } from "@/shared/lib/utils/display";
import { topicList } from "../lib/topics";
import { fakeOrderPreview } from "../stage/fake-order-preview";
import { CHART, CONFIRM, DIALOG, GUARANTEE, LADDER, SELL, SIZE, SIZE_TEXT, TARGETS } from "./short-sell-script";

const topic = topicList.find((item) => item.id === "short-sell");
const stepOf = (beat: number) => topic?.beats[beat]?.step;
// O texto dos passos usa espaço comum entre o R$ e o valor
const displayMoney = (value: Parameters<typeof formatMoney>[0]) => formatMoney(value).replace(/\u00a0/g, " ");

const text = topic?.steps.join(" ") ?? "";

const preview = fakeOrderPreview({ action: "sell", quantity: SIZE_TEXT, leveraged: true, limit_price: null });
const leverage = preview.leverage;

describe("passo a passo de vender a descoberto", () => {
  it("cada trecho da animação pertence ao passo do texto que ele mostra", () => {
    expect(stepOf(SELL)).toBe(0);
    expect(stepOf(SIZE)).toBe(1);
    expect(stepOf(GUARANTEE)).toBe(2);
    expect([CONFIRM, DIALOG].map(stepOf)).toEqual([3, 3]);
    expect(stepOf(CHART)).toBe(4);
    expect(stepOf(LADDER)).toBe(5);
  });

  it("os números do texto são os que o motor calcula para 100 ações", () => {
    expect(leverage?.side).toBe("short");
    expect(text).toContain(displayMoney(preview.total));
    expect(text).toContain(displayMoney(leverage?.own_cash ?? 0));
    expect(text).toContain(displayMoney(leverage?.monthly_cost ?? 0));
    expect(text).toContain(displayMoney(leverage?.call_price ?? 0));
    expect(text).toContain(displayMoney(Number(leverage?.trailing_per_share ?? 0)));
    expect(text).toContain(displayMoney(Number(leverage?.trailing_per_share ?? 0) * 100));
    expect(text).toContain(displayMoney(Number(preview.price) * 1.2));
    expect(text).toContain(displayMoney(Number(preview.total) * 0.2));
  });

  it("o seletor Vender, o campo de quantidade e o envio da ordem são clicados", () => {
    expect(TARGETS[SELL]?.click).toBe(true);
    expect(TARGETS[SIZE]?.click).toBe(true);
    expect(TARGETS[CONFIRM]?.click).toBe(true);
  });

  it("o resumo da garantia é apontado e destacado", () => {
    expect(TARGETS[GUARANTEE]?.cursor).not.toBe(false);
    expect(TARGETS[GUARANTEE]?.spotlight).not.toBe(false);
  });

  it("o diálogo, o gráfico e a escada se explicam sozinhos, sem cursor nem holofote", () => {
    for (const beat of [DIALOG, CHART, LADDER]) {
      expect(TARGETS[beat]?.cursor).toBe(false);
      expect(TARGETS[beat]?.spotlight).toBe(false);
    }
  });

  it("todo trecho da linha do tempo tem alvo", () => {
    topic?.beats.forEach((_, beat) => expect(TARGETS[beat]).toBeDefined());
  });
});
