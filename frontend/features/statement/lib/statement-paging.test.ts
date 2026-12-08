import { describe, expect, it } from "vitest";
import type { StatementPage, StatementRow } from "@/types";
import { nextStatementPageParam } from "./statement-paging";

const page = (rows: number, total: number, asOfId: number | null): StatementPage => ({
  items: Array.from({ length: rows }, () => ({}) as StatementRow),
  total,
  as_of_id: asOfId,
});

describe("nextStatementPageParam", () => {
  it("pede a seguinte a partir das linhas carregadas, com o corte da primeira página", () => {
    expect(nextStatementPageParam([page(50, 120, 900)])).toEqual({ offset: 50, asOfId: 900 });
    expect(nextStatementPageParam([page(50, 120, 900), page(50, 120, 900)])).toEqual({ offset: 100, asOfId: 900 });
  });

  it("para quando as linhas carregadas alcançam o total", () => {
    expect(nextStatementPageParam([page(50, 120, 900), page(50, 120, 900), page(20, 120, 900)])).toBeUndefined();
  });

  it("não pede página numa lista vazia", () => {
    expect(nextStatementPageParam([page(0, 0, null)])).toBeUndefined();
  });
});
