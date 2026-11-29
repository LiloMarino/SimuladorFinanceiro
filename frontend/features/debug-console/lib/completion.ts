import type { DebugChoice, DebugCommand } from "@/types";
import { parseLine } from "./line";
import { argumentsSignature } from "./signature";

/** Uma linha da lista de sugestões; só a de comando traz a assinatura. */
export type Suggestion = DebugChoice & { readonly signature: string | null };

export interface Completion {
  /** As sugestões que combinam com o que foi digitado, na ordem do catálogo. */
  readonly options: readonly Suggestion[];
  /** O pedaço da palavra já digitado, que a conclusão substitui. */
  readonly token: string;
}

/** As sugestões para a palavra em curso: o nome do comando na primeira, o argumento do comando nas seguintes. */
export function completionOf(line: string, commands: readonly DebugCommand[]): Completion {
  const { words, token, position } = parseLine(line);

  const choices: readonly Suggestion[] =
    position === 0
      ? commands.map((command) => ({
          value: command.name,
          label: command.help,
          signature: argumentsSignature(command),
        }))
      : (commands
          .find((command) => command.name === words[0])
          ?.arguments[position - 1]?.choices?.map((choice) => ({ ...choice, signature: null })) ?? []);

  const wanted = token.toLowerCase();
  return { options: choices.filter((choice) => choice.value.toLowerCase().startsWith(wanted)), token };
}

/** A linha depois de aceitar a sugestão no índice: a palavra em curso vira o valor inteiro mais um espaço. */
export function applyCompletion(line: string, { options, token }: Completion, index: number): string {
  const chosen = options[index];
  if (!chosen) return line;
  return `${line.slice(0, line.length - token.length)}${chosen.value} `;
}
