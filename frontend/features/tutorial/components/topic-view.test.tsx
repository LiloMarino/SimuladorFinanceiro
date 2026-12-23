import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";
import { PatternCatalogContext } from "@/shared/context/pattern-catalog";
import { TutorialContext } from "@/shared/context/tutorial";
import type { TopicId } from "@/shared/lib/tutorial-topic-ids";
import { loadTutorialState } from "@/shared/lib/tutorial-storage";
import { findTopic } from "../lib/topics";
import { TopicView } from "./topic-view";

const render = (topicId: TopicId) =>
  renderToStaticMarkup(
    <TutorialContext.Provider
      value={{
        state: loadTutorialState(),
        isOpen: true,
        topicId,
        origin: null,
        unseenCount: 0,
        open: vi.fn(),
        close: vi.fn(),
        select: vi.fn(),
        setStyle: vi.fn(),
        setCollapsed: vi.fn(),
        answerNudge: vi.fn(),
      }}
    >
      <PatternCatalogContext.Provider value={{ open: vi.fn() }}>
        <TopicView topic={findTopic(topicId)} />
      </PatternCatalogContext.Provider>
    </TutorialContext.Provider>,
  );

describe("TopicView", () => {
  it("o tópico dos padrões de vela oferece o catálogo", () => {
    expect(render("reading-candles")).toContain("Abrir o catálogo de padrões");
  });

  it("os outros tópicos ficam sem o botão do catálogo", () => {
    expect(render("dividends")).not.toContain("Abrir o catálogo de padrões");
  });
});
