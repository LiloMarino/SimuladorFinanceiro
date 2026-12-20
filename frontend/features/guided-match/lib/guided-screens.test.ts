import { describe, expect, it } from "vitest";
import { isGuidedScreen } from "./guided-screens";

const screens = ["portfolio", "statistics"];

describe("isGuidedScreen", () => {
  it("a raiz é a carteira", () => {
    expect(isGuidedScreen(screens, "/")).toBe(true);
  });

  it("aceita a tela do roteiro e as subrotas dela", () => {
    expect(isGuidedScreen(screens, "/statistics")).toBe(true);
    expect(isGuidedScreen(screens, "/statistics/returns")).toBe(true);
  });

  it("recusa a tela fora do roteiro", () => {
    expect(isGuidedScreen(screens, "/achievements")).toBe(false);
  });
});
