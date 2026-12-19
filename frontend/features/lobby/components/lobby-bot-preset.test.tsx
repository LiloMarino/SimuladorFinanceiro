import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import type { RoomPlayer, StrategyInfo } from "@/types";
import { LobbyBotConfig, LobbyBotLevel } from "./lobby-bot-preset";

const strategies = [
  {
    key: "rsi",
    name: "IFR",
    params: [{ key: "period", kind: "int", default: 14 }],
    presets: [
      {
        key: "rsi.best",
        name: "Melhor nos testes",
        level: "hard",
        score: 14.1,
        score_low: 11,
        score_high: 17,
        params: { period: 7 },
      },
    ],
  },
] as unknown as StrategyInfo[];

const bot = (params: Record<string, number>): NonNullable<RoomPlayer["bot"]> => ({
  strategy_key: "rsi",
  strategy_name: "IFR",
  params,
  locked: false,
});

describe("LobbyBotConfig", () => {
  it("diz a estratégia e a configuração pronta reconhecida pelos parâmetros", () => {
    const html = renderToStaticMarkup(<LobbyBotConfig bot={bot({ period: 7 })} strategies={strategies} />);

    expect(html).toContain("IFR · Melhor nos testes");
  });

  it("diz Personalizado quando os parâmetros não são os de nenhuma configuração", () => {
    const html = renderToStaticMarkup(<LobbyBotConfig bot={bot({ period: 9 })} strategies={strategies} />);

    expect(html).toContain("IFR · Personalizado");
  });

  it("quebra em até duas linhas e guarda o texto inteiro no title", () => {
    const html = renderToStaticMarkup(<LobbyBotConfig bot={bot({ period: 7 })} strategies={strategies} />);

    expect(html).toContain("line-clamp-2");
    expect(html).toContain('title="IFR · Melhor nos testes"');
  });

  it("enquanto a lista não chegou, diz só a estratégia", () => {
    const html = renderToStaticMarkup(<LobbyBotConfig bot={bot({ period: 7 })} strategies={undefined} />);

    expect(html).not.toContain("·");
  });
});

describe("LobbyBotLevel", () => {
  it("mostra o selo do nível da configuração reconhecida", () => {
    const html = renderToStaticMarkup(<LobbyBotLevel bot={bot({ period: 7 })} strategies={strategies} />);

    expect(html).toContain("Difícil");
    expect(html).toContain('data-slot="badge"');
  });

  it("não mostra selo no bot personalizado", () => {
    const html = renderToStaticMarkup(<LobbyBotLevel bot={bot({ period: 9 })} strategies={strategies} />);

    expect(html).not.toContain('data-slot="badge"');
    expect(html).not.toContain('<span class="inline');
  });
});
