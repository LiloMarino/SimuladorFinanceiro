import { describe, expect, it } from "vitest";
import { displayMoney as formatMoney } from "@/shared/lib/utils/display";
import { topicList } from "../lib/topics";
import { fakeOrderPreview } from "../stage/fake-order-preview";
import { STAGE_MARGIN_RATE } from "../stage/stage-leverage";
import { CHART, CONFIRM, DIALOG, LADDER, LOAN, MARGIN_ON, SIZE, SIZE_TEXT, TARGETS } from "./margin-buy-script";

const topic = topicList.find((item) => item.id === "margin-buy");
const stepOf = (beat: number) => topic?.beats[beat]?.step;
// O texto dos passos usa espaço comum entre o R$ e o valor
const displayMoney = (value: Parameters<typeof formatMoney>[0]) => formatMoney(value).replace(/\u00a0/g, " ");

const text = topic?.steps.join(" ") ?? "";

const preview = fakeOrderPreview({ action: "buy", quantity: SIZE_TEXT, leveraged: true, limit_price: null });
const leverage = preview.leverage;

describe("passo a passo de comprar com margem", () => {
  it("cada trecho da animação pertence ao passo do texto que ele mostra", () => {
    expect(stepOf(MARGIN_ON)).toBe(0);
    expect(stepOf(SIZE)).toBe(1);
    expect(stepOf(LOAN)).toBe(2);
    expect([CONFIRM, DIALOG].map(stepOf)).toEqual([3, 3]);
    expect(stepOf(CHART)).toBe(4);
    expect(stepOf(LADDER)).toBe(5);
  });

  it("os números do texto são os que o motor calcula para 100 ações", () => {
    expect(leverage?.side).toBe("margin");
    expect(text).toContain(displayMoney(preview.total));
    expect(text).toContain(displayMoney(leverage?.loan ?? 0));
    expect(text).toContain(displayMoney(leverage?.monthly_cost ?? 0));
    expect(text).toContain(displayMoney(leverage?.call_price ?? 0));
    expect(text).toContain(displayMoney(Number(preview.price) * 0.8));
    expect(text).toContain(displayMoney(Number(preview.total) * 0.2));
    expect(text).toContain("40%");
    expect(text).toContain("10,5% ao ano");
    expect(STAGE_MARGIN_RATE).toBeCloseTo(0.105);
  });

  it("o interruptor da margem e o envio da ordem são clicados", () => {
    expect(TARGETS[MARGIN_ON]?.click).toBe(true);
    expect(TARGETS[SIZE]?.click).toBe(true);
    expect(TARGETS[CONFIRM]?.click).toBe(true);
  });

  it("o quadro Margem é apontado e destacado", () => {
    expect(TARGETS[LOAN]?.cursor).not.toBe(false);
    expect(TARGETS[LOAN]?.spotlight).not.toBe(false);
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
