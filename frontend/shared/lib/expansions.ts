import { ChartPie, Factory, IdCardLanyard, Landmark, Vault, type LucideIcon } from "lucide-react";

export type ExpansionKey = "government" | "funds" | "life" | "bank" | "company";

type ExpansionInfo = {
  label: string;
  /** Uma frase: o que a expansão acrescenta à partida */
  description: string;
  highlights: string[];
  icon: LucideIcon;
  /** A variante das peças do design system na cor da expansão */
  variant: "government" | "fund" | "life" | "bank" | "company";
  /** Classe do fundo do emblema; literal para o Tailwind enxergar */
  emblemClass: string;
  /** Classe do fundo da faixa do cartão: a cor da expansão escurecendo para o fim */
  bannerClass: string;
};

/** As expansões que o host liga nas regras; uma expansão nova é uma entrada nova aqui. */
export const EXPANSIONS: Record<ExpansionKey, ExpansionInfo> = {
  government: {
    label: "Governo & Política",
    description: "Os jogadores fundam partidos e disputam a eleição para presidente.",
    highlights: [
      "Partidos com bandeiras, fundador, filiados e contribuições",
      "Eleitorado em seis grupos, cada um com apoio e rejeição por partido; pesquisa mensal e 2º turno",
      "Mandato de 4 anos, com uma reeleição",
      "Orçamento do país: cada imposto pesa na receita, o déficit vira dívida, e dívida alta encarece os títulos do Tesouro",
    ],
    icon: Landmark,
    variant: "government",
    emblemClass: "bg-expansion-government",
    bannerClass:
      "bg-[repeating-linear-gradient(135deg,rgb(255_255_255/0.07)_0_2px,transparent_2px_14px),linear-gradient(120deg,var(--expansion-government),var(--foreground))]",
  },
  funds: {
    label: "Gestoras",
    description: "Cada jogador abre a própria gestora, vende cotas aos amigos e disputa o controle.",
    highlights: [
      "Fundar a gestora com parte da carteira, em troca de cotas",
      "Oferta pública: os amigos investem em você",
      "Taxas todo mês e assembleia: os cotistas votam a troca do gestor",
    ],
    icon: ChartPie,
    variant: "fund",
    emblemClass: "bg-fund",
    bannerClass:
      "bg-[repeating-linear-gradient(135deg,rgb(255_255_255/0.07)_0_2px,transparent_2px_14px),linear-gradient(120deg,var(--fund),var(--fund-strong))]",
  },
  life: {
    label: "Vida e profissão",
    description: "Cada jogador vive de um salário, paga as contas e investe o que sobra.",
    highlights: [
      "Salário e despesa todo mês, no lugar do aporte fixo",
      "Imprevistos sorteados, iguais para todos",
      "Uma profissão por jogador, com 13º para quem tem direito, ou o mesmo salário para todos",
    ],
    icon: IdCardLanyard,
    variant: "life",
    emblemClass: "bg-expansion-life",
    bannerClass:
      "bg-[repeating-linear-gradient(135deg,rgb(255_255_255/0.07)_0_2px,transparent_2px_14px),linear-gradient(120deg,var(--expansion-life),var(--expansion-life-strong))]",
  },
  bank: {
    label: "Banco",
    description:
      "Cada jogador pode abrir um banco, captar dinheiro da sala e do público, emprestar e viver da diferença.",
    highlights: [
      "Fundar o banco com dinheiro próprio e captar vendendo CDB, LCI e LCA",
      "Escolher para quem emprestar: quem paga mais juro também dá mais calote",
      "Pagar parte do lucro em dividendos ou deixar no banco para emprestar mais",
    ],
    icon: Vault,
    variant: "bank",
    emblemClass: "bg-expansion-bank",
    bannerClass:
      "bg-[repeating-linear-gradient(135deg,rgb(255_255_255/0.07)_0_2px,transparent_2px_14px),linear-gradient(120deg,var(--expansion-bank),var(--expansion-bank-strong))]",
  },
  company: {
    label: "Empresas",
    description: "Cada jogador pode fundar uma empresa, produzir, vender e disputar a fatia do setor com os outros.",
    highlights: [
      "Quatro setores, cada um puxado por um indicador da economia: desemprego, juro, dólar ou PIB",
      "Decidir o preço, quanto produzir, quanto gastar com qualidade e quantas fábricas ter",
      "Contratos de fornecimento entre empresas, dívida em debêntures e ações na bolsa",
    ],
    icon: Factory,
    variant: "company",
    emblemClass: "bg-expansion-company",
    bannerClass:
      "bg-[repeating-linear-gradient(135deg,rgb(255_255_255/0.07)_0_2px,transparent_2px_14px),linear-gradient(120deg,var(--expansion-company),var(--expansion-company-strong))]",
  },
};
