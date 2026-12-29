import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { cloneElement, isValidElement, useState, type ComponentProps, type ReactNode } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { findElements } from "@/layouts/partial/element-tree";
import { AmountShortcuts } from "@/shared/components/amount-shortcuts";
import { DisabledHint } from "@/shared/components/disabled-hint";
import { Input } from "@/shared/components/ui/input";
import { textOf } from "@/test/ticket-markup";

// As peças de dentro da boleta que carregam o campo e o botão: abertas na mesma passada, o teste as alcança
const OPENED = new Set(["AmountField", "PurchaseDialog", "RedemptionForm"]);

function open(node: ReactNode): ReactNode {
  if (Array.isArray(node)) return node.map(open);
  if (!isValidElement<{ children?: ReactNode }>(node)) return node;
  const { type, props } = node;
  if (typeof type === "function" && OPENED.has(type.name)) return open((type as (p: object) => ReactNode)(props));
  const { children } = props;
  if (children === undefined) return node;
  return Array.isArray(children)
    ? cloneElement(node, undefined, ...children.map(open))
    : cloneElement(node, undefined, open(children));
}

/** Uma ação do jogador sobre a boleta na tela. */
type Action = (tree: ReactNode) => void;

function propsOf<T>(tree: ReactNode, type: unknown) {
  const [found] = findElements(tree, (element) => element.type === type);
  if (!found) throw new Error("A peça não está na tela");
  return found.props as T;
}

/** O jogador digita no campo de valor: os algarismos entram como centavos. */
export const typing =
  (value: string): Action =>
  (tree) =>
    propsOf<{ onChange: (event: { target: { value: string } }) => void }>(tree, Input).onChange({ target: { value } });

/** O jogador usa um atalho que deixa o campo com `text`; `max` é o atalho do total. */
export const shortcut =
  (text: string, max = false): Action =>
  (tree) =>
    propsOf<ComponentProps<typeof AmountShortcuts>>(tree, AmountShortcuts).onChange(text, { max });

/** O texto com o espaço fixo do dinheiro trocado pelo comum. */
export const plain = (text: string | null | undefined) => text?.replaceAll("\u00a0", " ");

/**
 * Monta a boleta e aplica as ações do jogador, uma por passada: o componente roda como função dentro de
 * um só componente, e o React do servidor refaz a passada a cada mudança de estado.
 */
export function playForm(component: () => ReactNode, actions: Action[] = []) {
  let tree: ReactNode = null;
  let done = 0;
  function Probe() {
    const [, setPass] = useState(0);
    tree = open(component());
    const action = actions[done];
    if (action) {
      done += 1;
      action(tree);
      setPass(done);
    }
    return tree;
  }
  const html = renderToStaticMarkup(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter>
        <Probe />
      </MemoryRouter>
    </QueryClientProvider>,
  );

  const input = /<input [^>]*>/.exec(html)?.[0] ?? "";
  const attribute = (name: string) => new RegExp(` ${name}="([^"]*)"`, "i").exec(input)?.[1];
  const error = /data-slot="field-error"[^>]*>.*?<span>(.*?)<\/span>/s.exec(html)?.[1];
  const result = {
    html,
    text: plain(textOf(html)),
    /** O campo de valor como sai na tela */
    field: {
      id: attribute("id"),
      value: plain(attribute("value")),
      invalid: attribute("aria-invalid") === "true",
      disabled: attribute("disabled") !== undefined,
      focused: attribute("autofocus") !== undefined,
    },
    /** A moldura do campo marcada como inválida */
    fieldInvalid: /data-slot="field"[^>]*data-invalid="true"/.test(html),
    /** A mensagem de erro sob o campo */
    error: error === undefined ? undefined : plain(textOf(error).trim()),
    /** O motivo que a dica do botão apagado mostra */
    get reason() {
      return plain(propsOf<ComponentProps<typeof DisabledHint>>(tree, DisabledHint).reason);
    },
  };
  return result;
}
