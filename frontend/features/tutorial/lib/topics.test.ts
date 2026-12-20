import { describe, expect, it } from "vitest";
import { posterBeat, topicList } from "./topics";

const topics = topicList.map((topic) => [topic.id, topic] as const);

describe("linha do tempo dos tópicos", () => {
  it.each(topics)("%s tem trechos crescentes dentro da duração", (_, topic) => {
    const starts = topic.beats.map((beat) => beat.start);

    expect(starts[0]).toBe(0);
    expect(starts).toEqual([...starts].sort((a, b) => a - b));
    expect(new Set(starts).size).toBe(starts.length);
    expect(starts.at(-1)).toBeLessThan(topic.duration);
  });

  it.each(topics)("%s tem um passo do texto para cada passo da animação", (_, topic) => {
    const steps = topic.beats.map((beat) => beat.step);

    expect(Math.max(...steps)).toBe(topic.steps.length - 1);
    expect(steps).toEqual([...steps].sort((a, b) => a - b));
    expect(posterBeat(topic)).toBeLessThan(topic.beats.length);
  });

  it.each(topics.filter(([, topic]) => topic.kind === "concept"))(
    "%s mostra o último passo do texto no fim da cena",
    (_, topic) => {
      expect(topic.beats[posterBeat(topic)]?.step).toBe(topic.steps.length - 1);
    },
  );
});
