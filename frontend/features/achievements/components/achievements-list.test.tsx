import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import type { Achievement, AchievementCode } from "@/types";
import { AchievementsList } from "./achievements-list";

const CODES: AchievementCode[] = [
  "first_buy",
  "first_fixed_income",
  "first_sale",
  "hands_on",
  "first_candle_read",
  "doubled_capital",
  "networth_100k",
  "networth_1m",
  "networth_1b",
  "many_baskets",
  "every_sector",
  "outperformed_storm",
];

// As duas primeiras estão desbloqueadas; as outras dez, bloqueadas: a conquista 12 cai fora da primeira página
const achievements: Achievement[] = CODES.map((code, index) => ({
  code,
  name: `Conquista ${index + 1}`,
  description: "Descrição",
  icon: "TROPHY",
  category: "MARKET",
  secret: false,
  unlock:
    index < 2
      ? {
          unlocked_at: `2026-12-0${index + 1}T12:00:00Z`,
          game_date: "2030-01-01",
          simulation_id: null,
          simulation_name: null,
          is_new: false,
        }
      : null,
  progress: null,
}));

function render(highlightCodes?: AchievementCode[]) {
  return renderToStaticMarkup(
    <MemoryRouter>
      <AchievementsList
        achievements={achievements}
        onRetry={() => undefined}
        canPlay={false}
        highlightCodes={highlightCodes}
      />
    </MemoryRouter>,
  );
}

describe("AchievementsList", () => {
  it("guarda a conquista da última posição atrás do 'Mostrar todas'", () => {
    const html = render();

    expect(html).not.toContain('id="achievement-outperformed_storm"');
    expect(html).toContain("Mostrando 10 de 12");
  });

  it("mostra a lista inteira e marca as conquistas do aviso, mesmo as da segunda página", () => {
    const html = render(["outperformed_storm", "first_buy"]);

    expect(html).toContain('id="achievement-outperformed_storm"');
    expect(html).toContain("Mostrando 12 de 12");
    expect(html.match(/data-highlighted="true"/g)).toHaveLength(2);
    expect(html).toMatch(/id="achievement-first_buy"[^>]*data-highlighted="true"/);
  });

  it("não marca nenhuma linha sem aviso", () => {
    expect(render()).not.toContain("data-highlighted");
  });
});
