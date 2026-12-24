import { describe, expect, it } from "vitest";
import { resumeSpeedAfter } from "./resume-speed";

describe("resumeSpeedAfter", () => {
  it("guarda a última velocidade em que a partida correu, venha de quem vier", () => {
    expect(resumeSpeedAfter(1, 10)).toBe(10);
    expect(resumeSpeedAfter(10, 50)).toBe(50);
  });

  it("a pausa preserva a velocidade de retomada", () => {
    expect(resumeSpeedAfter(10, 0)).toBe(10);
  });
});
