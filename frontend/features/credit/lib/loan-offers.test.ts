import { describe, expect, it } from "vitest";
import type { LoanQuote } from "@/types";
import { bestOffer, offerHighlight } from "./loan-offers";

type Offer = LoanQuote["offers"][number];

const offer = (bank_id: number | null, total_paid: string, max_amount: string, extra: Partial<Offer> = {}) =>
  ({ bank_id, total_paid, max_amount, unavailable: null, cheapest: false, ...extra }) as Offer;

describe("bestOffer", () => {
  it("escolhe a de menor total entre as que atendem", () => {
    const offers = [
      offer(null, "1100", "500"),
      offer(1, "900", "500", { unavailable: "É o seu banco" }),
      offer(2, "1000", "500"),
    ];
    expect(bestOffer(offers)?.bank_id).toBe(2);
  });

  it("no empate de total, escolhe a de maior limite", () => {
    expect(bestOffer([offer(null, "1000", "500"), offer(1, "1000", "900")])?.bank_id).toBe(1);
  });

  it("sem nenhuma que atenda, escolhe a que empresta mais", () => {
    const offers = [
      offer(null, "1000", "500", { unavailable: "Passa do seu limite de dívida" }),
      offer(1, "900", "800", { unavailable: "Passa do que este banco empresta a uma pessoa só" }),
    ];
    expect(bestOffer(offers)?.bank_id).toBe(1);
  });

  it("não escolhe nada sem ofertas", () => {
    expect(bestOffer([])).toBeUndefined();
  });
});

describe("offerHighlight", () => {
  it("marca a mais barata", () => {
    const cheap = offer(1, "900", "500", { cheapest: true });
    expect(offerHighlight(cheap, [offer(null, "1000", "500"), cheap])).toBe("Mais barata");
  });

  it("marca o maior limite só quando ele é único", () => {
    const big = offer(1, "1000", "900");
    expect(offerHighlight(big, [offer(null, "1000", "500"), big])).toBe("Maior limite");
    expect(offerHighlight(big, [offer(null, "1000", "900"), big])).toBeNull();
    expect(offerHighlight(big, [big])).toBeNull();
  });
});
