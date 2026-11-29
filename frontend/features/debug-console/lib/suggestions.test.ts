import { describe, expect, it } from "vitest";
import type { Suggestion } from "./completion";
import { ghostOf, listedOptions, MAX_LIST_ROWS, moveHighlight } from "./suggestions";

function suggestion(value: string): Suggestion {
  return { value, label: null, signature: null };
}

describe("listedOptions", () => {
  it("corta a lista no limite de linhas, mantendo a ordem", () => {
    const options = Array.from({ length: 12 }, (_, index) => suggestion(`c${index}`));
    const listed = listedOptions(options);
    expect(listed).toHaveLength(MAX_LIST_ROWS);
    expect(listed[0]?.value).toBe("c0");
  });

  it("devolve tudo quando cabe", () => {
    expect(listedOptions([suggestion("a")])).toHaveLength(1);
  });
});

describe("moveHighlight", () => {
  it("desce e sobe uma linha por vez", () => {
    expect(moveHighlight(0, 3, "down")).toBe(1);
    expect(moveHighlight(2, 3, "up")).toBe(1);
  });

  it("passa da última para a primeira e da primeira para a última", () => {
    expect(moveHighlight(2, 3, "down")).toBe(0);
    expect(moveHighlight(0, 3, "up")).toBe(2);
  });

  it("fica em zero sem linhas", () => {
    expect(moveHighlight(0, 0, "down")).toBe(0);
  });
});

describe("ghostOf", () => {
  it("devolve só o pedaço que falta da sugestão em destaque", () => {
    expect(ghostOf("gi", suggestion("give_stock"))).toBe("ve_stock");
    expect(ghostOf("", suggestion("ana"))).toBe("ana");
  });

  it("completa sem distinguir maiúscula", () => {
    expect(ghostOf("MA", suggestion("marina"))).toBe("rina");
  });

  it("é vazio quando a palavra já está inteira ou não há destaque", () => {
    expect(ghostOf("ana", suggestion("ana"))).toBe("");
    expect(ghostOf("a", undefined)).toBe("");
  });
});
