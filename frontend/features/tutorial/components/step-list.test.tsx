import type { ReactElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";
import { click, findElements } from "@/layouts/partial/element-tree";
import { TutorialContext } from "@/shared/context/tutorial";
import type { Player } from "../hooks/usePlayer";
import { topicLink } from "../lib/topic-link";
import type { Topic } from "../lib/topics";
import { RichText } from "./rich-text";
import { StepList } from "./step-list";

/** Monta a lista com um passo que cita outro tópico e devolve o botão do passo e o atalho do texto. */
function renderStep() {
  const select = vi.fn();
  const jumpToStep = vi.fn();
  const topic = {
    steps: [`Veja em ${topicLink("correlation", "Correlação")} quais andam juntas.`],
  } as unknown as Topic;
  const player = {
    step: 0,
    elapsed: 0,
    duration: 10,
    playing: true,
    ended: false,
    toggle: vi.fn(),
    progressOf: () => 0,
    jumpToStep,
  } as unknown as Player;

  let list: ReactElement | null = null;
  let text: unknown = null;
  function ListProbe() {
    list = StepList({ topic, player });
    return null;
  }
  renderToStaticMarkup(<ListProbe />);

  const [rich] = findElements(list, (element) => element.type === RichText);
  function TextProbe() {
    text = RichText(rich?.props as Parameters<typeof RichText>[0]);
    return null;
  }
  renderToStaticMarkup(
    <TutorialContext.Provider value={{ select } as unknown as React.ContextType<typeof TutorialContext>}>
      <TextProbe />
    </TutorialContext.Provider>,
  );

  const [stepButton] = findElements(list, (element) => element.props["aria-current"] === "step");
  const [link] = findElements(text, (element) => element.type === "button");
  return { select, jumpToStep, stepButton, link };
}

describe("texto de um tópico", () => {
  it("o R$ fica preso ao número, sem quebra de linha entre os dois", () => {
    let markup = "";
    function TextProbe() {
      markup = renderToStaticMarkup(<>{RichText({ text: "Os 100 custam **R$ 17.908** e sobram R$ 6.000." })}</>);
      return null;
    }
    renderToStaticMarkup(
      <TutorialContext.Provider value={{} as React.ContextType<typeof TutorialContext>}>
        <TextProbe />
      </TutorialContext.Provider>,
    );

    expect(markup).toContain("R$\u00A017.908");
    expect(markup).toContain("R$\u00A06.000");
  });
});

describe("passo com atalho para outro tópico", () => {
  it("o clique no atalho abre o tópico citado", () => {
    const { select, jumpToStep, link } = renderStep();

    expect(link?.props["children"]).toBe("Correlação");
    click(link);

    expect(select).toHaveBeenCalledWith("correlation");
    expect(jumpToStep).not.toHaveBeenCalled();
  });

  it("o clique no resto do passo salta para ele", () => {
    const { select, jumpToStep, stepButton } = renderStep();

    click(stepButton);

    expect(jumpToStep).toHaveBeenCalledWith(0);
    expect(select).not.toHaveBeenCalled();
    // O botão do passo é uma camada irmã do texto, e o atalho fica fora dele
    expect(stepButton?.props["children"]).toBeUndefined();
  });
});
