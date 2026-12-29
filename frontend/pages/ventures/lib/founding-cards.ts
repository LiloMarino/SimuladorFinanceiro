import type { VentureKind } from "@/types";

type FoundingCardText = {
  tagline: string;
  earns: string;
  costs: string;
  decides: string;
  breaks: string;
  found: string;
  open: string;
  /** A frase do tipo que o jogador perdeu e ainda não pode fundar de novo */
  lost: string;
  /** O que diz a quem já tem, depois do nome */
  owned: string;
};

export const FOUNDING_CARDS: Record<VentureKind, FoundingCardText> = {
  fund: {
    tagline: "Você investe o dinheiro dos outros",
    earns: "Cobra uma taxa sobre o que os cotistas aplicam, e outra quando a cota rende mais que o CDI.",
    costs: "Nada. Ela nasce vazia e você leva da carteira o que quiser.",
    decides: "O que comprar e vender, a taxa e quando buscar mais cotistas.",
    breaks: "Os cotistas resgatam depois de uma queda, e ela vende barato para pagar.",
    found: "Fundar uma gestora",
    open: "Abrir a gestora",
    lost: "Você perdeu a sua gestora.",
    owned: "Para fundar outra, você precisa não comandar nenhuma.",
  },
  bank: {
    tagline: "Você pega dinheiro barato e empresta caro",
    earns: "Paga pouco a quem aplica no CDB dele e cobra mais de quem pega empréstimo. A diferença é o lucro.",
    costs: "Metade do seu caixa inicial, no mínimo. Vira o capital do banco.",
    decides: "Para quem emprestar, quanto pagar no CDB e quanto deixar no caixa.",
    breaks: "Quem deve não paga, ou o público corre para sacar e falta caixa.",
    found: "Fundar um banco",
    open: "Abrir o banco",
    lost: "Seu banco quebrou.",
    owned: "É um por jogador.",
  },
  company: {
    tagline: "Você produz e vende",
    earns: "Compra material, produz e vende num setor. O que sobra depois dos custos é o lucro.",
    costs: "Metade do seu caixa inicial, no mínimo. Paga a primeira fábrica.",
    decides: "O preço, quanto produzir, a qualidade e quando abrir uma fábrica.",
    breaks: "A venda cai e a folha das fábricas continua, até faltar caixa.",
    found: "Fundar uma empresa",
    open: "Abrir a empresa",
    lost: "Sua empresa quebrou.",
    owned: "É uma por jogador.",
  },
};
