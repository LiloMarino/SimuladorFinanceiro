import { describe, expect, it } from "vitest";
import { recordedResponse } from "./recorded";
import type { GuidedFrame } from "./script-types";

const route = (url: string, response: unknown) => ({ method: "get", path: "/api/portfolio", url, response });

// Os quadros guardam só o que mudou: o frame 0 traz as duas rotas e o 5 só a que mudou
const frames = [
  { date: "2019-01-02", routes: [route("/api/portfolio", { cash: "10000" }), route("/api/portfolio?a=1", { v: 1 })] },
  ...Array.from({ length: 4 }, (_, index) => ({ date: `2019-01-0${index + 3}`, routes: [] })),
  { date: "2019-01-07", routes: [route("/api/portfolio", { cash: "9000" })] },
] as unknown as readonly GuidedFrame[];

describe("recordedResponse", () => {
  it("a rota gravada só no primeiro quadro continua respondendo nos seguintes", () => {
    expect(recordedResponse(frames, 4, "/api/portfolio", "/api/portfolio?a=1")).toEqual({ v: 1 });
    expect(recordedResponse(frames, 5, "/api/portfolio", "/api/portfolio?a=1")).toEqual({ v: 1 });
  });

  it("a rota que muda num quadro responde a versão nova dali em diante", () => {
    expect(recordedResponse(frames, 4, "/api/portfolio", "/api/portfolio")).toEqual({ cash: "10000" });
    expect(recordedResponse(frames, 5, "/api/portfolio", "/api/portfolio")).toEqual({ cash: "9000" });
  });

  it("cada conta lê a sua gravação da mesma rota", () => {
    const owned = [
      { date: "2019-01-02", routes: [route("/api/portfolio", { cash: "1" })] },
      { date: "2019-01-03", routes: [{ ...route("/api/portfolio", { cash: "2" }), account: 7 }] },
    ] as unknown as readonly GuidedFrame[];

    expect(recordedResponse(owned, 1, "/api/portfolio", "/api/portfolio")).toEqual({ cash: "1" });
    expect(recordedResponse(owned, 1, "/api/portfolio", "/api/portfolio", 7)).toEqual({ cash: "2" });
    expect(recordedResponse(owned, 0, "/api/portfolio", "/api/portfolio", 7)).toBeUndefined();
  });

  it("rota que nenhum quadro até o atual trouxe fica sem resposta", () => {
    expect(recordedResponse(frames, 5, "/api/portfolio", "/api/portfolio?b=2")).toBeUndefined();
  });
});
