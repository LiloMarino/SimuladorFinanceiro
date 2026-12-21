import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import type { AchievementUnlockedEvent } from "@/types";
import { AchievementToast } from "./achievement-toast";

type Unlocked = AchievementUnlockedEvent["achievements"][number];

const firstBuy: Unlocked = {
  code: "first_buy",
  name: "Primeira compra",
  description: "Compre qualquer ativo pela primeira vez.",
  icon: "SHOPPING_CART",
  category: "FIRST_STEPS",
  secret: false,
  goal: null,
  unit: null,
};

const punctual: Unlocked = {
  code: "punctual",
  name: "Pontual",
  description: "Pague uma parcela em dia.",
  icon: "HOURGLASS",
  category: "MATCH",
  secret: false,
  goal: null,
  unit: null,
};

const million: Unlocked = {
  code: "networth_1m",
  name: "Primeiro milhão",
  description: "Chegue a R$ 1 milhão de patrimônio.",
  icon: "GEM",
  category: "WEALTH",
  secret: false,
  goal: "1000000.00",
  unit: "BRL",
};

const hidden: Unlocked = {
  code: "empty_cash",
  name: "Caixa vazio",
  description: "Zere o caixa.",
  icon: "WALLET",
  category: "SECRET",
  secret: true,
  goal: null,
  unit: null,
};

function render(achievements: Unlocked[]) {
  return renderToStaticMarkup(
    <AchievementToast achievements={achievements} onSee={() => undefined} onClose={() => undefined} />,
  );
}

describe("AchievementToast", () => {
  it("mostra nome, descrição, categoria e o atalho de uma conquista só", () => {
    const html = render([firstBuy]);

    expect(html).toContain("Primeira compra");
    expect(html).toContain("Compre qualquer ativo pela primeira vez.");
    expect(html).toContain("Primeiros passos");
    expect(html).toContain("Conquista desbloqueada");
    expect(html).toContain("Ver conquista");
    expect(html).toContain('aria-label="Fechar aviso"');
  });

  it("não desenha a barra de meta na conquista sem unidade", () => {
    expect(render([firstBuy])).not.toContain("Meta");
  });

  it("desenha a barra cheia com a meta na conquista que tem unidade", () => {
    const html = render([million]);

    expect(html).toContain("Meta");
    expect(html).toMatch(/R\$\s1,0\smi de R\$\s1,0\smi/);
    expect(html).toContain('aria-valuenow="100"');
  });

  it("anuncia a conquista secreta como revelada", () => {
    const html = render([hidden]);

    expect(html).toContain("Conquista secreta revelada");
    expect(html).not.toContain("Conquista desbloqueada");
  });

  it("junta duas conquistas num aviso, com o botão no feminino plural", () => {
    const html = render([firstBuy, punctual]);

    expect(html).toContain("2 conquistas desbloqueadas");
    expect(html).toContain("Primeira compra");
    expect(html).toContain("Pontual");
    expect(html).toContain("Ver as duas");
    expect(html).not.toContain(" e mais ");
  });

  it("lista os três primeiros nomes e conta o resto", () => {
    const html = render([
      firstBuy,
      punctual,
      million,
      hidden,
      { ...firstBuy, code: "first_sale", name: "Primeira venda" },
    ]);

    expect(html).toContain("5 conquistas desbloqueadas");
    expect(html).toContain("Primeiro milhão");
    expect(html).not.toContain("Caixa vazio");
    expect(html).toContain(" e mais 2");
    expect(html).toContain("Ver as 5");
  });

  it("mostra cada categoria uma vez só", () => {
    const html = render([firstBuy, { ...firstBuy, code: "first_sale", name: "Primeira venda" }, punctual]);

    expect(html.match(/Primeiros passos/g)).toHaveLength(1);
    expect(html.match(/Partida/g)).toHaveLength(1);
  });
});
