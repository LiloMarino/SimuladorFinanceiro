import type { ReactElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";
import { click, findElements } from "@/layouts/partial/element-tree";
import { InfoHint } from "@/shared/components/info-hint";
import { Popover, PopoverTrigger } from "@/shared/components/ui/popover";
import { PageLabelContext } from "@/shared/context/page-label";
import { TutorialContext } from "@/shared/context/tutorial";
import type { TopicId } from "@/shared/lib/tutorial-topic-ids";

type Props = Parameters<typeof InfoHint>[0];
type OpenChange = (open: boolean, details: { reason: string; cancel: () => void }) => void;

const pageLabel = { label: "Carteira", setLabel: () => {} };

/** Renderiza a dica dentro dos contextos da tela e devolve a árvore dela, como o jogador a vê. */
function renderHint(props: Omit<Props, "children">) {
  const open = vi.fn();
  let tree: ReactElement | null = null;
  function Probe() {
    tree = InfoHint({ ...props, children: <p>Texto da dica</p> });
    return null;
  }
  renderToStaticMarkup(
    <PageLabelContext.Provider value={pageLabel}>
      <TutorialContext.Provider value={{ open } as unknown as React.ContextType<typeof TutorialContext>}>
        <Probe />
      </TutorialContext.Provider>
    </PageLabelContext.Provider>,
  );
  const [trigger] = findElements(tree, (element) => element.type === PopoverTrigger);
  const [popover] = findElements(tree, (element) => element.type === Popover);
  if (!trigger || !popover) throw new Error("A dica não montou o gatilho e o popover");
  const footer = findElements(
    tree,
    (element) => element.type === "p" && String(element.props["children"]).includes("Como jogar"),
  );
  return { open, trigger, popover, footer };
}

const topic: TopicId = "leverage";

describe("InfoHint", () => {
  it("com tópico, o clique no ícone abre o Como jogar no tópico, com o rótulo da tela", () => {
    const { open, trigger } = renderHint({ topic });

    click(trigger);

    expect(open).toHaveBeenCalledWith(topic, "Carteira");
  });

  it("o Enter e o Espaço com o foco no ícone chegam como clique do botão nativo", () => {
    const { open, trigger } = renderHint({ topic });

    // O navegador entrega Enter e Espaço de um <button> como click: o tópico abre pelo mesmo onClick
    expect(trigger.props["type"]).toBe("button");
    expect(trigger.props["onKeyDown"]).toBeUndefined();
    click(trigger);

    expect(open).toHaveBeenCalledTimes(1);
  });

  it("sem tópico, o clique não abre o Como jogar e a dica segue aberta", () => {
    const { open, trigger, popover } = renderHint({});
    const cancel = vi.fn();

    click(trigger);
    (popover.props["onOpenChange"] as OpenChange)(false, { reason: "trigger-press", cancel });

    expect(open).not.toHaveBeenCalled();
    expect(cancel).toHaveBeenCalledTimes(1);
  });

  it("sem tópico, sair do ícone fecha a dica", () => {
    const { popover } = renderHint({});
    const cancel = vi.fn();

    (popover.props["onOpenChange"] as OpenChange)(false, { reason: "trigger-hover", cancel });

    expect(cancel).not.toHaveBeenCalled();
  });

  it("a linha final avisa do clique só quando há tópico", () => {
    expect(renderHint({ topic }).footer).toHaveLength(1);
    expect(renderHint({}).footer).toHaveLength(0);
  });
});
