import { cva } from "class-variance-authority";

export const buttonVariants = cva(
  "group/button inline-flex shrink-0 items-center justify-center rounded-lg border border-transparent bg-clip-padding text-sm font-semibold whitespace-nowrap transition-all outline-none select-none focus-visible:border-ring focus-visible:ring-3 focus-visible:ring-ring/50 active:not-aria-[haspopup]:translate-y-px disabled:pointer-events-none disabled:opacity-50 aria-invalid:border-destructive aria-invalid:ring-3 aria-invalid:ring-destructive/20 dark:aria-invalid:border-destructive/50 dark:aria-invalid:ring-destructive/40 [&_svg]:pointer-events-none [&_svg]:shrink-0 [&_svg:not([class*='size-'])]:size-4",
  {
    variants: {
      variant: {
        default: "bg-primary text-primary-foreground hover:bg-primary-hover",
        dark: "bg-foreground text-primary-foreground hover:bg-foreground/90",
        // Sobre fundo escuro (barra lateral, hero do fim de partida)
        inverse: "bg-sidebar-accent text-sidebar-accent-foreground hover:bg-sidebar-accent/80",
        outline:
          "border-input bg-card text-foreground hover:bg-subtle aria-expanded:bg-subtle aria-expanded:text-foreground",
        // Ação que apaga ou descarta, sem o peso do botão cheio
        "outline-destructive": "border-input bg-card text-destructive hover:bg-destructive-soft",
        // Ação que apaga lado a lado com ações neutras ("Duplicar · Remover"): o par lê como iguais, o ícone avisa
        "outline-destructive-icon": "border-input bg-card text-foreground hover:bg-subtle [&_svg]:text-destructive",
        // Resposta afirmativa sem o peso do botão cheio ("Sobe" do desafio da vela do lobby)
        "outline-success": "border-input bg-card text-success hover:bg-success-soft",
        // Chama a atenção para o que o jogador ainda não usou: contorno azul com halo
        "outline-highlight": "border-primary bg-card text-foreground ring-3 ring-primary/15 hover:bg-subtle",
        // Gatilho de um painel que fica azul enquanto aberto ("Indicadores" do gráfico)
        "outline-toggle":
          "border-input bg-card text-foreground hover:bg-subtle aria-expanded:border-info-border aria-expanded:bg-info-soft aria-expanded:text-info",
        // Gatilho de uma camada do gráfico (nome, contagem, seta); `data-active` marca a camada ligada
        layer:
          "border-input bg-card text-foreground hover:bg-subtle aria-expanded:bg-subtle data-active:border-info-border data-active:bg-info-soft data-active:text-info",
        // Gatilho de um seletor: caixa com borda e o valor escolhido à esquerda
        field:
          "justify-start border-input bg-card px-2.5 font-normal text-foreground hover:bg-subtle aria-expanded:bg-subtle",
        // Gatilho de um seletor cujo valor saiu do padrão: o mesmo campo, em tom info
        "field-info":
          "justify-start border-info-border bg-info-soft px-2.5 font-normal text-info hover:bg-info-soft/70 aria-expanded:bg-info-soft",
        secondary: "bg-secondary text-foreground hover:bg-secondary/80 aria-expanded:bg-secondary",
        ghost: "text-foreground hover:bg-muted aria-expanded:bg-muted",
        // Ação que apaga, sem caixa: texto vermelho que ganha fundo suave ao passar o mouse
        "ghost-destructive": "text-destructive hover:bg-destructive-soft",
        destructive:
          "bg-destructive text-destructive-foreground hover:bg-destructive/90 focus-visible:border-destructive/40 focus-visible:ring-destructive/20",
        info: "bg-info-soft text-info hover:bg-info-soft/70 aria-expanded:bg-info-soft",
        // Acesso ainda não usado: fundo azul claro com anel azul
        "info-outline":
          "bg-info-soft text-primary ring-1 ring-primary ring-inset hover:bg-info-soft/70 [&_svg:not([class*='size-'])]:size-4.5",
        success: "bg-success text-success-foreground hover:bg-success/90 focus-visible:ring-success/20",
        warning: "bg-warning text-warning-foreground hover:bg-warning/90 focus-visible:ring-warning/20",
        // Ação feita pela conta de uma gestora
        fund: "bg-fund text-fund-foreground hover:bg-fund/90 focus-visible:ring-fund/20",
        // Ação feita pela conta do Fundo Soberano
        government:
          "bg-expansion-government text-expansion-government-foreground hover:bg-expansion-government/90 focus-visible:ring-expansion-government/20",
        // Ação da expansão Banco
        bank: "bg-expansion-bank text-expansion-bank-foreground hover:bg-expansion-bank/90 focus-visible:ring-expansion-bank/20",
        company:
          "bg-expansion-company text-expansion-company-foreground hover:bg-expansion-company/90 focus-visible:ring-expansion-company/20",
        link: "h-auto px-0 text-primary hover:text-primary-hover",
        "link-destructive": "h-auto px-0 text-destructive hover:text-destructive/80",
        // Link sobre a faixa da gestora: texto claro sublinhado
        "link-fund":
          "h-auto px-0 font-semibold text-fund-foreground underline underline-offset-3 hover:text-fund-foreground/80",
        // Link sobre a faixa do Fundo Soberano: texto claro sublinhado
        "link-government":
          "h-auto px-0 font-semibold text-expansion-government-foreground underline underline-offset-3 hover:text-expansion-government-foreground/80",
        // Botão sem caixa sobre o fundo escuro do aviso (fechar): cinza que clareia ao passar o mouse
        "toast-ghost": "text-toast-muted hover:bg-white/10 hover:text-toast-foreground",
        // Ação em texto azul no rodapé do aviso ("Ver conquista")
        "toast-action": "text-toast-info hover:bg-toast-info/12",
        // Ação secundária em texto, ao lado de um título ("Restaurar padrão")
        "link-muted": "h-auto px-0 font-normal text-muted-foreground hover:text-foreground",
        // Título de uma linha clicável: o ::after estica o clique e o anel do foco sobre a linha, que é `relative`
        "row-title":
          "inline justify-start rounded-none border-0 text-left text-[15px] whitespace-normal text-foreground transition-none after:absolute after:inset-0 focus-visible:ring-0 focus-visible:after:inset-ring-2 focus-visible:after:inset-ring-ring active:not-aria-[haspopup]:translate-none [&_svg]:ml-1 [&_svg]:inline [&_svg]:align-[-2px] [&_svg]:text-faint-foreground",
      },
      size: {
        default: "h-10 gap-2 px-4",
        xs: "h-6 gap-1 rounded-md px-2 text-xs [&_svg:not([class*='size-'])]:size-3",
        sm: "h-8 gap-1.5 px-3 text-[13px] [&_svg:not([class*='size-'])]:size-3.5",
        lg: "h-11 gap-2 px-5",
        // Botão grande de texto longo: a altura cresce e o texto quebra linha em vez de alargar o botão
        "lg-wrap": "h-auto min-h-11 gap-2 px-5 py-2 text-center whitespace-normal",
        // Gatilho de seletor: 40 px, mais folga à esquerda que à direita, onde fica a seta
        field: "h-10 gap-2 pr-2.5 pl-3",
        // Gatilho de seletor de 32 px, na altura dos controles de uma faixa
        "field-sm": "h-8 gap-1.5 pr-2 pl-2.5 text-[13px] [&_svg:not([class*='size-'])]:size-3.5",
        // Altura do conteúdo: botão que carrega mais de uma linha (bloco da corrida na topbar)
        auto: "h-auto gap-3 py-1.5 pr-3 pl-2.5 text-left",
        xl: "h-12 gap-2 px-6 text-base [&_svg:not([class*='size-'])]:size-[18px]",
        // Linha de uma lista vertical de ações, no tamanho das linhas do ToggleGroup `list`
        list: "h-9 w-full justify-start gap-2 px-3 text-[13px] font-medium",
        // O − e o + da quantidade: largura fixa, onde cabe do ícone a "+10.000"
        stepper: "h-10 w-16 font-mono text-[13px] tabular-nums",
        // O − e o + dentro de tabela
        "stepper-sm": "h-8 w-8 rounded-md font-mono text-xs tabular-nums",
        icon: "size-10",
        "icon-xs": "size-6 rounded-md [&_svg:not([class*='size-'])]:size-3",
        "icon-md": "size-9",
        "icon-sm": "size-8",
        "icon-lg": "size-11",
      },
    },
    compoundVariants: [
      // O link não tem caixa: o espaçamento do tamanho não se aplica
      { variant: ["link", "link-destructive", "link-fund", "link-government", "link-muted"], className: "px-0" },
      // O título da linha é texto corrido: sem a altura e a folga do tamanho
      { variant: "row-title", className: "h-auto px-0" },
      // O link da faixa da conta tem a altura do texto, qualquer que seja o tamanho
      { variant: ["link-fund", "link-government"], className: "h-auto" },
      // O fechar do aviso é um quadrado de 28 px de canto arredondado
      { variant: "toast-ghost", className: "size-7 rounded-lg" },
      // A ação do aviso tem a altura do texto e a folga do rodapé
      { variant: "toast-action", className: "h-7 gap-0.5 px-1.5" },
      // A seta do gatilho de camada pede menos folga à direita
      { variant: "layer", className: "pr-2 pl-2.5" },
    ],
    defaultVariants: {
      variant: "default",
      size: "default",
    },
  },
);
