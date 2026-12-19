import { renderToStaticMarkup } from "react-dom/server";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { TickerPillsField } from "./ticker-pills-field";

const names = vi.hoisted((): Record<string, { ticker: string; name: string }[]> => ({
  PETR4: [{ ticker: "PETR4", name: "Petrobras PN" }],
  XXXX9: [],
}));
const search = vi.hoisted(() => vi.fn());

vi.mock("../hooks/queries/useTickerSearch", () => ({ useTickerSearch: search }));

beforeEach(() => {
  search.mockReset();
  // A busca responde só para os códigos de `names`; os demais seguem sem resposta
  search.mockImplementation((query: string, { enabled }: { enabled: boolean }) => ({
    data: enabled ? names[query] : undefined,
    isSuccess: enabled && query in names,
    isFetching: false,
  }));
});

const render = (codes: string[], draft: string) =>
  renderToStaticMarkup(<TickerPillsField id="codes" codes={codes} draft={draft} onChange={() => {}} />);

describe("campo de códigos em pílulas", () => {
  it("mostra cada código fechado como pílula com o nome da empresa e o botão de tirar", () => {
    const html = render(["PETR4"], "");
    expect(html).toContain("PETR4");
    expect(html).toContain("Petrobras PN");
    expect(html).toContain('aria-label="Tirar PETR4"');
  });

  it("sem resposta da busca, a pílula mostra só o código", () => {
    const html = render(["VALE3"], "");
    expect(html).toContain("VALE3");
    expect(html).toContain('aria-label="Tirar VALE3"');
    expect(html).not.toContain("Código não encontrado");
  });

  it("o código que a busca não reconhece fica com a pílula de aviso", () => {
    const html = render(["XXXX9"], "");
    expect(html).toContain("Código não encontrado");
    expect(html).toContain("bg-warning-soft");
  });

  it("o código de fora da B3 vai sem aviso, só com o código", () => {
    const html = render(["BTC-USD"], "");
    expect(html).toContain("BTC-USD");
    expect(html).not.toContain("Código não encontrado");
  });

  it("a sugestão acompanha só o código em digitação", () => {
    const html = render(["PETR4"], "VAL");
    expect(html).toContain('value="VAL"');
    expect(search).toHaveBeenCalledWith("VAL", { enabled: true });
    expect(search.mock.calls.every(([query]) => !String(query).includes(","))).toBe(true);
  });
});
