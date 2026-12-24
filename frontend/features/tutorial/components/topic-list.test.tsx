import { renderToStaticMarkup } from "react-dom/server";
import { expect, it, vi } from "vitest";
import { PatternCatalogContext } from "@/shared/context/pattern-catalog";
import { TutorialContext } from "@/shared/context/tutorial";
import { loadTutorialState } from "@/shared/lib/tutorial-storage";
import { TopicList } from "./topic-list";

it("a trilha dos padrões de vela tem o catálogo como item fixo", () => {
  const html = renderToStaticMarkup(
    <TutorialContext.Provider
      value={{
        state: loadTutorialState(),
        isOpen: true,
        topicId: "reading-candles",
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
        <TopicList />
      </PatternCatalogContext.Provider>
    </TutorialContext.Provider>,
  );

  const [, track = ""] = html.split('aria-label="Padrões de vela"');
  expect(track.split('role="group"')[0]).toContain("Catálogo de padrões");
  expect(html.split("Catálogo de padrões")).toHaveLength(2);
});
