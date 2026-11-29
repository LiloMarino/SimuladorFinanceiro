import type { DebugCommand } from "@/types";
import { parseLine } from "./line";

type DebugArgument = DebugCommand["arguments"][number];

export interface SignaturePart {
  readonly text: string;
  /** O argumento da vez, que a tela destaca. */
  readonly active: boolean;
}

/** O argumento como aparece na assinatura: `<obrigatório>` ou `[opcional]`. */
function formatArgument(argument: DebugArgument) {
  return argument.required ? `<${argument.name}>` : `[${argument.name}]`;
}

/** Os argumentos do comando na ordem do catálogo, ou `null` quando ele não recebe nenhum. */
export function argumentsSignature(command: DebugCommand): string | null {
  if (command.arguments.length === 0) return null;
  return command.arguments.map(formatArgument).join(" ");
}

/** A assinatura do comando já nomeado na linha, `nome <obrigatório> [opcional]`, com o argumento da palavra em curso ativo. */
export function currentSignature(line: string, commands: readonly DebugCommand[]): readonly SignaturePart[] {
  const { words, position } = parseLine(line);
  const command = commands.find((candidate) => candidate.name === words[0]);
  if (!command) return [];
  const active = position - 1;
  return [
    { text: command.name, active: false },
    ...command.arguments.map((argument, index) => ({ text: formatArgument(argument), active: index === active })),
  ];
}
