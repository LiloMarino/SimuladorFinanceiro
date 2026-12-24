import type { TopicId } from "@/shared/lib/tutorial-topic-ids";
import type { paths } from "@/types/openapi.generated";

/** Corpo JSON de sucesso (200) de uma operação da API. */
type SuccessBody<Operation> = Operation extends {
  responses: { 200: { content: { "application/json": infer Body } } };
}
  ? Body
  : never;

/** Rotas de leitura que as telas do tutorial consultam. */
type RecordedGetPath =
  | "/api/achievements"
  | "/api/economic-indicators"
  | "/api/fixed-income"
  | "/api/fixed-income/{asset_uuid}"
  | "/api/fixed-income/{asset_uuid}/projection"
  | "/api/get-simulation-state"
  | "/api/pending"
  | "/api/portfolio"
  | "/api/portfolio/dividends"
  | "/api/portfolio/history"
  | "/api/portfolio/{ticker}"
  | "/api/session/me"
  | "/api/settings"
  | "/api/settings/notification-types"
  | "/api/simulation/players"
  | "/api/simulation/settings"
  | "/api/simulation/status"
  | "/api/simulation/{simulation_id}"
  | "/api/statistics/composition"
  | "/api/statistics/highlights"
  | "/api/statistics/next-update"
  | "/api/statistics/operations"
  | "/api/statistics/overview"
  | "/api/statistics/returns"
  | "/api/statistics/risk"
  | "/api/statistics/score-history"
  | "/api/strategies/me"
  | "/api/variable-income"
  | "/api/variable-income/{asset}"
  | "/api/variable-income/{asset}/corporate-events"
  | "/api/variable-income/{asset}/news"
  | "/api/variable-income/{asset}/orders"
  | "/api/variable-income/{asset}/patterns"
  | "/api/variable-income/{asset}/state-company";

/** Rotas de envio cuja resposta o roteiro guarda. */
type RecordedPostPath =
  | "/api/variable-income/{asset}/indicators"
  | "/api/variable-income/{asset}/order-preview"
  | "/api/variable-income/{asset}/orders";

type RecordedGet = {
  [P in RecordedGetPath]: {
    method: "get";
    /** Caminho como a API o declara; o `url` é o mesmo caminho com os valores e a query. */
    path: P;
    url: string;
    response: SuccessBody<paths[P]["get"]>;
  };
}[RecordedGetPath];

type RecordedPost = {
  [P in RecordedPostPath]: {
    method: "post";
    path: P;
    url: string;
    response: SuccessBody<paths[P]["post"]>;
  };
}[RecordedPostPath];

/** Uma resposta gravada da API. */
export type RecordedRoute = RecordedGet | RecordedPost;

/**
 * Quadro da partida gravada: a data do pregão e as rotas cuja resposta mudou desde o quadro anterior.
 * O que não consta no quadro vale como no último quadro que o trouxe.
 */
export type GuidedFrame = {
  date: string;
  routes: RecordedRoute[];
};

/** O gesto do jogador que cumpre um objetivo; `refusal` é a resposta à boleta ou ao título que pede outra coisa. */
type GuidedTrigger =
  /** Ordem de compra a mercado desta quantidade; o quadro `frame` é o que a compra gravou. */
  | { kind: "order"; ticker: string; quantity: number; frame: number; refusal: string }
  /** Aplicação deste valor neste título de renda fixa; o quadro `frame` é o que a aplicação gravou. */
  | { kind: "invest"; assetUuid: string; amount: number; frame: number; refusal: string }
  /** Tempo passando até o quadro `frame`. */
  | { kind: "time"; frame: number }
  /** Abrir a tela que lê esta rota. */
  | { kind: "visit"; path: string };

/**
 * Um passo do objetivo: o alvo da tela cujo caminho começa por `screen`. O destaque vai para o primeiro
 * da lista que está na página e ainda pede uma ação.
 */
export type GuidedPointer = {
  /** Prefixo do caminho da tela; vazio vale para qualquer tela (o item do menu). */
  screen: string;
  /** Identificador do alvo marcado na tela (`data-guided-target`). */
  target: string;
  /** O que o balão diz: a próxima ação. */
  balloon: string;
  /**
   * O que o controle precisa mostrar para o passo estar feito: o número do campo, ou o estado marcado do
   * botão, da chave ou da aba. Sem valor, o passo é o gesto no próprio alvo.
   */
  expects?: number | boolean;
  /** O passo vale só com o tempo andando */
  whileRunning?: boolean;
};

/** Destaque que o roteiro mostra por conta própria, com ou sem véu. */
export type GuidedHighlight = {
  target: string;
  balloon: string;
  veil: boolean;
};

export type GuidedObjective = {
  id: string;
  title: string;
  hint: string;
  /** Explicação em português claro de um termo do objetivo, mostrada numa dica ⓘ. */
  hintInfo?: string;
  /** Tópico do Como jogar que explica o termo da dica; o clique no ⓘ abre a janela nele. */
  hintTopic?: TopicId;
  trigger: GuidedTrigger;
  /** O que aconteceu e o que observar, lido no cartão verde ao cumprir. */
  completed: () => string;
  /** A linha curta que fica sob o objetivo depois de cumprido. */
  summary: () => string;
  /** O aviso quando o jogador aperta o play e o tempo ainda não pode andar neste objetivo. */
  holdTime: string;
  pointers: GuidedPointer[];
  /** Destaque que abre ao cumprir o objetivo. */
  onDone?: GuidedHighlight;
};

/** Um tutorial jogável: quadros gravados e objetivos, tudo em dado. */
export type GuidedScript = {
  id: string;
  /** Identificador da partida gravada, usado nas consultas de estatísticas. */
  simulationId: number;
  /** Frase sob o título do painel: como o tempo e os objetivos andam. */
  intro: string;
  /** Telas do menu que o tutorial abre (chaves do menu lateral); as demais ficam trancadas. */
  screens: readonly string[];
  frames: readonly GuidedFrame[];
  objectives: readonly GuidedObjective[];
  /** O que o painel diz quando o último objetivo fecha. */
  finish: () => string;
};
