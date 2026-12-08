import { describe, expect, it } from "vitest";
import { offersPayroll } from "./payroll-access";

describe("offersPayroll", () => {
  it("oferece o consignado ao Servidor na conta pessoal", () => {
    expect(offersPayroll("PUBLIC_SERVANT", null)).toBe(true);
  });

  it("não oferece na conta da gestora, mesmo para o Servidor", () => {
    expect(offersPayroll("PUBLIC_SERVANT", "Gestora Aurora")).toBe(false);
  });

  it("não oferece às outras profissões nem enquanto a vida financeira não chegou", () => {
    expect(offersPayroll("ENTREPRENEUR", null)).toBe(false);
    expect(offersPayroll(null, null)).toBe(false);
    expect(offersPayroll(undefined, null)).toBe(false);
  });
});
