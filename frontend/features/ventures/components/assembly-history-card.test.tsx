import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { AssemblyHistoryCard, type AssemblyHistoryRow } from "./assembly-history-card";

const row = (id: number, startedOn: string, closedOn: string): AssemblyHistoryRow => ({
  id,
  title: "Troca de gestor",
  convener: "Ana",
  startedOn,
  closedOn,
  approved: true,
  note: null,
  score: "60% a 40%",
});

const render = (rows: AssemblyHistoryRow[]) => renderToStaticMarkup(<AssemblyHistoryCard rows={rows} />);

describe("AssemblyHistoryCard", () => {
  it("escreve o ano do período uma vez, no fim", () => {
    expect(render([row(1, "2018-03-22", "2018-03-28")])).toContain("22/03 a 28/03/2018");
  });

  it("leva o ano nas duas pontas quando o período atravessa a virada", () => {
    expect(render([row(1, "2017-12-28", "2018-01-03")])).toContain("28/12/2017 a 03/01/2018");
  });
});
