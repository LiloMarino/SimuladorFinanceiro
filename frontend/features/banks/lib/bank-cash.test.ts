import { describe, expect, it } from "vitest";
import { cashSplit } from "./bank-cash";

const cash = (free: string, reserved: string, maturing: string) =>
  cashSplit({ free_cash: free, reserved_cash: reserved, maturing_securities: maturing });

describe("cashSplit", () => {
  it("tira do caixa livre os saques e os títulos que vencem", () => {
    expect(cash("1000", "300", "200")).toEqual({ spare: 500, kept: 500 });
  });

  it("guarda o caixa inteiro quando ele não cobre a reserva", () => {
    expect(cash("400", "300", "200")).toEqual({ spare: 0, kept: 400 });
  });

  it("fica em zero quando o caixa está negativo", () => {
    expect(cash("-50", "300", "0")).toEqual({ spare: 0, kept: 0 });
  });
});
