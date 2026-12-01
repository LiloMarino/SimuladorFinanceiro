import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";
import { PROFESSIONS, visibleProfession, type RoomRules } from "@/shared/lib/professions";
import { displayMoneyWhole } from "@/shared/lib/utils/display";
import { ProfessionCards } from "./profession-cards";

const room: RoomRules = {
  funds_enabled: true,
  government_enabled: true,
  inflation_adjusted: true,
  monthly_salary: "8000",
  start_date: "2010-01-01",
};

function render(overrides: Partial<RoomRules> = {}) {
  return renderToStaticMarkup(<ProfessionCards room={{ ...room, ...overrides }} selected={null} onSelect={vi.fn()} />);
}

describe("ProfessionCards", () => {
  it("cada número que o card cita traz uma dica ao lado", () => {
    const html = render();
    for (const profession of [
      "PUBLIC_SERVANT",
      "LANDLORD",
      "BROKER",
      "COMMISSIONED",
      "OFFERS_BANKER",
      "HEIR",
    ] as const) {
      const hinted = visibleProfession(profession, room);
      const points = [...hinted.gains, ...hinted.losses].filter((point) => point.hint);
      expect(points.length, profession).toBeGreaterThan(0);
      for (const point of points) expect(html).toContain(`aria-label="Como funciona: ${point.text}"`);
    }
  });

  it("todo ponto que cita um número tem dica", () => {
    for (const profession of Object.keys(PROFESSIONS) as (keyof typeof PROFESSIONS)[]) {
      const { gains, losses } = PROFESSIONS[profession];
      for (const point of [...gains, ...losses].filter((p) => /\d/.test(p.text))) {
        expect(point.hint, `${profession}: ${point.text}`).toBeTruthy();
      }
    }
  });

  it("o card mostra a renda de partida de cada profissão pelo múltiplo novo", () => {
    const html = render();
    expect(PROFESSIONS.BROKER.incomeMultiple).toBe(1.05);
    expect(PROFESSIONS.OFFERS_BANKER.incomeMultiple).toBe(1.05);
    expect(html).toContain(displayMoneyWhole(8400));
  });

  it("a dica não fica dentro do botão que escolhe a profissão", () => {
    const html = render();
    const radios = html.match(/<button[^>]*role="radio"[\s\S]*?<\/button>/g) ?? [];
    expect(radios.length).toBeGreaterThan(0);
    for (const radio of radios) expect(radio).not.toContain("Como funciona");
  });

  it("sem correção pela inflação o aumento fixo do servidor some do card", () => {
    expect(render({ inflation_adjusted: false })).not.toContain("Aumento de 1% ao ano");
    expect(render()).toContain("Aumento de 1% ao ano acima da inflação");
  });
});
