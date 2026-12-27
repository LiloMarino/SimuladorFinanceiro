import { cva } from "class-variance-authority";

export const badgeVariants = cva(
  "group/badge inline-flex w-fit shrink-0 items-center justify-center gap-1.5 overflow-hidden rounded-full border border-transparent px-2 text-xs font-medium whitespace-nowrap transition-all focus-visible:border-ring focus-visible:ring-[3px] focus-visible:ring-ring/50 [&>svg]:pointer-events-none [&>svg]:size-3!",
  {
    variants: {
      variant: {
        default: "bg-primary text-primary-foreground",
        secondary: "bg-muted text-secondary-foreground",
        success: "bg-success-soft text-success",
        warning: "bg-warning-soft text-warning",
        destructive: "bg-destructive-soft text-destructive",
        // Nível Muito difícil dos bots: o vermelho escuro acima do destructive
        "very-hard": "bg-very-hard-soft text-very-hard",
        // Nível Lendário dos bots: quase preto, com texto branco
        legendary: "bg-legendary font-semibold text-legendary-foreground",
        info: "bg-info-soft text-info",
        // Rótulo sobre uma linha de diagrama: a borda separa o selo do traço que passa por baixo
        "info-outline": "border-info-border bg-info-soft text-info",
        "destructive-outline": "border-destructive/30 bg-destructive-soft text-destructive",
        secret: "bg-secret-soft text-secret",
        dividend: "bg-dividend-soft text-dividend",
        split: "bg-split-soft text-split",
        federation: "bg-federation-soft text-federation",
        fund: "bg-fund-soft text-fund-strong",
        bank: "bg-expansion-bank-soft text-expansion-bank-strong",
        company: "bg-expansion-company-soft text-expansion-company-strong",
        // Etiqueta da conta do Fundo Soberano: o tom suave da expansão Governo & Política
        government: "bg-expansion-government-soft text-expansion-government-strong",
        // Selo de empresa estatal: a cor da expansão Governo & Política, cheia e com texto branco
        state: "bg-expansion-government font-semibold text-white",
        // Selo de empresa estatal sobre fundo claro: o tom suave da expansão, com o texto escuro dela
        "state-soft": "bg-expansion-government-soft font-semibold text-expansion-government-strong",
        outline: "border-input bg-card text-foreground",
        // Etiqueta neutra de um card (profissão, "Bot"): a borda separa o selo do fundo do card
        label: "border-label-border bg-muted text-secondary-foreground",
        // Selo de destaque sobre fundo claro: o contraste máximo do tema
        inverse: "bg-foreground text-background",
        // Selo sobre fundo azul (aba do Como jogar): branco com texto azul
        "on-primary": "bg-primary-foreground text-primary",
        // Selo no menu lateral: o tom do item ativo, sobre o fundo escuro
        sidebar: "bg-sidebar-accent text-sidebar-foreground",
        // Categoria de uma conquista no aviso: ponto e texto na cor da categoria, vinda da variável --tint
        category:
          "gap-2 px-0 font-medium text-(--tint) before:size-2 before:shrink-0 before:rounded-full before:bg-current before:content-['']",
        // Selo de equipe: a cor vem da variável --team, definida por quem renderiza
        // Selo de equipe sobre fundo escuro: cor cheia e texto branco
        "team-solid": "rounded-md bg-(--team) font-semibold text-white [&>svg]:fill-white [&>svg]:stroke-white",
        team: "rounded-md border-[color-mix(in_srgb,var(--team)_25%,transparent)] bg-[color-mix(in_srgb,var(--team)_8%,transparent)] font-semibold text-foreground [&>svg]:fill-(--team) [&>svg]:stroke-(--team)",
        // Selo de bandeira: a cor vem da variável --tint, definida por quem renderiza
        tint: "rounded-md bg-[color-mix(in_srgb,var(--tint)_12%,transparent)] text-(--tint)",
        // Selo de quem pôs a ordem no livro: a cor do jogador vem das variáveis --owner e --owner-foreground, definidas por quem renderiza
        "owner-player": "min-w-[34px] rounded-md bg-(--owner) font-bold tracking-wide text-(--owner-foreground)",
        "owner-fund": "min-w-[34px] rounded-md bg-fund font-bold tracking-wide text-fund-foreground",
        "owner-neutral": "min-w-[34px] rounded-md bg-sidebar-muted font-bold tracking-wide text-white",
        // Selo de edição extra do jornal
        breaking: "rounded-md bg-destructive font-bold tracking-wide text-white",
        // Contagem do que espera resposta do jogador ("1" convite): vermelho cheio
        count: "bg-destructive font-bold text-white",
        // Selo da oferta que só a profissão do jogador recebe: o tom suave da cor primária
        profession: "bg-primary/10 text-primary",
        // Nota neutra de uma frase, como o motivo de uma opção travada
        note: "bg-muted text-muted-foreground",
      },
      size: {
        default: "h-6",
        sm: "h-5 px-1.5",
        // Chip sobre o gráfico, na altura das legendas das séries
        chip: "h-6.5 rounded-md px-2 font-normal",
        // Etiqueta de estado ao lado de um nome ("Nova", "Secreta")
        tag: "h-5 rounded-md px-[7px] text-xs font-semibold",
        // Selo de estado da partida, na altura dos controles da topbar
        status: "h-8 px-3 text-[13px]",
        // Contador ao lado do rótulo de um botão
        count: "h-5 min-w-5 px-1.5 text-xs",
        // Etiqueta de uma linha que cabe na largura do contêiner: o excesso vira reticências
        "tag-fit": "inline-block h-5 max-w-full shrink truncate rounded-md px-[7px] text-xs leading-5 font-semibold",
        // Nota de uma frase que quebra linha, alinhada à esquerda
        note: "h-auto min-h-6 justify-start rounded-md px-2.5 py-1 text-left whitespace-normal",
        // Rótulo curto de diagrama que quebra linha, justo no texto
        "note-tight":
          "h-auto justify-start rounded-md px-1.5 py-0.5 text-left leading-tight font-semibold whitespace-normal",
        // Círculo numerado de um passo
        step: "size-5.5 px-0 font-semibold",
      },
      // Pulsação lenta, para o estado que o jogador não pode esquecer
      pulse: {
        true: "motion-safe:animate-pulse",
        false: "",
      },
      // Valores e códigos: fonte mono com algarismos alinhados
      numeric: {
        true: "font-mono font-semibold tabular-nums",
        false: "",
      },
    },
    defaultVariants: {
      variant: "default",
      size: "default",
      numeric: false,
      pulse: false,
    },
  },
);
