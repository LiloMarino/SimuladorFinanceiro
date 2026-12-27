import type { LucideIcon } from "lucide-react";
import type { PendingType } from "./api";

/** Item de navegação (menu lateral, abas etc.) */

export interface NavItem {
  key: string;
  label: string;
  endpoint: string;
  icon: LucideIcon;
  /** Seção do menu; cada expansão da partida tem a sua, com o nome dela */
  group:
    | "Mercado"
    | "Você"
    | "Governo & Política"
    | "Gestoras"
    | "Banco"
    | "Empresas"
    | "Vida e profissão"
    | "Ferramentas";
  badge?: string;
  /** `warning`: selo âmbar (ferramentas de debug) */
  badgeTone?: "warning";
  /** Só aparece com o modo debug ligado e para o host */
  debugOnly?: boolean;
  /** Só aparece nas partidas com meta (fora da Clássica); o selo mostra o seu percentual */
  goalOnly?: boolean;
  /** Só aparece com uma profissão por jogador */
  professionsOnly?: boolean;
  /** Só aparece fora do viver de renda, que mostra o mesmo assunto na Meta */
  outsideIndependence?: boolean;
  /** O selo mostra o placar de conquistas ("9/24"), com um ponto dourado quando há alguma nova */
  achievementTally?: boolean;
  /** Ponto vermelho no item enquanto há parcela em atraso ou sem caixa para cobrir */
  creditAlert?: boolean;
  /** O selo mostra o modo do jogador (Ligada/Desligada), com o ponto da pendência de estratégia desligada por erro */
  strategyStatus?: boolean;
  /** Ponto no item enquanto há pendência de um destes tipos: vermelho se alguma é grave, âmbar se são só avisos */
  pendingTypes?: PendingType[];
  /** Abre a janela Como jogar em vez de navegar; só aparece quando o jogador escolheu o acesso pelo menu */
  tutorial?: boolean;
  /** O selo mostra quantas ofertas públicas estão abertas, enquanto há alguma */
  offersCount?: boolean;
  /** Só aparece nas partidas com a expansão ligada */
  expansion?: "government" | "funds" | "life" | "bank" | "company";
  /** Só aparece nas partidas com a regra de opções e futuros ligada */
  derivativesOnly?: boolean;
}

export type RedirectState = {
  from?: {
    pathname: string;
  };
};
