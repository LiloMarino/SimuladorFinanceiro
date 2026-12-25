import type { GuidedAnswer } from "@/shared/lib/guided-transport";
import type { TopicId } from "@/shared/lib/tutorial-topic-ids";
import type { paths } from "@/types/openapi.generated";

/** Métodos que mudam alguma coisa na partida. */
export type SendMethod = "post" | "put" | "patch" | "delete";

type JsonBody<Response> = Response extends { content: { "application/json": infer Body } } ? Body : never;

/** Corpo JSON de sucesso (200) de uma operação da API. */
type SuccessBody<Operation> = Operation extends { responses: { 200: infer Response } } ? JsonBody<Response> : never;

/** O que um envio responde, pelo status de sucesso que a API declara; a gravação de uma ação traz o status. */
type SendAnswer<Operation> = Operation extends { responses: infer Responses }
  ? | (Responses extends { 200: infer Response } ? { status?: 200; response: JsonBody<Response> } : never)
    | (Responses extends { 201: infer Response } ? { status?: 201; response: JsonBody<Response> } : never)
    | (Responses extends { 204: unknown } ? { status: 204; response?: undefined } : never)
  : never;

type RecordedGet<Path extends keyof paths> = {
  [P in Path]: {
    method: "get";
    /** Caminho como a API o declara; o `url` é o mesmo caminho com os valores e a query. */
    path: P;
    url: string;
    /** A gestora por onde a chamada sai; ausente na carteira pessoal. */
    account?: number;
    response: SuccessBody<paths[P]["get"]>;
  };
}[Path];

type RecordedSend<Path extends keyof paths> = {
  [P in Path]: {
    [Method in SendMethod]: { method: Method; path: P; url: string; account?: number } & SendAnswer<paths[P][Method]>;
  }[SendMethod];
}[Path];

/** Uma resposta gravada da API. Cada arquivo de quadros declara os caminhos que a receita dele lê e envia. */
export type RecordedRoute<GetPath extends keyof paths = keyof paths, SendPath extends keyof paths = keyof paths> =
  | RecordedGet<GetPath>
  | RecordedSend<SendPath>;

/**
 * Quadro da partida gravada: a data do pregão e as rotas cuja resposta mudou desde o quadro anterior.
 * O que não consta no quadro vale como no último quadro que o trouxe.
 */
export type GuidedFrame<GetPath extends keyof paths = keyof paths, SendPath extends keyof paths = keyof paths> = {
  date: string;
  /** Quadro da passagem rápida: dura o mínimo em qualquer velocidade. */
  passage?: true;
  routes: RecordedRoute<GetPath, SendPath>[];
};

/** O gesto do jogador que cumpre um objetivo. */
export type GuidedTrigger =
  /**
   * Um envio à API: cada campo de `body` bate, os demais campos do pedido vão vazios e a conta é a de
   * `account`. A resposta é a gravada no quadro `frame`; `refusal` responde ao envio na mesma rota que pede
   * outra coisa.
   */
  | {
      kind: "request";
      method: SendMethod;
      url: string;
      body: Record<string, unknown>;
      account?: number;
      frame: number;
      refusal: string;
    }
  /** Tempo passando até o quadro `frame`. */
  | { kind: "time"; frame: number }
  /** Abrir a tela que lê esta rota. */
  | { kind: "visit"; path: string };

/** Uma chamada que a tela fez, como o roteiro a recebe para responder por conta própria. */
type GuidedRequest = {
  url: URL;
  /** Os valores dos trechos `{...}` do caminho da rota. */
  params: Record<string, string>;
  body: Record<string, unknown>;
  /** A gestora por onde a chamada sai; ausente na carteira pessoal. */
  account: number | undefined;
  /** Quadro em cena. */
  cursor: number;
};

/** Resposta que o roteiro calcula sobre a gravação; nulo deixa o motor responder com o quadro em cena. */
export type GuidedRouteAnswer = {
  method: "get" | SendMethod;
  path: keyof paths;
  answer: (request: GuidedRequest) => GuidedAnswer | null;
};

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
   * O que o controle precisa mostrar para o passo estar feito: o número ou o texto do campo, ou o estado
   * marcado do botão, da chave ou da aba. Sem valor, o passo é o gesto no próprio alvo.
   */
  expects?: number | boolean | string;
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
  answers: readonly GuidedRouteAnswer[];
  objectives: readonly GuidedObjective[];
  /** O que o painel diz quando o último objetivo fecha. */
  finish: () => string;
};
