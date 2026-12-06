import type { ToolKind } from "./chart-drawing";

type ToolEntry = {
  kind: ToolKind;
  label: string;
  /** A tecla que arma a ferramenta */
  key: string;
  /** Uma linha a mais na dica, quando o nome não basta */
  hint?: string;
};

export type ToolGroup = { title: string; tools: ToolEntry[] };

/** As ferramentas da barra, no grupo em que aparecem: desenhar deixa marca no gráfico; medir some no próximo clique. */
export const TOOL_GROUPS: ToolGroup[] = [
  {
    title: "Desenhar",
    tools: [
      { kind: "trend", label: "Tendência", key: "T" },
      { kind: "horizontal", label: "Horizontal", key: "H" },
      { kind: "channel", label: "Canal", key: "C" },
      { kind: "rectangle", label: "Retângulo", key: "R" },
      { kind: "fibonacci", label: "Fibonacci", key: "F" },
      { kind: "text", label: "Texto", key: "A" },
    ],
  },
  {
    title: "Medir",
    tools: [{ kind: "ruler", label: "Régua", key: "M", hint: "Mede a variação e os pregões" }],
  },
];

export const MAGNET_KEY = "I";

const TOOLS = TOOL_GROUPS.flatMap((group) => group.tools);

/** A ferramenta que a tecla arma; `undefined` para as demais teclas. */
export const toolOfKey = (key: string) => TOOLS.find((tool) => tool.key === key.toUpperCase());
