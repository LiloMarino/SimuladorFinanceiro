import type { IChartApi, ISeriesApi, SeriesType } from "lightweight-charts";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createDrawingEditor, type TextRequest } from "./chart-drawing-editor";

const COLORS = { stroke: "#000", label: "#000", labelText: "#fff", up: "#0a0", down: "#a00" };
const DAYS = ["2020-01-02", "2020-01-03", "2020-01-06", "2020-01-07"];

// O container do gráfico, reduzido ao que o editor usa dele: ouvir eventos e informar a caixa
class FakeContainer extends EventTarget {
  dataset: Record<string, string> = {};
  getBoundingClientRect = () => ({ left: 0, top: 0 });
}

const fakeChart = {
  timeScale: () => ({ width: () => 400, coordinateToLogical: (x: number) => x / 100 }),
  paneSize: () => ({ height: 300 }),
  applyOptions: vi.fn(),
} as unknown as IChartApi;

const fakeSeries = {
  attachPrimitive: vi.fn(),
  detachPrimitive: vi.fn(),
  coordinateToPrice: (y: number) => 100 - y / 10,
} as unknown as ISeriesApi<SeriesType>;

// O mousedown com o stopPropagation espionado: o espião diz se o evento parou no container
const mouseDown = () => {
  const event = new Event("mousedown", { cancelable: true });
  return Object.assign(event, { stopped: vi.spyOn(event, "stopPropagation") });
};

const click = (container: FakeContainer) => {
  const pointerdown = Object.assign(new Event("pointerdown", { cancelable: true }), {
    button: 0,
    clientX: 150,
    clientY: 80,
  });
  container.dispatchEvent(pointerdown);
  // O navegador manda o mousedown do mesmo clique logo depois do pointerdown
  const mousedown = mouseDown();
  container.dispatchEvent(mousedown);
  return mousedown;
};

describe("ferramenta Texto no editor de desenhos", () => {
  let container: FakeContainer;
  let requests: TextRequest[];
  const onChange = vi.fn();

  const armText = () => {
    const editor = createDrawingEditor({
      container: container as unknown as HTMLElement,
      chart: fakeChart,
      series: fakeSeries,
      env: { days: DAYS, offset: 0, colors: COLORS },
      candleAt: () => undefined,
      magnet: () => false,
      onChange,
      onToolChange: vi.fn(),
      onTextRequest: (request) => requests.push(request),
    });
    editor.start("text");
    return editor;
  };

  beforeEach(() => {
    vi.stubGlobal("window", new EventTarget());
    container = new FakeContainer();
    requests = [];
    onChange.mockClear();
  });

  afterEach(() => vi.unstubAllGlobals());

  it("o clique no gráfico abre o pedido de texto no ponto clicado", () => {
    armText();
    click(container);
    expect(requests).toHaveLength(1);
    expect(requests[0]?.at).toEqual({ x: 150, y: 80 });
  });

  it("o mousedown do clique que abriu o pedido para no container e não chega ao gráfico", () => {
    armText();
    const mousedown = click(container);
    expect(mousedown.defaultPrevented).toBe(true);
    expect(mousedown.stopped).toHaveBeenCalled();
  });

  it("o texto respondido vira a anotação gravada", () => {
    armText();
    click(container);
    requests[0]?.done("Suporte");
    expect(onChange).toHaveBeenCalledOnce();
    expect(onChange.mock.calls[0]?.[0]).toMatchObject([{ kind: "text", text: "Suporte" }]);
  });

  it("depois de respondido, o mousedown volta ao comportamento do navegador", () => {
    armText();
    click(container);
    requests[0]?.done("Suporte");
    const mousedown = mouseDown();
    container.dispatchEvent(mousedown);
    expect(mousedown.defaultPrevented).toBe(false);
    expect(mousedown.stopped).not.toHaveBeenCalled();
  });

  it("só o clique que abre o pedido guarda o foco: os mousedown seguintes seguem livres", () => {
    armText();
    click(container);
    const next = mouseDown();
    container.dispatchEvent(next);
    expect(next.defaultPrevented).toBe(false);
    expect(next.stopped).not.toHaveBeenCalled();
  });

  it("sem a ferramenta Texto, o mousedown do gráfico segue livre", () => {
    const editor = armText();
    editor.cancel();
    const mousedown = click(container);
    expect(mousedown.defaultPrevented).toBe(false);
    expect(mousedown.stopped).not.toHaveBeenCalled();
  });
});
